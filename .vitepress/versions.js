// Fills version placeholders in Markdown pages from .vitepress/versions.json. Used by the site build (config.mts),
// for the rendered pages, the search index and the Markdown copies, and by scripts/versions/check.mjs.
//
//   {{version:registry}}                      the current Registry release, e.g. v2.1.0
//   {{version:credentials}}                   the current Credentials release, e.g. v2.1.0.1
//   {{version:registry:id-gen-service}}       the image version that goes with the current Registry release
//   {{version:credentials:sunbird-rc-identity-service}}
//   {{version-compatibility}}                 a table of the Registry and Credentials releases that work together
//
// Placeholders work anywhere in a page, code blocks included.

export const PLACEHOLDER = /\{\{version:([a-z]+)(?::([a-z0-9-]+))?\}\}/g
export const COMPATIBILITY = /\{\{version-compatibility\}\}/g

// Release versions: v2.1.0, or four parts for a patch release of one product such as v2.1.0.1
export const VERSION = /^v\d+\.\d+\.\d+(\.\d+)?$/

// True when version a is newer than b: v2.1.0.1 is newer than v2.1.0 and older than v2.1.1
export function isNewer(a, b) {
  const x = a.slice(1).split('.').map(Number), y = b.slice(1).split('.').map(Number)
  for (let i = 0; i < Math.max(x.length, y.length); i++) if ((x[i] ?? 0) !== (y[i] ?? 0)) return (x[i] ?? 0) > (y[i] ?? 0)
  return false
}

// The products in versions.json (every key except the compatibility list)
export const components = (versions) => Object.keys(versions).filter((k) => k !== 'compatibility')

// The value for one placeholder, or an Error saying why there is none
export function resolveVersion(versions, component, image) {
  const c = component !== 'compatibility' && versions[component]
  if (!c) return new Error(`no component "${component}" in versions.json (use ${components(versions).join(' or ')})`)
  if (!image) return c.current
  const release = c.releases?.[c.current]
  if (!release) return new Error(`versions.json: ${component} has no images listed for its current release ${c.current}`)
  if (!(image in release)) return new Error(`versions.json: no image "${image}" in ${component} ${c.current}`)
  return release[image]
}

// The compatibility list as a Markdown table, newest Registry release first
export function compatibilityTable(versions) {
  const current = versions.credentials?.current
  const rows = (versions.compatibility ?? []).map((row) => {
    const creds = row.credentials.map((v) => `\`${v}\`${v === current ? ' (recommended)' : ''}`).join(', ')
    return `| \`${row.registry}\` | ${creds} |`
  })
  return ['| Registry | Credentials |', '| --- | --- |', ...rows].join('\n')
}

// Replaces every placeholder in src; throws on one that does not resolve, so a typo fails the build
export function applyVersions(src, versions, where = '') {
  return src
    .replace(COMPATIBILITY, () => compatibilityTable(versions))
    .replace(PLACEHOLDER, (match, component, image) => {
      const value = resolveVersion(versions, component, image)
      if (value instanceof Error) throw new Error(`${where ? `${where}: ` : ''}${match}: ${value.message}`)
      return value
    })
}
