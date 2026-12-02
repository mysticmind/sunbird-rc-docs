// Builds an OpenAPI spec of every Registry route from the Spring controllers in a sunbird-rc-core checkout:
// paths, methods, and path, query, header, body and file parameters, as the code declares them.
// Usage: node scripts/api-docs/registry-from-source.mjs <sunbird-rc-core checkout>  (prints JSON)
import { readFileSync, readdirSync } from 'node:fs'
import { join } from 'node:path'

const CONTROLLERS = 'java/registry/src/main/java/dev/sunbirdrc/registry/controller'
const MAPPING = /@(Get|Post|Put|Delete|Patch|Request)Mapping\s*(\(([^()]|\([^()]*\))*\))?/g

// The text of a balanced (...) group starting at s[i] === '('
function group(s, i) {
  let depth = 0
  for (let j = i; j < s.length; j++) {
    if (s[j] === '(') depth++
    else if (s[j] === ')' && --depth === 0) return s.slice(i + 1, j)
  }
  return ''
}

// Split on commas that are not inside (), <>, {} or quotes
function splitTop(s) {
  const out = []
  let depth = 0, quote = false, cur = ''
  for (const c of s) {
    if (c === '"') quote = !quote
    if (!quote) {
      if ('(<{'.includes(c)) depth++
      if (')>}'.includes(c)) depth--
      if (c === ',' && depth === 0) { out.push(cur); cur = ''; continue }
    }
    cur += c
  }
  if (cur.trim()) out.push(cur)
  return out.map((x) => x.trim())
}

function annotationArgs(text) {
  // value = "x" | path = "x" | "x" | method = RequestMethod.X | method = {RequestMethod.X, ...} | required = false
  const args = {}
  const strings = []
  for (const part of splitTop(text)) {
    const kv = part.match(/^(\w+)\s*=\s*([\s\S]*)$/)
    if (kv) args[kv[1]] = kv[2].trim()
    else strings.push(part)
  }
  if (strings.length && !args.value) args.value = strings[0]
  return args
}

const unquote = (s) => (s ?? '').trim().replace(/^\{|\}$/g, '').trim().replace(/^"|"$/g, '')

function javaType(t) {
  t = t.replace(/@\w+(\([^)]*\))?/g, '').trim()
  if (/^(String|UUID)$/.test(t)) return { type: 'string' }
  if (/^(int|Integer|long|Long)$/.test(t)) return { type: 'integer' }
  if (/^(boolean|Boolean)$/.test(t)) return { type: 'boolean' }
  if (/^(List|Set)</.test(t) || t.endsWith('[]')) return { type: 'array', items: javaType(t.replace(/^(List|Set)<|>$|\[\]$/g, '')) }
  if (/MultipartFile/.test(t)) return { type: 'string', format: 'binary' }
  return { type: 'object' }
}

function parseParams(sig, path) {
  const parameters = []
  let body = null
  const files = {}
  for (const p of splitTop(sig)) {
    const ann = p.match(/@(PathVariable|RequestParam|RequestHeader|RequestBody)\s*(\(([^()]|\([^()]*\))*\))?/)
    if (!ann) continue
    const args = ann[2] ? annotationArgs(ann[2].slice(1, -1)) : {}
    const rest = p.slice(ann.index + ann[0].length).trim().replace(/^final\s+/, '')
    const m = rest.match(/^([\w.<>,\s\[\]?]+?)\s+(\w+)$/)
    if (!m) continue
    const [, type, varName] = m
    if (/HttpHeaders|Map</.test(type)) continue // the whole header map, not one header
    const name = unquote(args.value ?? args.name) || varName
    const required = args.required ? args.required.trim() !== 'false' : !args.defaultValue
    const schema = javaType(type)
    if (ann[1] === 'RequestBody') body = { required, type }
    else if (schema.format === 'binary' || (schema.items && schema.items.format === 'binary')) files[name] = { schema, required }
    else if (ann[1] === 'PathVariable') parameters.push({ name, in: 'path', required: true, schema })
    else if (ann[1] === 'RequestParam') parameters.push({ name, in: 'query', required, schema })
    else parameters.push({ name, in: 'header', required, schema })
  }
  // Path variables the signature leaves out still belong to the path
  for (const [, v] of path.matchAll(/\{(\w+)\}/g)) {
    if (!parameters.some((x) => x.in === 'path' && x.name === v)) parameters.push({ name: v, in: 'path', required: true, schema: { type: 'string' } })
  }
  let requestBody
  if (Object.keys(files).length) {
    const properties = Object.fromEntries(Object.entries(files).map(([k, v]) => [k, v.schema]))
    const required = Object.entries(files).filter(([, v]) => v.required).map(([k]) => k)
    requestBody = { required: true, content: { 'multipart/form-data': { schema: { type: 'object', properties, required } } } }
  } else if (body) {
    requestBody = { required: body.required, content: { 'application/json': { schema: { type: 'object', 'x-java-type': body.type.trim() } } } }
  }
  return { parameters, requestBody }
}

