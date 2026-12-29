// Contract check: sends real requests to running services and compares each response with what the API pages
// document (the generated spec merged with its overlay, as the pages show it):
//   - the status code must be one the operation documents;
//   - when the documented response for that code has a JSON example, the response must have the same shape: the
//     example's top-level keys (or, for a list, its first item's), and a string where the example is a string.
// Run by `npm run api-docs` while the services are up, or on its own against services already running:
//   node scripts/api-docs/contract.mjs                       # the api-docs ports (13332, 13333, 13000, 13400)
//   node scripts/api-docs/contract.mjs --compose             # the docs' Docker Compose ports (3332, 3333, 3000, 3400)
// The Credentials checks need the OID4VC service with ENABLE_AUTH off (scripts/api-docs/compose.yml, the Credentials
// setup). The Registry checks run against the docs' Registry Docker Compose setup, with its .env:
//   node scripts/api-docs/contract.mjs --registry <folder with .env>   # Registry 8081, Keycloak 8080, Claims on
// They create their own schemas, records and claims (with a time-based suffix), and with SIGNATURE_ENABLED=true in .env
// also verify and revoke a signed credential.
import { readFileSync } from 'node:fs'
import http from 'node:http'
import { join, resolve } from 'node:path'
import yaml from 'js-yaml'
import { buildSpec } from '../../.vitepress/theme/openapi-merge.js'

const ROOT = resolve(new URL('../..', import.meta.url).pathname)
const args = process.argv.slice(2)
const composePorts = args.includes('--compose')
const registryDir = args.includes('--registry') ? args[args.indexOf('--registry') + 1] : null
const BASE = composePorts
  ? { identity: 'http://localhost:3332', schema: 'http://localhost:3333', issue: 'http://localhost:3000', oid4vc: 'http://localhost:3400' }
  : { identity: 'http://localhost:13332', schema: 'http://localhost:13333', issue: 'http://localhost:13000', oid4vc: 'http://localhost:13400' }
BASE.registry = 'http://localhost:8081'
BASE.keycloak = 'http://127.0.0.1:8080'
const SPEC = {
  identity: 'identity-api', schema: 'schema-api', issue: 'issue-api', oid4vc: 'oid4vc-api',
  registry: 'registry-api', keycloak: 'keycloak-api',
}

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
// An example written as JSON text (a YAML block) is compared as the JSON it holds
const parsed = (v) => {
  if (typeof v !== 'string' || !/^\s*[[{]/.test(v)) return v
  try { return JSON.parse(v) } catch { return v }
}
function shapeProblems(example, actual, optional = []) {
  example = parsed(example)
  if (example === undefined) return []
  const te = typeOf(example)
  const ta = typeOf(actual)
  if (te !== ta) return [`the docs show ${te === 'array' ? 'a list' : `a ${te}`}, the service returned ${ta === 'array' ? 'a list' : `a ${ta}`}`]
  if (te === 'array') return example.length && actual.length ? shapeProblems(example[0], actual[0]) : []
  if (te !== 'object') return []
  const missing = Object.keys(example).filter((k) => !(k in actual) && !optional.includes(k))
  return missing.length ? [`missing ${missing.map((k) => `\`${k}\``).join(', ')}, which the docs' example has`] : []
}

const results = []
const ctx = {}
// The examples a response can match: the operation's own and its x-variants' (other documented requests to it)
function examplesFor(op, code) {
  const out = []
  for (const o of [op, ...Object.values(op['x-variants'] ?? {})]) {
    const r = o.responses?.[code]
    if (!r) continue
    const content = r.content ?? {}
    const json = content['application/json'] ?? Object.values(content)[0]
    const example = json?.example ?? Object.values(json?.examples ?? {})[0]?.value
    // x-contract-optional: fields the example shows that the response has only sometimes (paging links)
    out.push({ example, optional: r['x-contract-optional'] ?? [] })
  }
  return out
}

// loose: compare only the type, for responses whose fields depend on the entity's schema (a record, a credential)
async function call(service, method, path, { body, form, headers = {}, note, loose } = {}) {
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
  const res = service === 'keycloak' ? await keycloak(path, init) : await fetch(BASE[service] + path, init)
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
      const candidates = examplesFor(found.op, matched)
      const each = candidates.map(({ example, optional }) =>
        loose ? (typeOf(parsed(example)) === typeOf(data) || example === undefined ? [] : shapeProblems(example, data)) : shapeProblems(example, data, optional))
      // passes when any documented example (the operation's or a variant's) matches
      if (each.length && !each.some((p) => p.length === 0)) problems.push(...each[0])
    }
  }
  const shown = typeof data === "string" ? data : JSON.stringify(data)
  results.push({ label, status: res.status, problems, body: (res.status >= 400 || problems.length) && process.env.CONTRACT_VERBOSE ? shown.slice(0, 600) : '' })
  return { status: res.status, data }
}

