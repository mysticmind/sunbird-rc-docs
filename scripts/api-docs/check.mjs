// Checks the API pages against openapi/ and openapi/overlays/. Runs offline, before every build.
// Fails when:
//   - a page's <ApiOperation> names a spec, operation or variant that does not exist
//   - an overlay describes an operation the generated spec no longer has (the route was renamed or removed)
//   - an overlay names a path parameter the operation does not have
//   - a generated operation is on no page and not marked x-undocumented in its overlay (a new route)
//   - an operation shown on a page has no summary
//   - a spec's x-release (the release it was generated from) is missing or is not the current release of its
//     product in .vitepress/versions.json: regenerate with npm run api-docs
//   - a page with <ApiOperation> has no <ApiVersion> naming the specs it uses
//   - an overlay marks a field x-since with a version that is not vX.Y.Z or vX.Y.Z.N, is newer than the spec's
//     release, or names a field the generated spec does not have
import { readFileSync, readdirSync, existsSync } from 'node:fs'
import { join, relative, resolve } from 'node:path'
import yaml from 'js-yaml'
import { buildSpec, METHODS } from '../../.vitepress/theme/openapi-merge.js'
import { VERSION } from '../../.vitepress/versions.js'

const ROOT = resolve(new URL('../..', import.meta.url).pathname)
const load = (f) => yaml.load(readFileSync(f, 'utf8'))
const errors = []

const generated = {}, overlays = {}, built = {}
for (const f of readdirSync(join(ROOT, 'openapi')).filter((f) => f.endsWith('.yaml'))) {
  const name = f.replace(/\.yaml$/, '')
  generated[name] = load(join(ROOT, 'openapi', f))
  const o = join(ROOT, 'openapi/overlays', f)
  overlays[name] = existsSync(o) ? load(o) : {}
  built[name] = buildSpec(generated[name], overlays[name])
}

