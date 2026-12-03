// Fills capability placeholders in Markdown pages from .vitepress/capabilities.json. Used by the site build
// (config.mts, alongside versions.js) and by scripts/capabilities/check.mjs.
//
//   {{capabilities}}               the capability matrix: every capability with its component, status and release
//   {{capabilities:registry}}      only one product's rows (registry, credentials or both)
//   {{capability-statuses}}        the table of status labels and what they mean
//   {{status:<id>}}                a status badge for one capability, e.g. {{status:credentials-mdoc}}
//
// capabilities.json is the one place a capability's status is recorded; the matrix, the badges and the cards on
// learn/core-capabilities.md (CoreCapabilities.vue) all read it.

export const STATUSES = {
  released: { label: 'Released', badge: 'tip', meaning: 'Available in a published release and supported.' },
  'opt-in': { label: 'Released (opt-in)', badge: 'info', meaning: 'Released and supported, but off until you turn it on.' },
  experimental: { label: 'Experimental', badge: 'warning', meaning: 'Available, but incomplete or untested; may change. Not recommended for production.' },
  legacy: { label: 'Legacy', badge: 'warning', meaning: 'Still works, kept for existing deployments; not recommended for new ones.' },
  'in-development': { label: 'In Development', badge: 'info', meaning: 'Actively being built; not yet in a release.' },
  roadmap: { label: 'Roadmap', badge: 'info', meaning: 'Planned for a future release; scope may change.' },
}
export const PRODUCTS = { registry: 'Registry', credentials: 'Credentials', both: 'Registry + Credentials' }

export const CAPABILITIES = /\{\{capabilities(?::([a-z]+))?\}\}/g
export const CAPABILITY_STATUSES = /\{\{capability-statuses\}\}/g
export const STATUS = /\{\{status:([a-z0-9-]+)\}\}/g

// The matrix as a Markdown table, in the order of capabilities.json
export function capabilityTable(caps, product) {
  const rows = caps.capabilities
    .filter((c) => !product || c.product === product)
    .map((c) => {
      const name = c.page ? `[${c.name}](${c.page})` : c.name
      const note = c.note ? ` (${c.note})` : ''
      return `| ${PRODUCTS[c.product]} | ${name}${note} | ${STATUSES[c.status].label} | ${c.since ?? ''} |`
    })
  return ['| Component | Capability | Status | Since |', '| --- | --- | --- | --- |', ...rows].join('\n')
}

export function statusTable() {
  const rows = Object.values(STATUSES).map((s) => `| **${s.label}** | ${s.meaning} |`)
  return ['| Label | Meaning |', '| --- | --- |', ...rows].join('\n')
}

export function statusBadge(caps, id) {
  const c = caps.capabilities.find((x) => x.id === id)
  if (!c) return new Error(`no capability "${id}" in capabilities.json`)
  const s = STATUSES[c.status]
  return `<Badge type="${s.badge}" text="${s.label}" />`
}

// Replaces every capability placeholder in src; throws on one that does not resolve, so a typo fails the build
export function applyCapabilities(src, caps, where = '') {
  const fail = (match, msg) => { throw new Error(`${where ? `${where}: ` : ''}${match}: ${msg}`) }
  return src
    .replace(CAPABILITY_STATUSES, () => statusTable())
    .replace(CAPABILITIES, (match, product) => {
      if (product && !PRODUCTS[product]) fail(match, `no product "${product}" (use ${Object.keys(PRODUCTS).join(', ')})`)
      return capabilityTable(caps, product)
    })
    .replace(STATUS, (match, id) => {
      const badge = statusBadge(caps, id)
      if (badge instanceof Error) fail(match, badge.message)
      return badge
    })
}