// Keycloak signs a token with the address it was asked at, and the Registry trusts only http://keycloak:8080, so ask
// it at that host name (as try.py does, like curl's --resolve). fetch can't set Host, so use node:http.
function keycloak(path, init) {
  return new Promise((done, fail) => {
    const req = http.request(BASE.keycloak + path, { method: init.method, headers: { ...init.headers, Host: 'keycloak:8080' } }, (res) => {
      let text = ''
      res.on('data', (c) => (text += c))
      res.on('end', () => done({ status: res.statusCode, text: async () => text }))
    })
    req.on('error', fail)
    if (init.body) req.write(String(init.body))
    req.end()
  })
}

const need = (value, what) => {
  if (!value) throw new Error(`can't go on: ${what} (see the failure above)`)
  return value
}
const t = Date.now()
async function credentialsChecks() {
  // Identity: DIDs and signing
  const did = async (name) => (await call('identity', 'POST', '/did/generate', {
    body: { content: [{ method: 'rcw', alsoKnownAs: [`${name}-${t}`], services: [] }] },
  })).data?.[0]?.id
  ctx.issuer = need(await did('issuer'), 'no issuer DID')
  ctx.holder = need(await did('holder'), 'no holder DID')
  await call('identity', 'GET', `/did/resolve/${encodeURIComponent(ctx.issuer)}`)
  await call('identity', 'POST', '/utils/sign-jwt', { body: { DID: ctx.issuer, payload: { sub: 'contract-check' } } })
  await call('identity', 'POST', '/utils/verify-mdoc-issuer', { body: { certificate: 'AAAA' }, note: 'not a certificate', loose: true })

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
  const issueBody = {
    credential: {
      '@context': ['https://www.w3.org/2018/credentials/v1', { '@vocab': 'https://example.org/terms#' }],
      type: ['VerifiableCredential', 'ContractCheck'], issuer: ctx.issuer, issuanceDate: '2026-01-01T00:00:00Z',
      credentialSubject: { id: ctx.holder, name: 'Contract Check' },
    },
    credentialSchemaId: ctx.schemaId, credentialSchemaVersion: ctx.schemaVersion, tags: ['contract'],
  }
  const issued = (await call('issue', 'POST', '/credentials/issue', { body: issueBody })).data
  ctx.credential = issued?.credential
  ctx.credentialId = need(ctx.credential?.id, 'no credential was issued')
  const id = encodeURIComponent(ctx.credentialId)
  await call('issue', 'GET', `/credentials/${id}`, { headers: { Accept: 'application/json' } })
  await call('issue', 'GET', `/credentials/${id}`, { headers: { Accept: 'image/svg+xml' }, note: 'QR code' })
  await call('issue', 'POST', '/credentials/verify', { body: { verifiableCredential: ctx.credential } })
  await call('issue', 'GET', `/credentials/${id}/verify`)
  await call('issue', 'POST', '/credentials/search', { body: { subject: { id: ctx.holder } } })
  await call('issue', 'POST', '/credentials/search', { body: { subject: { id: `did:example:nobody-${t}` } }, note: 'no match' })
  await call('issue', 'GET', '/credentials/status-reasons?action=suspend')
  // Suspending needs a status list entry, and the setups' default is no status list: 409
  await call('issue', 'POST', `/credentials/${id}/suspend`, { body: { reasonCode: 'OTHER' }, note: 'without a status list' })
  await call('issue', 'POST', `/credentials/${id}/reinstate`, { body: { reasonCode: 'OTHER' }, note: 'not suspended' })
  await call('issue', 'POST', `/credentials/${id}/revoke`, { body: {}, note: 'without a reason' })
  await call('issue', 'POST', `/credentials/${id}/revoke`, { body: { reasonCode: 'ISSUED_IN_ERROR' } })
  await call('issue', 'GET', `/credentials/${id}/status-history`)
  const second = (await call('issue', 'POST', '/credentials/issue', { body: issueBody, note: 'to revoke with DELETE' })).data
  if (second?.credential?.id) await call('issue', 'DELETE', `/credentials/${encodeURIComponent(second.credential.id)}`)
  await call('issue', 'GET', `/credentials/${id}/verify`, { note: 'after revoking' })
  await call('issue', 'GET', `/credentials/revocation-list?issuerId=${encodeURIComponent(ctx.issuer)}`)

  // OID4VC: discovery, an offer, the token, proof of possession, the credential; a presentation request
  const meta = (await call('oid4vc', 'GET', '/.well-known/openid-credential-issuer')).data
  await call('oid4vc', 'GET', '/.well-known/openid-configuration')
  await call('oid4vc', 'GET', '/.well-known/oauth-authorization-server')
  await call('oid4vc', 'GET', '/.well-known/jwks.json')
  await call('oid4vc', 'GET', '/qr?data=contract-check')
  await call('oid4vc', 'GET', '/qr', { note: 'without data' })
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
}

