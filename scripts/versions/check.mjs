// Checks .vitepress/versions.json and the version placeholders on the pages.
//
//   node scripts/versions/check.mjs                         offline, before every build
//   node scripts/versions/check.mjs --online                also asks GHCR and GitHub (npm run check-versions)
//   node scripts/versions/check.mjs --online --fail-on-new  also fails on a newer tag (the weekly workflow)
//
// Offline, it fails when:
//   - versions.json is malformed: a version is not vX.Y.Z or vX.Y.Z.N, a product's current release has no images
//     listed, an image is listed under both products, or the compatibility list leaves out the current releases
//   - a page has a {{version:...}} placeholder that does not resolve
//   - a page outside the release notes types an image tag (ghcr.io/sunbird-rc/<image>:vX.Y.Z) instead of using a
//     placeholder. Release notes record what shipped, so they keep their versions as written.
//
// Online, it also fails when:
//   - an image version in versions.json does not exist on GHCR
//   - the upstream docker-compose.yml at the current Registry release uses a Sunbird RC image that versions.json
//     does not list
// and reports an image with a newer tag on GHCR than the one listed (a failure with --fail-on-new).
import { readFileSync, readdirSync } from 'node:fs'
import { join, relative, resolve } from 'node:path'
import { PLACEHOLDER, VERSION, components, resolveVersion } from '../../.vitepress/versions.js'

const ROOT = resolve(new URL('../..', import.meta.url).pathname)
const ONLINE = process.argv.includes('--online')
const FAIL_ON_NEW = process.argv.includes('--fail-on-new')
const versions = JSON.parse(readFileSync(join(ROOT, '.vitepress/versions.json'), 'utf8'))
const errors = []
const notes = []

// v2.1.0.1 is newer than v2.1.0 and older than v2.1.1
const parts = (v) => v.slice(1).split('.').map(Number)
const newer = (a, b) => {
  const x = parts(a), y = parts(b)
  for (let i = 0; i < Math.max(x.length, y.length); i++) if ((x[i] ?? 0) !== (y[i] ?? 0)) return (x[i] ?? 0) > (y[i] ?? 0)
  return false
}

// versions.json itself
const owner = {}
for (const component of components(versions)) {
  const c = versions[component]
  if (!VERSION.test(c.current ?? '')) errors.push(`versions.json: ${component}.current "${c.current}" is not vX.Y.Z or vX.Y.Z.N`)
  if (!c.releases?.[c.current]) errors.push(`versions.json: ${component} has no images listed for its current release ${c.current}`)
  for (const [release, images] of Object.entries(c.releases ?? {})) {
    if (!VERSION.test(release)) errors.push(`versions.json: ${component} release "${release}" is not vX.Y.Z or vX.Y.Z.N`)
    for (const [image, version] of Object.entries(images)) {
      if (!VERSION.test(version)) errors.push(`versions.json: ${component} ${release} ${image} "${version}" is not vX.Y.Z or vX.Y.Z.N`)
      if (owner[image] && owner[image] !== component) errors.push(`versions.json: ${image} is listed under both ${owner[image]} and ${component}`)
      owner[image] = component
    }
  }
}
const compatibility = versions.compatibility ?? []
for (const row of compatibility) {
  for (const v of [row.registry, ...(row.credentials ?? [])]) {
    if (!VERSION.test(v ?? '')) errors.push(`versions.json: compatibility has "${v}", which is not vX.Y.Z or vX.Y.Z.N`)
  }
}
const currentRow = compatibility.find((row) => row.registry === versions.registry?.current)
if (!currentRow) errors.push(`versions.json: compatibility has no row for the current Registry release ${versions.registry?.current}`)
else if (!currentRow.credentials?.includes(versions.credentials?.current)) {
  errors.push(`versions.json: compatibility does not pair Registry ${versions.registry.current} with the current Credentials release ${versions.credentials?.current}`)
}