// Every <ApiOperation> on every page
const used = new Set()
function pages(dir) {
  for (const e of readdirSync(dir, { withFileTypes: true })) {
    if (['node_modules', '.vitepress', '.git', 'public', 'openapi', 'scripts'].includes(e.name)) continue
    const p = join(dir, e.name)
    if (e.isDirectory()) pages(p)
    else if (e.name.endsWith('.md') && e.name !== 'README.md') {
      const text = readFileSync(p, 'utf8')
      const onPage = new Set([...text.matchAll(/<ApiOperation\s+[^>]*?\bspec="([^"]+)"/g)].map((m) => m[1]))
      if (onPage.size) {
        const declared = text.match(/<ApiVersion\s+spec="([^"]+)"\s*\/>/)
        const listed = new Set((declared?.[1] ?? '').split(',').map((x) => x.trim()).filter(Boolean))
        const want = [...onPage].sort().join(',')
        if (!declared) errors.push(`${relative(ROOT, p)}: no <ApiVersion spec="${want}" /> under the title`)
        else if ([...listed].sort().join(',') !== want) errors.push(`${relative(ROOT, p)}: <ApiVersion spec="${declared[1]}" /> should name the specs the page uses: spec="${want}"`)
      }
      for (const m of text.matchAll(/<ApiOperation\s+([^>]*?)\/>/g)) {
        const attr = Object.fromEntries([...m[1].matchAll(/(\w+)="([^"]*)"/g)].map((a) => [a[1], a[2]]))
        const where = `${relative(ROOT, p)}: ${attr.method?.toUpperCase()} ${attr.path}`
        const spec = built[attr.spec]
        if (!spec) { errors.push(`${where}: no spec openapi/${attr.spec}.yaml`); continue }
        let op = spec.paths?.[attr.path]?.[attr.method?.toLowerCase()]
        if (op && attr.variant) op = op['x-variants']?.[attr.variant]
        if (!op) { errors.push(`${where}${attr.variant ? ` (variant ${attr.variant})` : ''}: not in openapi/${attr.spec}.yaml`); continue }
        if (!op.summary) errors.push(`${where}: no summary; add one in openapi/overlays/${attr.spec}.yaml`)
        used.add(`${attr.spec} ${attr.method.toLowerCase()} ${attr.path}`)
      }
    }
  }
}
pages(ROOT)

for (const [name, overlay] of Object.entries(overlays)) {
  const gen = generated[name]
  for (const [path, item] of Object.entries(overlay.paths ?? {})) {
    for (const m of METHODS) {
      const over = item?.[m]
      if (!over) continue
      const where = `openapi/overlays/${name}.yaml: ${m.toUpperCase()} ${path}`
      let target = gen.paths?.[path]?.[m]
      if (over['x-instance-of']) {
        const [im, ip] = over['x-instance-of'].split(' ')
        target = gen.paths?.[ip]?.[im.toLowerCase()]
        if (!target) errors.push(`${where}: x-instance-of ${over['x-instance-of']} is not in openapi/${name}.yaml`)
      } else if (!target) {
        errors.push(`${where}: not in openapi/${name}.yaml (renamed or removed upstream?)`)
      }
      for (const p of over.parameters ?? []) {
        if (p.in === 'path' && !path.includes(`{${p.name}}`)) errors.push(`${where}: path parameter ${p.name} is not in the path`)
      }
    }
  }
  // New routes: generated, but on no page and not deliberately left off
  for (const [path, item] of Object.entries(gen.paths ?? {})) {
    for (const m of METHODS) {
      if (!item[m]) continue
      const over = overlay.paths?.[path]?.[m]
      if (over?.['x-undocumented'] || used.has(`${name} ${m} ${path}`)) continue
      // shown through a concrete instance
      const viaInstance = Object.entries(overlay.paths ?? {}).some(([p, it]) =>
        METHODS.some((mm) => it?.[mm]?.['x-instance-of'] === `${m.toUpperCase()} ${path}` && used.has(`${name} ${mm} ${p}`)))
      if (!viaInstance) errors.push(`openapi/${name}.yaml: ${m.toUpperCase()} ${path} is on no page; add an <ApiOperation> for it, or x-undocumented with a reason in openapi/overlays/${name}.yaml`)
    }
  }
}

// Each spec's release, against versions.json
const versions = JSON.parse(readFileSync(join(ROOT, '.vitepress/versions.json'), 'utf8'))
const newer = (a, b) => {
  const x = a.slice(1).split('.').map(Number), y = b.slice(1).split('.').map(Number)
  for (let i = 0; i < Math.max(x.length, y.length); i++) if ((x[i] ?? 0) !== (y[i] ?? 0)) return (x[i] ?? 0) > (y[i] ?? 0)
  return false
}
for (const [name, gen] of Object.entries(generated)) {
  const r = gen['x-release']
  const current = versions[r?.product]?.current
  if (!r || !current) errors.push(`openapi/${name}.yaml: no x-release naming registry or credentials; regenerate with npm run api-docs`)
  else if (r.version !== current) errors.push(`openapi/${name}.yaml: generated from ${r.product} ${r.version}, but the current ${r.product} release is ${current}; regenerate with npm run api-docs`)

  // x-since in the overlay: a valid version, no newer than the spec, on a field the generated spec has
  const since = (where, v) => {
    if (!VERSION.test(v ?? '')) errors.push(`openapi/overlays/${name}.yaml: ${where}: x-since "${v}" is not vX.Y.Z or vX.Y.Z.N`)
    else if (r?.version && newer(v, r.version)) errors.push(`openapi/overlays/${name}.yaml: ${where}: x-since ${v} is newer than the spec (${r.version})`)
  }
  for (const [schema, s] of Object.entries(overlays[name]?.components?.schemas ?? {})) {
    for (const [prop, over] of Object.entries(s?.properties ?? {})) {
      if (over?.['x-since'] === undefined) continue
      const where = `components.schemas.${schema}.properties.${prop}`
      if (!gen.components?.schemas?.[schema]?.properties?.[prop]) errors.push(`openapi/overlays/${name}.yaml: ${where} has x-since, but openapi/${name}.yaml has no such field`)
      since(where, over['x-since'])
    }
  }
  for (const [path, item] of Object.entries(overlays[name]?.paths ?? {})) {
    for (const m of METHODS) {
      for (const prm of item?.[m]?.parameters ?? []) if (prm['x-since'] !== undefined) since(`${m.toUpperCase()} ${path} parameter ${prm.name}`, prm['x-since'])
    }
  }
}

if (errors.length) {
  console.error(`API docs check failed (${errors.length}):\n` + errors.map((e) => `  - ${e}`).join('\n'))
  process.exit(1)
}
console.log(`API docs check passed: ${used.size} operations on the pages, every generated operation accounted for`)