async function registryChecks() {
  const env = Object.fromEntries(
    readFileSync(join(registryDir, '.env'), 'utf8').split('\n')
      .map((l) => l.match(/^\s*([A-Z0-9_]+)\s*=\s*(.*)\s*$/)).filter(Boolean).map((m) => [m[1], m[2].replace(/^["']|["']$/g, '')]),
  )
  const signed = env.SIGNATURE_ENABLED === 'true'
  const TOKEN = '/auth/realms/sunbird-rc/protocol/openid-connect/token'
  const bearer = (tok) => ({ Authorization: `Bearer ${tok}` })
  const token = async (form, note) => (await call('keycloak', 'POST', TOKEN, { form, note })).data?.access_token
  // Entity names are letters only: a suffix from the time, digits mapped to letters
  const suffix = t.toString().slice(-6).replace(/\d/g, (d) => 'abcdefghij'[d])
  const Teacher = `CcTeacher${suffix}`
  const Student = `CcStudent${suffix}`

  await call('registry', 'GET', '/health')
  await call('registry', 'GET', '/api/docs/swagger.json')
  const admin = need(await token({ grant_type: 'client_credentials', client_id: 'admin-api', client_secret: env.KEYCLOAK_SECRET }, 'admin-api client'), 'no admin token')
  const A = bearer(admin)

  // Schemas through the Schema API: the Student example from "Create your own schemas", and a Teacher to attest it
  const teacherSchema = {
    $schema: 'http://json-schema.org/draft-07/schema', type: 'object', title: Teacher, required: [Teacher],
    definitions: { [Teacher]: { $id: `#/properties/${Teacher}`, type: 'object', required: ['name', 'email', 'school'],
      properties: { name: { type: 'string' }, email: { type: 'string' }, school: { type: 'string' } } } },
    properties: { [Teacher]: { $ref: `#/definitions/${Teacher}` } },
    _osConfig: { roles: ['admin'], inviteRoles: ['admin'], ownershipAttributes: [{ email: '/email', mobile: '/email', userId: '/email' }] },
  }
  const studentSchema = {
    $schema: 'http://json-schema.org/draft-07/schema', type: 'object', title: Student, required: [Student],
    definitions: { [Student]: { $id: `#/properties/${Student}`, type: 'object', required: ['name', 'phoneNumber', 'email', 'school'],
      properties: { name: { type: 'string' }, phoneNumber: { type: 'string' }, email: { type: 'string' }, school: { type: 'string' }, passwordToken: { type: 'string' } } } },
    properties: { [Student]: { $ref: `#/definitions/${Student}` } },
    _osConfig: {
      uniqueIndexFields: ['phoneNumber'], privateFields: ['$.phoneNumber'], internalFields: ['$.school'],
      roles: ['admin'], inviteRoles: ['admin'],
      ownershipAttributes: [{ email: '/email', mobile: '/phoneNumber', userId: '/phoneNumber', password: '/passwordToken' }],
      attestationPolicies: [{
        name: 'studentInstituteAttest', additionalInput: { enrollmentNumber: { type: 'string' } },
        attestationProperties: { name: '$.name', educationDetails: '$.school' }, type: 'MANUAL',
        attestorPlugin: `did:internal:ClaimPluginActor?entity=${Teacher}`,
        conditions: '(ATTESTOR#$.school#.contains(REQUESTER#$.educationDetails#))',
      }],
    },
  }
  const schemaId = async (schema, status, note) => (await call('registry', 'POST', '/api/v1/Schema', {
    headers: A, body: { name: schema.title, schema: JSON.stringify(schema), ...(status && { status }) }, note,
  })).data?.result?.Schema?.osid
  need(await schemaId(teacherSchema, 'PUBLISHED', 'published'), 'no Teacher schema')
  const studentSchemaId = need(await schemaId(studentSchema, 'DRAFT', 'draft'), 'no Student schema')
  await call('registry', 'GET', `/api/v1/Schema/${studentSchemaId}`, { headers: A })
  await call('registry', 'PUT', `/api/v1/Schema/${studentSchemaId}`, { headers: A, body: { status: 'PUBLISHED' }, note: 'publish' })
  const scratchSchema = { ...teacherSchema, title: `CcScratch${suffix}`, required: [`CcScratch${suffix}`],
    definitions: { [`CcScratch${suffix}`]: teacherSchema.definitions[Teacher] }, properties: { [`CcScratch${suffix}`]: { $ref: `#/definitions/CcScratch${suffix}` } } }
  const scratchId = await schemaId(scratchSchema, 'DRAFT', 'draft, to delete')
  if (scratchId) await call('registry', 'DELETE', `/api/v1/Schema/${scratchId}`, { headers: A })

  // Records: invite a teacher and a student; both sign in
  const school = `Contract School ${suffix}`
  const teacherEmail = `teacher.${suffix}@example.org`
  const phone = `9${t.toString().slice(-9)}`
  const studentPassword = `Pw-${suffix}`
  const teacherId = need((await call('registry', 'POST', `/api/v1/${Teacher}/invite`, {
    headers: A, body: { name: 'Tara Teacher', email: teacherEmail, school },
  })).data?.result?.[Teacher]?.osid, 'no teacher record')
  const studentId = need((await call('registry', 'POST', `/api/v1/${Student}/invite`, {
    headers: A, body: { name: 'Sam Student', phoneNumber: phone, email: `student.${suffix}@example.org`, school, passwordToken: studentPassword },
  })).data?.result?.[Student]?.osid, 'no student record')
  const teacher = need(await token({ grant_type: 'password', client_id: 'registry-frontend', username: teacherEmail, password: env.KEYCLOAK_DEFAULT_USER_PASSWORD }, 'teacher signs in'), 'no teacher token')
  const student = need(await token({ grant_type: 'password', client_id: 'registry-frontend', username: phone, password: studentPassword }, 'student signs in, with the password field'), 'no student token')

  // The owner reads and updates their record; the administrator searches
  const own = (await call('registry', 'GET', `/api/v1/${Student}/${studentId}`, { headers: bearer(student), note: 'by its owner', loose: true })).data
  await call('registry', 'PUT', `/api/v1/${Student}/${studentId}`, { headers: bearer(student), body: { ...own, name: 'Sam S. Student' }, note: 'by its owner' })
  await call('registry', 'POST', `/api/v1/${Student}/search`, { headers: A, body: { filters: { school: { eq: school } } } })

  // Attestation: the student raises a claim, the teacher of the same school lists, reads and grants it
  await call('registry', 'POST', '/api/v1/send', {
    headers: bearer(student),
    body: { entityName: Student, entityId: studentId, name: 'studentInstituteAttest', additionalInput: { enrollmentNumber: 'E-1' } },
  })
  await new Promise((r) => setTimeout(r, 3000)) // the claim reaches the Claims service asynchronously
  const claims = (await call('registry', 'GET', `/api/v1/${Teacher}/claims`, { headers: bearer(teacher) })).data
  const list = Array.isArray(claims) ? claims : claims?.content ?? []
  const claimId = need(list.find((c) => c.entityId === studentId)?.id ?? list[0]?.id, 'no claim reached the teacher')
  await call('registry', 'GET', `/api/v1/${Teacher}/claims/${claimId}`, { headers: bearer(teacher) })
  await call('registry', 'POST', `/api/v1/${Teacher}/claims/${claimId}/attest`, { headers: bearer(teacher), body: { action: 'GRANT_CLAIM', notes: 'Checked' } })
  await call('registry', 'GET', `/api/v1/${Student}/attestationPolicies`, { headers: bearer(student) })

  // Signed credentials (Signature V2): verify by id, revoke, verify again
  if (signed) {
    const learner = need((await call('registry', 'POST', '/api/v1/Learner', {
      headers: A, body: { name: 'Bala Iyer', email: `bala.${suffix}@example.org`, course: 'Data Literacy', grade: 'B' },
    })).data?.result?.Learner?.osid, 'no Learner record')
    const record = (await call('registry', 'GET', `/api/v1/Learner/${learner}`, { headers: A, loose: true })).data
    await call('registry', 'GET', `/api/v1/Learner/${learner}`, { headers: { ...A, Accept: 'application/vc+ld+json' }, note: 'as a credential', loose: true })
    const credentialId = need(record?._osCredentialId, 'the record has no credential')
    await call('registry', 'POST', '/api/v1/verify', { body: { signedCredentials: credentialId }, note: 'by id' })
    await call('registry', 'POST', `/api/v1/Learner/${learner}/revoke`, { headers: A })
    await call('registry', 'POST', '/api/v1/verify', { body: { signedCredentials: credentialId }, note: 'by id, after revoking' })
    await call('registry', 'POST', `/api/v1/Learner/${learner}/revoke`, { headers: A, note: 'again' })
  }

  await call('registry', 'DELETE', `/api/v1/${Student}/${studentId}`, { headers: A })
}

try {
  if (registryDir) await registryChecks()
  else await credentialsChecks()
} catch (e) {
  results.push({ label: 'the run stopped', status: '-', problems: [String(e?.stack ?? e)] })
}

const failed = results.filter((r) => r.problems.length)
for (const r of results) console.log(`${r.problems.length ? 'FAIL' : 'ok  '} ${r.status}  ${r.label}${r.problems.map((p) => `\n       ${p}`).join('')}${r.body ? `\n       body: ${r.body}` : ''}`)
console.log(`\nAPI contract check: ${results.length - failed.length} of ${results.length} requests match the docs`)
if (failed.length) process.exit(1)
