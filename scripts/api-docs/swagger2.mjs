// Converts a Swagger 2.0 document (the Registry's runtime swagger, the metrics service's spec) to the OpenAPI 3
// shape ApiOperation reads: body and formData parameters become a requestBody, response schemas move under content,
// and definitions become components.schemas.
const METHODS = ['get', 'put', 'post', 'delete', 'patch']

function refs(node) {
  if (Array.isArray(node)) return node.map(refs)
  if (!node || typeof node !== 'object') return node
  return Object.fromEntries(Object.entries(node).map(([k, v]) =>
    [k, k === '$ref' && typeof v === 'string' ? v.replace('#/definitions/', '#/components/schemas/') : refs(v)]))
}

function operation(op, consumes) {
  const out = { ...op }
  delete out.consumes; delete out.produces; delete out.security
  const params = op.parameters ?? []
  const body = params.find((p) => p.in === 'body')
  const form = params.filter((p) => p.in === 'formData')
  out.parameters = params.filter((p) => !['body', 'formData'].includes(p.in)).map(({ type, format, items, enum: e, default: d, ...p }) =>
    ({ ...p, schema: Object.fromEntries(Object.entries({ type, format, items, enum: e, default: d }).filter(([, v]) => v !== undefined)) }))
  if (!out.parameters.length) delete out.parameters
  if (body) out.requestBody = { required: !!body.required, description: body.description, content: { 'application/json': { schema: refs(body.schema) } } }
  else if (form.length) {
    const multipart = form.some((p) => p.type === 'file')
    out.requestBody = {
      required: true,
      content: {
        [multipart ? 'multipart/form-data' : (consumes?.[0] ?? 'application/x-www-form-urlencoded')]: {
          schema: {
            type: 'object',
            properties: Object.fromEntries(form.map((p) => [p.name, p.type === 'file' ? { type: 'string', format: 'binary' } : { type: p.type, description: p.description }])),
            required: form.filter((p) => p.required).map((p) => p.name),
          },
        },
      },
    }
  }
  out.responses = Object.fromEntries(Object.entries(op.responses ?? {}).map(([code, r]) =>
    [String(code), { description: r.description ?? '', ...(r.schema ? { content: { 'application/json': { schema: refs(r.schema) } } } : {}) }]))
  return out
}

export function swagger2ToOpenApi3(doc) {
  const paths = {}
  for (const [path, item] of Object.entries(doc.paths ?? {})) {
    for (const m of METHODS) if (item[m]) (paths[path] ??= {})[m] = operation(item[m], item[m].consumes ?? doc.consumes)
  }
  return {
    openapi: '3.0.0',
    info: doc.info ?? {},
    paths,
    components: { schemas: refs(doc.definitions ?? {}) },
  }
}
