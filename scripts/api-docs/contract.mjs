// Contract check: sends real requests to the running Credentials services and compares each response with what the
// API pages document (the generated spec merged with its overlay, as the pages show it):
//   - the status code must be one the operation documents;
//   - when the documented response for that code has a JSON example, the response must have the same shape: the
//     example's top-level keys (or, for a list, its first item's), and a string where the example is a string.
// Run by `npm run api-docs` while the services are up, or on its own against services already running:
//   node scripts/api-docs/contract.mjs                       # the api-docs ports (13332, 13333, 13000, 13400)
//   node scripts/api-docs/contract.mjs --compose             # the docs' Docker Compose ports (3332, 3333, 3000, 3400)
// It needs the OID4VC service with ENABLE_AUTH off (as in scripts/api-docs/compose.yml and the Credentials setup).
import { readFileSync } from 'node:fs'
import { join, resolve } from 'node:path'
import yaml from 'js-yaml'
import { buildSpec } from '../../.vitepress/theme/openapi-merge.js'

const ROOT = resolve(new URL('../..', import.meta.url).pathname)
const composePorts = process.argv.includes('--compose')
const BASE = composePorts
  ? { identity: 'http://localhost:3332', schema: 'http://localhost:3333', issue: 'http://localhost:3000', oid4vc: 'http://localhost:3400' }
  : { identity: 'http://localhost:13332', schema: 'http://localhost:13333', issue: 'http://localhost:13000', oid4vc: 'http://localhost:13400' }
const SPEC = { identity: 'identity-api', schema: 'schema-api', issue: 'issue-api', oid4vc: 'oid4vc-api' }

const load = (f) => yaml.load(readFileSync(join(ROOT, f), 'utf8'))
const specs = Object.fromEntries(
  Object.values(SPEC).map((name) => [name, buildSpec(load(`openapi/${name}.yaml`), load(`openapi/overlays/${name}.yaml`))]),
)

// The documented operation for a concrete path: match it against the spec's path templates
function operation(spec, method, path) {
  const bare = path.split('?')[0]
  const params = (tpl) => (tpl.match(/\{/g) ?? []).length
  const templates = Object.entries(spec.paths).sort(([a], [b]) => params(a) - params(b))
  for (const [tpl, item] of templates) {
    const re = new RegExp('^' + tpl.replace(/[.*+?^$()|[\]\\]/g, '\\$&').replace(/\\\{[^}]+\\\}|\{[^}]+\}/g, '[^/]+') + '$')
    if (re.test(bare) && item[method]) return { tpl, op: item[method] }
  }
  return null
}

const typeOf = (v) => (v === null ? 'null' : Array.isArray(v) ? 'array' : typeof v)
function shapeProblems(example, actual) {
  if (example === undefined) return []
  const te = typeOf(example)
  const ta = typeOf(actual)
  if (te !== ta) return [`the docs show ${te === 'array' ? 'a list' : `a ${te}`}, the service returned ${ta === 'array' ? 'a list' : `a ${ta}`}`]
  if (te === 'array') return example.length && actual.length ? shapeProblems(example[0], actual[0]) : []
  if (te !== 'object') return []
  const missing = Object.keys(example).filter((k) => !(k in actual))
  return missing.length ? [`missing ${missing.map((k) => `\`${k}\``).join(', ')}, which the docs' example has`] : []
}

const results = []
const ctx = {}
async function call(service, method, path, { body, form, headers = {}, note } = {}) {
  const spec = specs[SPEC[service]]
  const found = operation(spec, method.toLowerCase(), path)
  const init = { method, headers: { ...headers } }
  if (form) {
    init.body = new URLSearchParams(form)
    init.headers['Content-Type'] = 'application/x-www-form-urlencoded'
  } else if (body !== undefined) {
    init.body = JSON.stringify(body)
    init.headers['Content-Type'] = 'application/json'
  }
  const res = await fetch(BASE[service] + path, init)
  const text = await res.text()
  let data = text
  try { data = JSON.parse(text) } catch {}
  const label = `${method} ${found?.tpl ?? path} (${SPEC[service]})${note ? `, ${note}` : ''}`
  const problems = []
  if (!found) problems.push('no documented operation matches this path')
  else {
    const responses = found.op.responses ?? {}
    const documented = Object.keys(responses).filter((c) => c !== 'default')
    const code = String(res.status)
    // OpenAPI's `default` covers any status the operation doesn't list
    const matched = documented.includes(code) ? code : 'default' in responses ? 'default' : null
    if (!matched) problems.push(`returned ${code}; the docs list ${documented.join(', ') || 'no responses'}`)
    else {
      const content = responses[matched]?.content ?? {}
      const json = content['application/json'] ?? Object.values(content)[0]
      const example = json?.example ?? Object.values(json?.examples ?? {})[0]?.value
      problems.push(...shapeProblems(example, data))
    }
  }
  results.push({ label, status: res.status, problems })
  return { status: res.status, data }
}

