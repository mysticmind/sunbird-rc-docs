<script setup lang="ts">
// Renders one operation from an OpenAPI spec in /openapi, replacing GitBook's {% openapi %} block.
// Also shows cURL and HTTPie examples, as the hand-written API pages do.
// Usage in Markdown: <ApiOperation spec="issue-api" path="/credentials/issue" method="post" />
import { computed, useId } from 'vue'
import yaml from 'js-yaml'

// variant: one endpoint documented more than once with different requests (a Keycloak token for an entity or for
// an admin, say) keeps the others under x-variants in the spec
const props = defineProps<{ spec: string; path: string; method: string; variant?: string }>()

const raw = import.meta.glob('../../../openapi/*.yaml', { query: '?raw', import: 'default', eager: true }) as Record<string, string>
// openapi/overlays/<spec>.yaml holds hand-written additions and corrections for a generated spec: summaries,
// request bodies and response descriptions it lacks, and parameters it gets wrong. Objects are merged into the
// spec; an array in the overlay (such as parameters) replaces the spec's.
const overlays = import.meta.glob('../../../openapi/overlays/*.yaml', { query: '?raw', import: 'default', eager: true }) as Record<string, string>
const name = (file: string) => file.split('/').pop()!.replace(/\.yaml$/, '')
function merge(base: any, over: any): any {
  if (!over || typeof over !== 'object' || Array.isArray(over) || !base || typeof base !== 'object' || Array.isArray(base)) return over ?? base
  const out = { ...base }
  for (const [k, v] of Object.entries(over)) out[k] = merge(base[k], v)
  return out
}
const overlayByName = Object.fromEntries(Object.entries(overlays).map(([f, t]) => [name(f), yaml.load(t)]))
const specs: Record<string, any> = {}
for (const [file, text] of Object.entries(raw)) specs[name(file)] = merge(yaml.load(text), overlayByName[name(file)])

