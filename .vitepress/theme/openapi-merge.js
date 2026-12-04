// Merges a hand-written overlay (openapi/overlays/<spec>.yaml) into a generated OpenAPI spec. Shared by
// ApiOperation.vue, which renders the result, and scripts/check-api-docs.mjs, which checks it, so both see the
// same thing.
//
// - Objects merge key by key; the overlay wins.
// - `parameters` merge by name and location, so the generated names and required flags stay unless the overlay
//   overrides them; an overlay parameter with `x-remove: true` drops a generated one (one that the code declares
//   but ignores).
// - Any other array in the overlay replaces the spec's.
// - An overlay object with `x-remove: true` drops that key from the spec (a response code the code doesn't return).
//
// Overlay-only extensions, read by the check:
// - x-instance-of: "<METHOD> <generated path>"  an operation the pages show with a concrete path (the Schema API is
//   the generic entity API with entityName=Schema)
// - x-external: "<service>"                     an operation of another service (Keycloak's token endpoint)
// - x-undocumented: "<reason>"                  a generated operation deliberately left off the pages

const isObj = (v) => v !== null && typeof v === 'object' && !Array.isArray(v)

function mergeParameters(base = [], over = []) {
  const key = (p) => `${p.in}:${p.name}`
  const out = base.map((p) => ({ ...p }))
  for (const p of over) {
    const i = out.findIndex((b) => key(b) === key(p))
    if (p['x-remove']) {
      if (i >= 0) out.splice(i, 1)
    } else if (i >= 0) out[i] = merge(out[i], p)
    else out.push(p)
  }
  return out
}

export function merge(base, over) {
  if (over === undefined) return base
  if (!isObj(over) || !isObj(base)) return over
  const out = { ...base }
  for (const [k, v] of Object.entries(over)) {
    if (isObj(v) && v['x-remove'] === true) {
      delete out[k]
      continue
    }
    out[k] = k === 'parameters' && Array.isArray(v) ? mergeParameters(base[k], v) : merge(base[k], v)
  }
  return out
}

const METHODS = ['get', 'put', 'post', 'delete', 'patch']

// The spec the pages show: the generated spec with its overlay merged in. An overlay operation marked
// x-instance-of starts from the generated operation it names, keeping only the path parameters its own path has.
export function buildSpec(generated, overlay) {
  const spec = merge(generated, overlay ?? {})
  for (const [path, item] of Object.entries(overlay?.paths ?? {})) {
    for (const method of METHODS) {
      const over = item?.[method]
      if (!over?.['x-instance-of']) continue
      const [m, p] = over['x-instance-of'].split(' ')
      const target = generated.paths?.[p]?.[m.toLowerCase()]
      if (!target) continue
      const op = merge(target, over)
      op.parameters = (op.parameters ?? []).filter((x) => x.in !== 'path' || path.includes(`{${x.name}}`))
      spec.paths[path][method] = op
    }
  }
  return spec
}

export { METHODS }
