// Checks .vitepress/capabilities.json and the capability placeholders, before every build.
//
//   node scripts/capabilities/check.mjs
//
// It fails when:
//   - a capability has no id, a duplicate id, an unknown product or status, or no name
//   - "since" is not a release with release notes (<product>/releases/<since>.md), or is newer than the product's
//     current release in versions.json; In Development and Roadmap capabilities have no "since"
//   - "page" points to a page that doesn't exist, or to a heading that isn't on it
//   - a page has a {{status:<id>}} or {{capabilities:<product>}} placeholder that doesn't resolve
//   - CoreCapabilities.vue names a capability that isn't in capabilities.json
import { existsSync, readFileSync, readdirSync } from 'node:fs'
import { join, relative, resolve } from 'node:path'
import { PRODUCTS, STATUSES, CAPABILITIES, STATUS } from '../../.vitepress/capabilities.js'
import { VERSION, isNewer } from '../../.vitepress/versions.js'

const ROOT = resolve(new URL('../..', import.meta.url).pathname)
const read = (p) => readFileSync(join(ROOT, p), 'utf8')
const caps = JSON.parse(read('.vitepress/capabilities.json'))
const versions = JSON.parse(read('.vitepress/versions.json'))
const errors = []

// Heading anchors as VitePress makes them (@mdit-vue/shared slugify), or an explicit {#id}
const slugify = (s) => s.normalize('NFKD').replace(/[̀-ͯ]/g, '').replace(/[\u0000-\u001f]/g, '')
  .replace(/[\s~`!@#$%^&*()\-_+=[\]{}|\\;:"'“”‘’<>,.?/]+/g, '-').replace(/-{2,}/g, '-').replace(/^-+|-+$/g, '')
  .replace(/^(\d)/, '_$1').toLowerCase()
const plain = (h) => h.replace(/\{\{[^}]*\}\}/g, '').replace(/<[^>]+>/g, '').replace(/\[([^\]]*)\]\([^)]*\)/g, '$1')
  .replace(/[*`]/g, '').trim()
function anchors(file) {
  const out = new Set()
  let fence = false
  for (const line of read(file).split('\n')) {
    if (/^\s*(```|~~~)/.test(line)) fence = !fence
    const m = !fence && line.match(/^#{1,6}\s+(.*?)\s*$/)
    if (!m) continue
    const id = m[1].match(/\{#([^}]+)\}\s*$/)
    out.add(id ? id[1] : slugify(plain(m[1])))
  }
  return out
}
const pageFile = (path) => [`${path}.md`, `${path}/index.md`].find((f) => existsSync(join(ROOT, f)))

const ids = new Set()
for (const [i, c] of (caps.capabilities ?? []).entries()) {
  const at = `capabilities.json: ${c.id ?? `entry ${i + 1}`}`
  if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(c.id ?? '')) errors.push(`${at}: id must be lowercase words joined by hyphens`)
  if (ids.has(c.id)) errors.push(`${at}: duplicate id`)
  ids.add(c.id)
  if (!PRODUCTS[c.product]) errors.push(`${at}: product "${c.product}" is not one of ${Object.keys(PRODUCTS).join(', ')}`)
  if (!STATUSES[c.status]) errors.push(`${at}: status "${c.status}" is not one of ${Object.keys(STATUSES).join(', ')}`)
  if (!c.name) errors.push(`${at}: no name`)
  if (c.since !== undefined) {
    if (['in-development', 'roadmap'].includes(c.status)) errors.push(`${at}: an unreleased capability has no "since"`)
    else if (!VERSION.test(c.since)) errors.push(`${at}: since "${c.since}" is not vX.Y.Z or vX.Y.Z.N`)
    else {
      const products = c.product === 'both' ? ['registry', 'credentials'] : [c.product]
      const known = products.filter((p) => existsSync(join(ROOT, `${p}/releases/${c.since}.md`)))
      if (!known.length) errors.push(`${at}: since ${c.since} has no release notes (${products.map((p) => `${p}/releases/${c.since}.md`).join(' or ')})`)
      else if (known.every((p) => isNewer(c.since, versions[p].current))) errors.push(`${at}: since ${c.since} is newer than the current release`)
    }
  }
  if (!c.page) errors.push(`${at}: no page`)
  else {
    const [path, hash] = c.page.replace(/^\//, '').split('#')
    const file = pageFile(path)
    if (!file) errors.push(`${at}: page ${c.page} doesn't exist`)
    else if (hash && !anchors(file).has(hash)) errors.push(`${at}: ${file} has no heading #${hash}`)
  }
}

// Placeholders on the pages
function pages(dir) {
  for (const e of readdirSync(dir, { withFileTypes: true })) {
    if (['node_modules', '.vitepress', '.git', 'public', 'openapi', 'scripts'].includes(e.name)) continue
    const p = join(dir, e.name)
    if (e.isDirectory()) { pages(p); continue }
    if (!e.name.endsWith('.md') || e.name === 'README.md') continue
    const file = relative(ROOT, p)
    read(file).split('\n').forEach((line, i) => {
      for (const m of line.matchAll(STATUS)) if (!ids.has(m[1])) errors.push(`${file}:${i + 1}: ${m[0]}: no capability "${m[1]}" in capabilities.json`)
      for (const m of line.matchAll(CAPABILITIES)) if (m[1] && !PRODUCTS[m[1]]) errors.push(`${file}:${i + 1}: ${m[0]}: no product "${m[1]}"`)
    })
  }
}
pages(ROOT)

// The cards on learn/core-capabilities.md
const vue = '.vitepress/theme/components/CoreCapabilities.vue'
for (const m of read(vue).matchAll(/\bid: '([^']+)'/g)) if (!ids.has(m[1])) errors.push(`${vue}: no capability "${m[1]}" in capabilities.json`)

if (errors.length) {
  console.error(`Capability check failed (${errors.length}):\n${errors.map((e) => `  - ${e}`).join('\n')}`)
  process.exit(1)
}
console.log(`Capability check passed (${ids.size} capabilities).`)