// The pages
const isReleaseNotes = (file) => file.split('/').includes('releases')
function pages(dir) {
  for (const e of readdirSync(dir, { withFileTypes: true })) {
    if (['node_modules', '.vitepress', '.git', 'public', 'openapi', 'scripts'].includes(e.name)) continue
    const p = join(dir, e.name)
    if (e.isDirectory()) { pages(p); continue }
    if (!e.name.endsWith('.md') || e.name === 'README.md') continue
    const file = relative(ROOT, p)
    readFileSync(p, 'utf8').split('\n').forEach((line, i) => {
      const where = `${file}:${i + 1}`
      for (const m of line.matchAll(PLACEHOLDER)) {
        const value = resolveVersion(versions, m[1], m[2])
        if (value instanceof Error) errors.push(`${where}: ${m[0]}: ${value.message}`)
      }
      if (isReleaseNotes(file)) return
      for (const m of line.matchAll(/ghcr\.io\/sunbird-rc\/([a-z0-9-]+):(v\d+\.\d+\.\d+(?:\.\d+)?)/g)) {
        const hint = owner[m[1]] ? `{{version:${owner[m[1]]}:${m[1]}}}` : `a placeholder, after adding ${m[1]} to versions.json`
        errors.push(`${where}: ${m[0]} is typed in; use ${hint}`)
      }
    })
  }
}
pages(ROOT)

// GHCR and upstream
async function tags(image) {
  const token = (await (await fetch(`https://ghcr.io/token?scope=repository:sunbird-rc/${image}:pull`)).json()).token
  const res = await fetch(`https://ghcr.io/v2/sunbird-rc/${image}/tags/list?n=1000`, { headers: { Authorization: `Bearer ${token}` } })
  if (!res.ok) return null
  return (await res.json()).tags ?? []
}

if (ONLINE) {
  for (const component of components(versions)) {
    const c = versions[component]
    for (const [image, version] of Object.entries(c.releases?.[c.current] ?? {})) {
      const all = await tags(image)
      if (!all) { errors.push(`GHCR: no image ghcr.io/sunbird-rc/${image} (${component})`); continue }
      if (!all.includes(version)) errors.push(`GHCR: ghcr.io/sunbird-rc/${image} has no tag ${version} (${component} ${c.current})`)
      const latest = all.filter((t) => VERSION.test(t)).reduce((a, b) => (!a || newer(b, a) ? b : a), null)
      if (latest && newer(latest, version)) notes.push(`GHCR: ghcr.io/sunbird-rc/${image} has ${latest}, newer than ${version} (${component})`)
    }
  }
  // Every Sunbird RC image the release's compose file pulls should be listed. Through the GitHub API
  // (raw.githubusercontent.com is blocked on some networks); GITHUB_TOKEN raises the rate limit.
  const release = versions.registry.current
  const url = `https://api.github.com/repos/Sunbird-RC/sunbird-rc-core/contents/docker-compose.yml?ref=${release}`
  const headers = { Accept: 'application/vnd.github.raw' }
  if (process.env.GITHUB_TOKEN) headers.Authorization = `Bearer ${process.env.GITHUB_TOKEN}`
  const res = await fetch(url, { headers })
  if (!res.ok) errors.push(`upstream: could not fetch ${url} (${res.status})`)
  else {
    const used = new Set([...(await res.text()).matchAll(/ghcr\.io\/sunbird-rc\/([a-z0-9-]+)/g)].map((m) => m[1]))
    for (const image of used) if (!owner[image]) errors.push(`upstream: docker-compose.yml at ${release} uses ghcr.io/sunbird-rc/${image}, which versions.json does not list`)
  }
}

if (FAIL_ON_NEW) errors.push(...notes)
else for (const n of notes) console.log(`note: ${n}`)
if (errors.length) {
  console.error(`Version check failed (${errors.length}):\n${errors.map((e) => `  - ${e}`).join('\n')}`)
  process.exit(1)
}
console.log(`Version check passed${ONLINE ? ' (with GHCR and upstream)' : ''}.`)
