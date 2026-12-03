// Fills version placeholders in Markdown pages from .vitepress/versions.json. Used by the site build (config.mts),
// for the rendered pages, the search index and the Markdown copies, and by scripts/versions/check.mjs.
//
//   {{version:registry}}                      the current Registry release, e.g. v2.1.0
//   {{version:credentials}}                   the current Credentials release
//   {{version:registry:id-gen-service}}       the image version that goes with the current Registry release
//   {{version:credentials:sunbird-rc-identity-service}}
//
// Placeholders work anywhere in a page, code blocks included.

export const PLACEHOLDER = /\{\{version:([a-z]+)(?::([a-z0-9-]+))?\}\}/g

// The value for one placeholder, or an Error saying why there is none
export function resolveVersion(versions, component, image) {
  const c = versions[component]
  if (!c) return new Error(`no component "${component}" in versions.json (use ${Object.keys(versions).join(' or ')})`)
  if (!image) return c.current
  const release = c.releases?.[c.current]
  if (!release) return new Error(`versions.json: ${component} has no images listed for its current release ${c.current}`)
  if (!(image in release)) return new Error(`versions.json: no image "${image}" in ${component} ${c.current}`)
  return release[image]
}

// Replaces every placeholder in src; throws on one that does not resolve, so a typo fails the build
export function applyVersions(src, versions, where = '') {
  return src.replace(PLACEHOLDER, (match, component, image) => {
    const value = resolveVersion(versions, component, image)
    if (value instanceof Error) throw new Error(`${where ? `${where}: ` : ''}${match}: ${value.message}`)
    return value
  })
}
