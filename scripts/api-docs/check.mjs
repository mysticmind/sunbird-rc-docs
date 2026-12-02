// Checks the API pages against openapi/ and openapi/overlays/. Runs offline, before every build.
// Fails when:
//   - a page's <ApiOperation> names a spec, operation or variant that does not exist
//   - an overlay describes an operation the generated spec no longer has (the route was renamed or removed)
//   - an overlay names a path parameter the operation does not have
//   - a generated operation is on no page and not marked x-undocumented in its overlay (a new route)
//   - an operation shown on a page has no summary
import { readFileSync, readdirSync, existsSync } from 'node:fs'
import { join, relative, resolve } from 'node:path'
import yaml from 'js-yaml'
import { buildSpec, METHODS } from '../../.vitepress/theme/openapi-merge.js'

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
      for (const m of readFileSync(p, 'utf8').matchAll(/<ApiOperation\s+([^>]*?)\/>/g)) {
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

if (errors.length) {
  console.error(`API docs check failed (${errors.length}):\n` + errors.map((e) => `  - ${e}`).join('\n'))
  process.exit(1)
}
console.log(`API docs check passed: ${used.size} operations on the pages, every generated operation accounted for`)