function resolve(node: any, doc: any, seen = new Set<string>()): any {
  if (!node || typeof node !== 'object') return node
  if (node.$ref) {
    if (seen.has(node.$ref)) return { type: 'object', description: `(recursive ${node.$ref})` }
    const target = node.$ref.replace(/^#\//, '').split('/').reduce((o: any, k: string) => o?.[k], doc)
    const resolved = resolve(target, doc, new Set([...seen, node.$ref]))
    // An overlay can sit beside a generated $ref (an empty DTO, say); its fields win
    const { $ref, ...rest } = node
    return Object.keys(rest).length ? merge(resolved, resolve(rest, doc, seen)) : resolved
  }
  if (Array.isArray(node)) return node.map((n) => resolve(n, doc, seen))
  const out: any = Object.fromEntries(Object.entries(node).map(([k, v]) => [k, resolve(v, doc, seen)]))
  // Nest generates allOf: [{$ref}] for a typed property; fold it into one schema
  if (Array.isArray(out.allOf)) {
    const { allOf, ...rest } = out
    return allOf.reduce((a: any, b: any) => merge(a, b), rest)
  }
  return out
}

const doc = computed(() => specs[props.spec])
const op = computed(() => {
  const d = doc.value
  const base = d?.paths?.[props.path]?.[props.method.toLowerCase()]
  const o = props.variant ? base?.['x-variants']?.[props.variant] : base
  return o ? resolve(o, d) : null
})
// An operation may name its own server (the Registry's metrics service runs on another port)
const serverEntry = computed(() => op.value?.servers?.[0] ?? doc.value?.servers?.[0])
const server = computed(() => serverEntry.value?.url ?? '')

type Row = { name: string; type: string; required: boolean; description: string; depth: number }
function flatten(schema: any, depth = 0, prefix = ''): Row[] {
  if (!schema || depth > 4) return []
  const s = schema.type === 'array' ? schema.items ?? {} : schema
  const req = new Set<string>(s.required ?? [])
  return Object.entries(s.properties ?? {}).flatMap(([name, p]: [string, any]) => [
    {
      name: prefix + name,
      type: p.type === 'array' ? `array of ${p.items?.type ?? 'object'}` : p.type ?? (p.properties ? 'object' : ''),
      required: req.has(name),
      description: p.description ?? (p.enum ? `One of: ${p.enum.join(', ')}` : ''),
      depth,
    },
    ...flatten(p, depth + 1, prefix + name + (p.type === 'array' ? '[].' : '.')),
  ])
}

function example(schema: any, depth = 0): any {
  if (!schema || depth > 6) return null
  if (schema.example !== undefined) return schema.example
  if (schema.type === 'array') return [example(schema.items, depth + 1)]
  if (schema.type === 'object' || schema.properties) {
    // Where the schema lists required fields, show those plus any optional field with an example of its own
    const req = schema.required ? new Set<string>(schema.required) : null
    const shown = Object.entries(schema.properties ?? {}).filter(([k, v]: [string, any]) => !req || req.has(k) || v.example !== undefined)
    return Object.fromEntries(shown.map(([k, v]) => [k, example(v, depth + 1)]))
  }
  return { string: 'string', integer: 0, number: 0, boolean: true }[schema.type as string] ?? null
}

const body = computed(() => {
  const content = op.value?.requestBody?.content ?? {}
  const [type, media] = Object.entries(content)[0] ?? []
  return media ? { type, schema: (media as any).schema, required: op.value.requestBody.required } : null
})
const responses = computed(() =>
  Object.entries(op.value?.responses ?? {}).map(([code, r]: [string, any]) => {
    const media: any = Object.values(r.content ?? {})[0]
    return { code, description: r.description ?? '', schema: media?.schema, example: media?.example ?? example(media?.schema) }
  })
)
const pretty = (v: any) => JSON.stringify(v, null, 2)
// Descriptions may use inline Markdown: `code`, **bold** and [links](/path). Escape everything else.
function md(text: string | undefined): string {
  const esc = (t: string) => t.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;')
  return esc(text ?? '')
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
    .replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (_, t, u) => (/^(https?:\/\/|\/|#)/.test(u) ? `<a href="${u}">${t}</a>` : t))
}

// cURL and HTTPie examples, built from the spec in the same shape as the hand-written Registry pages.
// Path and required query parameters stay as {name} placeholders.
const id = useId()
const usage = computed(() => {
  if (!op.value) return []
  const query = (op.value.parameters ?? []).filter((p: any) => p.in === 'query' && p.required)
  const url = server.value + props.path + (query.length ? '?' + query.map((p: any) => `${p.name}={${p.name}}`).join('&') : '')
  const esc = (s: string) => s.replace(/'/g, `'\\''`)
  const headers: [string, string][] = []
  const auth = (p: any) => p.in === 'header' && p.name.toLowerCase() === 'authorization'
  // A token goes in the examples when the operation needs or may take one; not for public endpoints
  const authParam = (op.value.parameters ?? []).find(auth)
  if (op.value.security?.length || (authParam && (authParam.required || /bearer/i.test(authParam.description ?? ''))))
    headers.push(['Authorization', 'Bearer {access-token}'])
  for (const p of op.value.parameters ?? []) if (p.in === 'header' && p.required && !auth(p)) headers.push([p.name, `{${p.name}}`])
  const M = props.method.toUpperCase()
  const curl = [`curl --location --request ${M} '${url}'`]
  const http = [`http ${M} '${url}'`]
  let pipe = ''
  if (body.value?.type === 'multipart/form-data') {
    // File uploads: binary fields become file references, other fields plain form values
    const props = Object.entries(body.value.schema?.properties ?? {}) as [string, any][]
    const parts = props.map(([k, v]) => (v.format === 'binary' ? { k, file: true } : { k, file: false, v: example(v) }))
    http[0] = `http --form ${M} '${url}'`
    curl.push(...headers.map(([k, v]) => `--header '${k}: ${v}'`), ...parts.map((p) => (p.file ? `--form '${p.k}=@"{file-path}"'` : `--form '${esc(`${p.k}=${p.v}`)}'`)))
    http.push(...headers.map(([k, v]) => ` ${k}:'${v}'`), ...parts.map((p) => (p.file ? ` '${p.k}@{file-path}'` : ` '${esc(`${p.k}=${p.v}`)}'`)))
  } else if (body.value?.type === 'application/x-www-form-urlencoded') {
    // Form bodies: one field per line, as the clients send them
    const fields = Object.entries(example(body.value.schema) ?? {}).map(([k, v]) => `${k}=${typeof v === 'string' ? v : JSON.stringify(v)}`)
    http[0] = `http --form ${M} '${url}'`
    curl.push(...headers.map(([k, v]) => `--header '${k}: ${v}'`), ...fields.map((f) => `--data-urlencode '${esc(f)}'`))
    http.push(...headers.map(([k, v]) => ` ${k}:'${v}'`), ...fields.map((f) => ` '${esc(f)}'`))
  } else {
    if (body.value) headers.push(['Content-Type', body.value.type as string])
    const data = body.value ? esc(pretty(example(body.value.schema))) : ''
    curl.push(...headers.map(([k, v]) => `--header '${k}: ${v}'`))
    if (data) curl.push(`--data-raw '${data}'`)
    http.push(...headers.map(([k, v]) => ` ${k}:'${v}'`))
    if (data) pipe = `printf '${data}'| `
  }
  return [
    { label: 'cURL', code: curl.join(' \\\n') },
    { label: 'HTTPie', code: pipe + http.join(' \\\n') },
  ]
})
// A Required column only when the spec marks something required; otherwise it would say No to everything
const paramsReq = computed(() => (op.value?.parameters ?? []).some((p: any) => p.required))
const bodyReq = computed(() => body.value ? flatten(body.value.schema).some((r) => r.required) : false)
</script>

<template>
  <div class="api-op">
    <div v-if="!op" class="api-missing">
      Operation <code>{{ method.toUpperCase() }} {{ path }}</code> not found in <code>openapi/{{ spec }}.yaml</code>.
    </div>
    <template v-else>
      <div class="api-head">
        <span class="api-method" :class="method.toLowerCase()">{{ method.toUpperCase() }}</span>
        <code class="api-path">{{ path }}</code>
      </div>
      <p v-if="op.summary" class="api-summary">{{ op.summary }}</p>
      <p v-if="op.description" class="api-desc" v-html="md(op.description)"></p>
      <p v-if="server" class="api-server">Server: <code>{{ server }}</code><span v-if="serverEntry?.description"> ({{ serverEntry.description }})</span></p>

      <template v-if="op.parameters?.length">
        <h4>Parameters</h4>
        <table>
          <thead><tr><th>Name</th><th>In</th><th>Type</th><th v-if="paramsReq">Required</th><th>Description</th></tr></thead>
          <tbody>
            <tr v-for="p in op.parameters" :key="p.in + p.name">
              <td><code>{{ p.name }}</code></td>
              <td>{{ p.in }}</td>
              <td>{{ p.schema?.type ?? p.type ?? '' }}</td>
              <td v-if="paramsReq">{{ p.required ? 'Yes' : 'No' }}</td>
              <td v-html="md(p.description)"></td>
            </tr>
          </tbody>
        </table>
      </template>

      <template v-if="body">
        <h4>Request body <span class="api-ctype">{{ body.type }}</span></h4>
        <table v-if="flatten(body.schema).length">
          <thead><tr><th>Field</th><th>Type</th><th v-if="bodyReq">Required</th><th>Description</th></tr></thead>
          <tbody>
            <tr v-for="r in flatten(body.schema)" :key="r.name">
              <td><code>{{ r.name }}</code></td>
              <td>{{ r.type }}</td>
              <td v-if="bodyReq">{{ r.required ? 'Yes' : 'No' }}</td>
              <td v-html="md(r.description)"></td>
            </tr>
          </tbody>
        </table>
        <details class="api-example">
          <summary>Example request</summary>
          <div class="language-json"><pre><code>{{ pretty(example(body.schema)) }}</code></pre></div>
        </details>
      </template>

      <h4>Responses</h4>
      <details v-for="r in responses" :key="r.code" class="api-response">
        <summary>
          <span class="api-code" :class="'c' + r.code[0]">{{ r.code }}</span> <span v-html="md(r.description)"></span>
        </summary>
        <div v-if="r.example" class="language-json"><pre><code>{{ pretty(r.example) }}</code></pre></div>
        <p v-else class="api-desc">No response body.</p>
      </details>

      <h4>Usage</h4>
      <!-- Same markup as a Markdown ::: code-group, so VitePress's own tab switching and copy button apply -->
      <div class="vp-code-group vp-adaptive-theme">
        <div class="tabs">
          <template v-for="(u, i) in usage" :key="u.label">
            <input type="radio" :name="'group-' + id" :id="'tab-' + id + '-' + i" :checked="i === 0" />
            <label :data-title="u.label" :for="'tab-' + id + '-' + i">{{ u.label }}</label>
          </template>
        </div>
        <div class="blocks">
          <div v-for="(u, i) in usage" :key="u.label" class="language-shell vp-adaptive-theme" :class="{ active: i === 0 }">
            <button title="Copy Code" class="copy"></button><span class="lang">shell</span>
            <pre class="vp-code"><code>{{ u.code }}</code></pre>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>

<style scoped>
.api-op { border: 1px solid var(--vp-c-divider); border-radius: 8px; padding: 16px 20px; margin: 24px 0; }
.api-head { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
.api-method { font-weight: 700; font-size: 13px; padding: 2px 8px; border-radius: 4px; color: #fff; background: #6b7280; }
.api-method.get { background: #2563eb; }
.api-method.post { background: #16a34a; }
.api-method.put, .api-method.patch { background: #d97706; }
.api-method.delete { background: #dc2626; }
.api-path { font-size: 15px; }
.api-summary { font-weight: 600; margin: 12px 0 4px; }
.api-desc, .api-server { color: var(--vp-c-text-2); margin: 4px 0; }
.api-ctype { font-weight: 400; font-size: 13px; color: var(--vp-c-text-2); margin-left: 6px; }
.api-response, .api-example { margin: 8px 0; }
.api-response summary, .api-example summary { cursor: pointer; }
.api-code { font-weight: 700; font-family: var(--vp-font-family-mono); }
.api-code.c2 { color: #16a34a; }
.api-code.c4 { color: #d97706; }
.api-code.c5 { color: #dc2626; }
.api-op details pre { overflow-x: auto; padding: 12px 16px; background: var(--vp-code-block-bg); border-radius: 6px; font-size: 13px; }
.api-missing { color: #dc2626; }
h4 { margin: 20px 0 8px; }
</style>