// String constants (Constants.SVG_MEDIA_TYPE and the like) that annotations refer to
function stringConstants(core) {
  const out = {}
  const walk = (d) => {
    for (const e of readdirSync(d, { withFileTypes: true })) {
      if (e.isDirectory()) walk(join(d, e.name))
      else if (e.name === 'Constants.java') {
        for (const [, k, v] of readFileSync(join(d, e.name), 'utf8').matchAll(/String\s+(\w+)\s*=\s*"([^"]*)"/g)) out[k] ??= v
      }
    }
  }
  walk(join(core, 'java'))
  return out
}

export function registryFromSource(core) {
  const dir = join(core, CONTROLLERS)
  const constants = stringConstants(core)
  const paths = {}
  for (const file of readdirSync(dir).filter((f) => f.endsWith('.java')).sort()) {
    const src = readFileSync(join(dir, file), 'utf8')
    const cls = file.replace(/\.java$/, '')
    for (const m of src.matchAll(MAPPING)) {
      const kind = m[1]
      const args = m[2] ? annotationArgs(m[2].slice(1, -1)) : {}
      const path = unquote(args.value ?? args.path)
      if (!path.startsWith('/')) continue
      let methods = kind === 'Request'
        ? [...(args.method ?? 'GET').matchAll(/RequestMethod\.(\w+)/g)].map((x) => x[1].toLowerCase())
        : [kind.toLowerCase()]
      if (!methods.length) methods = ['get']
      // the method signature after the annotations
      const after = src.slice(m.index + m[0].length)
      const sigStart = after.search(/\b[\w<>\[\],\s?]+\s+(\w+)\s*\(/)
      const nameMatch = after.slice(sigStart).match(/(\w+)\s*\(/)
      const sig = group(after, sigStart + after.slice(sigStart).indexOf('('))
      const { parameters, requestBody } = parseParams(sig, path)
      const produces = [...(args.produces ?? '').matchAll(/(?:MediaType\.(\w+)_VALUE|Constants\.(\w+)|"([^"]+)")/g)]
        .map((x) => x[3] ?? (x[1] ? x[1].toLowerCase().replace('_', '/') : constants[x[2]] ?? x[2]))
      for (const method of methods) {
        const existing = paths[path]?.[method]
        if (existing) {
          // Several handlers for one route (the same path, by response type): one operation with every parameter
          for (const p of parameters) if (!(existing.parameters ??= []).some((x) => x.in === p.in && x.name === p.name)) existing.parameters.push(p)
          existing.requestBody ??= requestBody
          existing['x-produces'] = [...new Set([...(existing['x-produces'] ?? ['application/json']), ...(produces.length ? produces : ['application/json'])])]
          continue
        }
        const op = { operationId: `${cls}_${nameMatch?.[1] ?? 'op'}`, tags: [cls], responses: { '200': { description: 'OK' } } }
        if (parameters.length) op.parameters = parameters
        if (requestBody) op.requestBody = requestBody
        if (produces.length) op['x-produces'] = produces
        ;(paths[path] ??= {})[method] = op
      }
    }
  }
  return paths
}

if (import.meta.url === `file://${process.argv[1]}`) {
  console.log(JSON.stringify({ paths: registryFromSource(process.argv[2]) }, null, 2))
}