const need = (value, what) => {
  if (!value) throw new Error(`can't go on: ${what} (see the failure above)`)
  return value
}
const t = Date.now()
try {
  // Identity: DIDs and signing
  const did = async (name) => (await call('identity', 'POST', '/did/generate', {
    body: { content: [{ method: 'rcw', alsoKnownAs: [`${name}-${t}`], services: [] }] },
  })).data?.[0]?.id
  ctx.issuer = need(await did('issuer'), 'no issuer DID')
  ctx.holder = need(await did('holder'), 'no holder DID')
  await call('identity', 'GET', `/did/resolve/${encodeURIComponent(ctx.issuer)}`)
  await call('identity', 'POST', '/utils/sign-jwt', { body: { DID: ctx.issuer, payload: { sub: 'contract-check' } } })

  // Credential Schema: a schema, opted into OpenID4VCI
  const schema = (await call('schema', 'POST', '/credential-schema', {
    body: {
      schema: {
        type: 'https://w3c-ccg.github.io/vc-json-schemas/', version: '1.0.0', name: `Contract Check ${t}`,
        author: ctx.issuer, authored: '2026-01-01T00:00:00Z',
        schema: {
          $id: `Contract-Check-${t}`, $schema: 'https://json-schema.org/draft/2019-09/schema', type: 'object',
          description: 'A credential for the contract check',
          properties: { id: { type: 'string' }, name: { type: 'string' } }, required: ['name'], additionalProperties: false,
        },
      },
      tags: ['contract'], status: 'PUBLISHED',
      oid4vciConfig: { oid4vciEnabled: true, oid4vciFormats: ['ldp_vc', 'jwt_vc_json'] },
    },
  })).data
  ctx.schemaId = need(schema?.schema?.id, 'the schema was not created')
  ctx.schemaVersion = schema?.schema?.version
  await call('schema', 'GET', `/credential-schema/${encodeURIComponent(ctx.schemaId)}`)
  await call('schema', 'GET', '/credential-schema/oid4vci-configs')

  // Credential Issuance: issue, read, render, verify, search, revoke
  const issued = (await call('issue', 'POST', '/credentials/issue', {
    body: {
      credential: {
        '@context': ['https://www.w3.org/2018/credentials/v1', { '@vocab': 'https://example.org/terms#' }],
        type: ['VerifiableCredential', 'ContractCheck'], issuer: ctx.issuer, issuanceDate: '2026-01-01T00:00:00Z',
        credentialSubject: { id: ctx.holder, name: 'Contract Check' },
      },
      credentialSchemaId: ctx.schemaId, credentialSchemaVersion: ctx.schemaVersion, tags: ['contract'],
    },
  })).data
  ctx.credential = issued?.credential
  ctx.credentialId = need(ctx.credential?.id, 'no credential was issued')
  const id = encodeURIComponent(ctx.credentialId)
  await call('issue', 'GET', `/credentials/${id}`, { headers: { Accept: 'application/json' } })
  await call('issue', 'GET', `/credentials/${id}`, { headers: { Accept: 'image/svg+xml' }, note: 'QR code' })
  await call('issue', 'POST', '/credentials/verify', { body: { verifiableCredential: ctx.credential } })
  await call('issue', 'GET', `/credentials/${id}/verify`)
  await call('issue', 'POST', '/credentials/search', { body: { subject: { id: ctx.holder } } })
  await call('issue', 'POST', '/credentials/search', { body: { subject: { id: `did:example:nobody-${t}` } }, note: 'no match' })
  await call('issue', 'DELETE', `/credentials/${id}`)
  await call('issue', 'GET', `/credentials/${id}/verify`, { note: 'after revoking' })
  await call('issue', 'GET', `/credentials/revocation-list?issuerId=${encodeURIComponent(ctx.issuer)}`)

  // OID4VC: discovery, an offer, the token, proof of possession, the credential; a presentation request
  const meta = (await call('oid4vc', 'GET', '/.well-known/openid-credential-issuer')).data
  await call('oid4vc', 'GET', '/.well-known/openid-configuration')
  await call('oid4vc', 'GET', '/.well-known/jwks.json')
  const offer = (await call('oid4vc', 'POST', '/oid4vc/offer', {
    body: { credential_configuration_id: ctx.schemaId, format: 'jwt_vc_json', claims: { name: 'Contract Check' } },
  })).data
  need(offer?.offer_id, 'no offer was created')
  await call('oid4vc', 'GET', `/oid4vc/offer/${encodeURIComponent(offer.offer_id)}`)
  const code = offer?.credential_offer?.grants?.['urn:ietf:params:oauth:grant-type:pre-authorized_code']?.['pre-authorized_code']
  const grant = { grant_type: 'urn:ietf:params:oauth:grant-type:pre-authorized_code', 'pre-authorized_code': code }
  const token = (await call('oid4vc', 'POST', '/oid4vc/token', { form: grant })).data
  need(token?.access_token, 'no access token')
  await call('oid4vc', 'POST', '/oid4vc/token', { form: grant, note: 'the same code again' })
  const pop = (await call('identity', 'POST', '/utils/sign-jwt', {
    body: { DID: ctx.holder, payload: { aud: meta?.credential_issuer, nonce: token?.c_nonce }, header: { typ: 'openid4vci-proof+jwt' } },
    note: 'proof of possession',
  })).data?.jwt
  await call('oid4vc', 'POST', '/oid4vc/credential', {
    body: { proof: { proof_type: 'jwt', jwt: pop } }, headers: { Authorization: `Bearer ${token?.access_token}` },
  })
  const vp = (await call('oid4vc', 'POST', '/vp/request', {
    body: { dcql_query: { credentials: [{ id: 'c', format: 'jwt_vc_json', claims: [{ path: ['credentialSubject', 'name'] }] }] } },
  })).data
  if (vp?.transaction_id) await call('oid4vc', 'GET', `/vp/status/${encodeURIComponent(vp.transaction_id)}`)
} catch (e) {
  results.push({ label: 'the run stopped', status: '-', problems: [String(e?.stack ?? e)] })
}

const failed = results.filter((r) => r.problems.length)
for (const r of results) console.log(`${r.problems.length ? 'FAIL' : 'ok  '} ${r.status}  ${r.label}${r.problems.map((p) => `\n       ${p}`).join('')}`)
console.log(`\nAPI contract check: ${results.length - failed.length} of ${results.length} requests match the docs`)
if (failed.length) process.exit(1)
