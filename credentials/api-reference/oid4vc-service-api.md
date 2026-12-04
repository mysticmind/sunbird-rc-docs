---
title: "OID4VC service API"
---

# OID4VC service API

<ApiVersion spec="oid4vc-api" />

The **oid4vc-service** implements OpenID for Verifiable Credential Issuance (**OID4VCI**) and OpenID for Verifiable Presentations (**OID4VP**) for the Sunbird RC stack. It issues and verifies credentials in multiple formats (`jwt_vc_json`, `ldp_vc`, `vc+sd-jwt`, and `mso_mdoc`, which is experimental) and supports the [W3C VC Render Method](https://www.w3.org/TR/vc-render-method/) for rendering credentials visually.

> **Prerequisite:** the Credentials services running: Postgres, Vault, Identity, Credential Schema, Credential Issuance and the OID4VC service (`identity`, `credential-schema`, `credential` and `oid4vc-service` in the Docker Compose and Helm setups), plus Redis when `SESSION_STORE=redis`.

> **Authentication:** with `ENABLE_AUTH=true`, the issuer/verifier-side endpoints `POST /oid4vc/offer`, `POST /vp/request` and `GET /vp/status/:id` require an `Authorization: Bearer <token>` header, checked against the realm in `JWKS_URI` (any valid token from that realm; there is no role check). The wallet-facing endpoints stay open.
>
> * **With the Registry** (Docker Compose or Helm), authentication is on, using the setup's Keycloak. The examples send the token from the `issuer_token` variable; get it, in the Registry's folder, as [Try it](/registry/install/docker-compose#try-it) does:
>   `source .env; issuer_token=$(curl -s --resolve keycloak:8080:127.0.0.1 http://keycloak:8080/auth/realms/sunbird-rc/protocol/openid-connect/token -d grant_type=client_credentials -d client_id=admin-api -d client_secret="$KEYCLOAK_SECRET" | jq -r .access_token)`
> * **Credentials only**, authentication is off unless you point it at your own provider: leave the `Authorization` line out.
> * **In production**, the gateway refuses those three calls from outside: make them to the service directly, from inside.

#### Base URLs

| Variable          | Default value           | Service                   |
| ----------------- | ----------------------- | ------------------------- |
| `identity_base`   | `http://localhost:3332` | identity-service          |
| `schema_base`     | `http://localhost:3333` | credential-schema service |
| `credential_base` | `http://localhost:3000` | credentials-service       |
| `oid4vc_base`     | `http://localhost:3400` | oid4vc-service            |

The requests below use the Postman collection's variables, in double braces, plus three of this page's own (`issuer_token`, `credential_issuer`, `vp_client_id`). To run them in a shell, set each one as a shell variable and use `$name` in its place. The request bodies are in single quotes, where `$name` doesn't expand: close the quotes around it, as in `'{"credential_configuration_id": "'"$schema_id"'"}'`, or build the body with `jq -n --arg`. The values each step returns, saved to a file with `> out.json`:

```bash
oid4vc_base=http://localhost:3400 identity_base=http://localhost:3332 schema_base=http://localhost:3333 credential_base=http://localhost:3000
credential_issuer=$(curl -s $oid4vc_base/.well-known/openid-credential-issuer | jq -r .credential_issuer)
```

| Step | Sets | From its response |
| --- | --- | --- |
| `POST /did/generate`, once per DID | `issuer_did`, `holder_did` (and `impostor_did` for the negative tests) | `jq -r '.[0].id'` |
| `POST /credential-schema` | `schema_id` | `jq -r '.schema.id'` |
| `POST /oid4vc/offer` | `offer_id`, `pre_auth_code` | `jq -r .offer_id`; `jq -r '.credential_offer.grants["urn:ietf:params:oauth:grant-type:pre-authorized_code"]["pre-authorized_code"]'` |
| `POST /oid4vc/token` | `access_token`, `c_nonce` | `jq -r .access_token`, `jq -r .c_nonce` |
| `POST /utils/sign-jwt` | `pop_jwt`, `vp_jwt` | `jq -r .jwt` |
| `POST /oid4vc/credential` | `issued_credential` | `jq -r .credential` |
| `POST /vp/request` | `vp_transaction_id`, `vp_request_uri` | `jq -r .transaction_id`, `jq -r .request_uri` |
| `GET` the request object | `vp_nonce`, `vp_state`, `vp_client_id` | `jq -r .nonce`, `.state`, `.client_id` |


***

### 0. Discovery

Read-only endpoints for service health and OID4VC/OIDC metadata discovery.

#### Health check

::: code-group
```shell [cURL]
curl --location --request GET '{{oid4vc_base}}/health'
```
```shell [HTTPie]
http GET '{{oid4vc_base}}/health'
```
:::

Returns `200 OK` when the service is up.

#### Issuer metadata

::: code-group
```shell [cURL]
curl --location --request GET '{{oid4vc_base}}/.well-known/openid-credential-issuer'
```
```shell [HTTPie]
http GET '{{oid4vc_base}}/.well-known/openid-credential-issuer'
```
:::

Returns the OID4VCI Credential Issuer Metadata document (supported credential configurations, formats, endpoints).

#### Authorization Server metadata

::: code-group
```shell [cURL]
curl --location --request GET '{{oid4vc_base}}/.well-known/openid-configuration'
```
```shell [HTTPie]
http GET '{{oid4vc_base}}/.well-known/openid-configuration'
```
:::

Returns the OAuth2/OIDC Authorization Server metadata document.

#### JWKS

::: code-group
```shell [cURL]
curl --location --request GET '{{oid4vc_base}}/.well-known/jwks.json'
```
```shell [HTTPie]
http GET '{{oid4vc_base}}/.well-known/jwks.json'
```
:::

Returns the JWT-signing keys of the Identity service's DIDs, used by wallets and verifiers to check signatures. A DID gets that key the first time it signs a JWT (a `jwt_vc_json` or `vc+sd-jwt` credential, or an OpenID4VCI exchange), so the set is empty until then. A JsonWebKey2020 DID signs with its own P-256 key instead, which isn't listed.

***

### 1. Setup: Schemas & DIDs

Endpoints on `identity-service` and `credential-schema` used to prepare issuer/holder DIDs and an OID4VCI-enabled credential schema before running any issuance flow.

#### Generate a DID

::: code-group
```shell [cURL]
curl --location --request POST '{{identity_base}}/did/generate' \
--header 'Content-Type: application/json' \
--data-raw '{
  "content": [
    {
      "alsoKnownAs": ["postman-issuer"],
      "services": [],
      "method": "rcw"
    }
  ]
}'
```
```shell [HTTPie]
printf '{
  "content": [
    {
      "alsoKnownAs": ["postman-issuer"],
      "services": [],
      "method": "rcw"
    }
  ]
}'| http POST '{{identity_base}}/did/generate' \
 Content-Type:'application/json'
```
:::

> Pass `"keyPairType": "JsonWebKey2020"` to generate an EC P-256 key pair (required for `mso_mdoc` issuer DIDs; see Section 6).

**Response**: array of DID Documents, e.g. `id: "did:rcw:..."`. Used to generate issuer, holder, and impostor DIDs.

#### Create an OID4VCI-enabled credential schema

::: code-group
```shell [cURL]
curl --location --request POST '{{schema_base}}/credential-schema' \
--header 'Content-Type: application/json' \
--data-raw '{
  "schema": {
    "type": "https://w3c-ccg.github.io/vc-json-schemas/",
    "version": "1.0.0",
    "name": "OID4VC Pilot Credential",
    "author": "{{issuer_did}}",
    "authored": "2026-01-01T00:00:00.000Z",
    "schema": {
      "$id": "OID4VC-Pilot-Credential-1.0",
      "$schema": "https://json-schema.org/draft/2019-09/schema",
      "description": "Pilot credential for OID4VC Postman collection testing",
      "type": "object",
      "properties": { "name": { "type": "string" } },
      "required": ["name"],
      "additionalProperties": true
    }
  },
  "tags": ["oid4vc-pilot"],
  "status": "PUBLISHED",
  "oid4vciConfig": {
    "oid4vciEnabled": true,
    "oid4vciFormats": ["ldp_vc", "jwt_vc_json"],
    "display": [{ "name": "OID4VC Pilot Credential", "locale": "en-US" }]
  }
}'
```
```shell [HTTPie]
printf '{
  "schema": {
    "type": "https://w3c-ccg.github.io/vc-json-schemas/",
    "version": "1.0.0",
    "name": "OID4VC Pilot Credential",
    "author": "{{issuer_did}}",
    "authored": "2026-01-01T00:00:00.000Z",
    "schema": {
      "$id": "OID4VC-Pilot-Credential-1.0",
      "$schema": "https://json-schema.org/draft/2019-09/schema",
      "description": "Pilot credential for OID4VC Postman collection testing",
      "type": "object",
      "properties": { "name": { "type": "string" } },
      "required": ["name"],
      "additionalProperties": true
    }
  },
  "tags": ["oid4vc-pilot"],
  "status": "PUBLISHED",
  "oid4vciConfig": {
    "oid4vciEnabled": true,
    "oid4vciFormats": ["ldp_vc", "jwt_vc_json"],
    "display": [{ "name": "OID4VC Pilot Credential", "locale": "en-US" }]
  }
}'| http POST '{{schema_base}}/credential-schema' \
 Content-Type:'application/json'
```
:::

The key part enabling OID4VCI is the `oid4vciConfig` block:

| Field | Description |
| --- | --- |
| `oid4vciEnabled` | Must be `true`, and the schema PUBLISHED, for the schema to be offerable via `/oid4vc/offer`. |
| `oid4vciFormats` | One or more of `jwt_vc_json`, `ldp_vc`, `vc+sd-jwt`, `mso_mdoc` (experimental). Defaults to `ldp_vc`. |
| `display` | Human-readable display metadata surfaced in issuer metadata / wallets. |
| `vct` | (SD-JWT only) the Verifiable Credential Type identifier. Optional: defaults to the schema name; a value that isn't a URI is published as `<PUBLIC_URL>/vct/<slug>`. |
| `mdoc` | (mso_mdoc only) `{ docType, namespace, elementMapping? }` per ISO/IEC 18013-5; `elementMapping` maps a claim name to another `{ namespace, elementIdentifier }`. |
| `renderMethod` | (optional, experimental) embeds a W3C VC Render Method template in `ldp_vc` and `jwt_vc_json` credentials: `{ type, name, url }` or `{ type, name, svg }`. |

**Response**: `201 Created` with the persisted schema, including `schema.id` (a `did:schema:<uuid>` the service generates).

::: warning
Updating a schema (`PUT /credential-schema/{id}/{ver}`) creates a new version without its `oid4vciConfig` in v2.1.0.1, so it stops being offered. Create a new schema instead.
:::

#### List OID4VCI-enabled schemas

::: code-group
```shell [cURL]
curl --location --request GET '{{schema_base}}/credential-schema/oid4vci-configs'
```
```shell [HTTPie]
http GET '{{schema_base}}/credential-schema/oid4vci-configs'
```
:::

Returns an array of PUBLISHED schemas that have `oid4vciEnabled: true`, each including `schemaId`, `formats`, and (where applicable) `mdoc.docType` / `mdoc.namespace`. Used by wallets/issuers to discover what can be offered.

***

### 2. OID4VCI: Credential Issuance Flow

The core issuance flow (pre-authorized code grant), demonstrated here for `jwt_vc_json` but identical in shape for `ldp_vc`, `vc+sd-jwt`, and `mso_mdoc`; only `format` and the request/response payload shape differ.

#### Create a credential offer

`credential_configuration_id` can be the bare schema id with `format`, as here, or the issuer metadata's key for one format (`<schemaId>_<format>`), without `format`. Both work.

::: code-group
```shell [cURL]
curl --location --request POST '{{oid4vc_base}}/oid4vc/offer' \
--header 'Authorization: Bearer {{issuer_token}}' \
--header 'Content-Type: application/json' \
--data-raw '{
  "credential_configuration_id": "{{schema_id}}",
  "format": "jwt_vc_json",
  "claims": { "name": "Postman Test Holder" }
}'
```
```shell [HTTPie]
printf '{
  "credential_configuration_id": "{{schema_id}}",
  "format": "jwt_vc_json",
  "claims": { "name": "Postman Test Holder" }
}'| http POST '{{oid4vc_base}}/oid4vc/offer' \
 Authorization:'Bearer {{issuer_token}}' \
 Content-Type:'application/json'
```
:::

**Response**: `201 Created`

```json
{
  "offer_id": "...",
  "credential_offer_uri": "http://localhost:3400/oid4vc/offer/...",
  "qr_data": "openid-credential-offer://?credential_offer_uri=http%3A%2F%2Flocalhost%3A3400%2Foid4vc%2Foffer%2F...",
  "credential_offer": {
    "credential_issuer": "http://localhost:3400",
    "credential_configuration_ids": ["{{schema_id}}_jwt_vc_json"],
    "grants": {
      "urn:ietf:params:oauth:grant-type:pre-authorized_code": {
        "pre-authorized_code": "..."
      }
    }
  }
}
```

> `credential_configuration_ids` is derived from the schema's `id`, not from the display name, since names aren't guaranteed unique. For a schema with several formats (as here) the format is appended, e.g. `<schemaId>_jwt_vc_json`; a single-format schema uses the bare `<schemaId>`.

#### Dereference an offer (wallet-side)

::: code-group
```shell [cURL]
curl --location --request GET '{{oid4vc_base}}/oid4vc/offer/{{offer_id}}'
```
```shell [HTTPie]
http GET '{{oid4vc_base}}/oid4vc/offer/{{offer_id}}'
```
:::

Returns the full `credential_offer` payload (grants, `pre-authorized_code`) for a wallet that received only the `offer_id`/ offer URI.

* `404 Not Found`: offer unknown or expired.

#### Exchange the pre-authorized code for a token

::: code-group
```shell [cURL]
curl --location --request POST '{{oid4vc_base}}/oid4vc/token' \
--data-urlencode 'grant_type=urn:ietf:params:oauth:grant-type:pre-authorized_code' \
--data-urlencode 'pre-authorized_code={{pre_auth_code}}'
```
```shell [HTTPie]
http --form POST '{{oid4vc_base}}/oid4vc/token' \
 'grant_type=urn:ietf:params:oauth:grant-type:pre-authorized_code' \
 'pre-authorized_code={{pre_auth_code}}'
```
:::

**Response**: `200 OK`

```json
{
  "access_token": "...",
  "token_type": "Bearer",
  "expires_in": 300,
  "c_nonce": "...",
  "c_nonce_expires_in": 300
}
```

* `400 Bad Request`: code already used or invalid (`"bad or used code"`).

#### Sign a proof-of-possession JWT (wallet stand-in)

::: code-group
```shell [cURL]
curl --location --request POST '{{identity_base}}/utils/sign-jwt' \
--header 'Content-Type: application/json' \
--data-raw '{
  "DID": "{{holder_did}}",
  "payload": { "aud": "{{credential_issuer}}", "nonce": "{{c_nonce}}" },
  "header": { "typ": "openid4vci-proof+jwt" }
}'
```
```shell [HTTPie]
printf '{
  "DID": "{{holder_did}}",
  "payload": { "aud": "{{credential_issuer}}", "nonce": "{{c_nonce}}" },
  "header": { "typ": "openid4vci-proof+jwt" }
}'| http POST '{{identity_base}}/utils/sign-jwt' \
 Content-Type:'application/json'
```
:::

`aud` must be the `credential_issuer` from the [issuer metadata](#_0-discovery): the service's public address, `http://localhost:3400` with the Docker Compose setup, the `publicHost` URL on Kubernetes. Any other value is rejected with `400 invalid_proof`. Each `c_nonce` works once, and a rejected proof uses it up too: take the fresh `c_nonce` from the error response (or ask for a new token) before trying again. This is a test/dev convenience: in production the wallet signs this proof itself with the holder's private key. Returns `{ "jwt": "..." }`.

#### Request the credential

::: code-group
```shell [cURL]
curl --location --request POST '{{oid4vc_base}}/oid4vc/credential' \
--header 'Authorization: Bearer {{access_token}}' \
--header 'Content-Type: application/json' \
--data-raw '{
  "proof": { "proof_type": "jwt", "jwt": "{{pop_jwt}}" }
}'
```
```shell [HTTPie]
printf '{
  "proof": { "proof_type": "jwt", "jwt": "{{pop_jwt}}" }
}'| http POST '{{oid4vc_base}}/oid4vc/credential' \
 Authorization:'Bearer {{access_token}}' \
 Content-Type:'application/json'
```
:::

**Response**: `200 OK`

```json
{
  "format": "jwt_vc_json",
  "credential": "...",
  "c_nonce": "..."
}
```

* `401 Unauthorized`: missing/invalid bearer token.

#### Verify an issued credential

::: code-group
```shell [cURL]
curl --location --request POST '{{credential_base}}/credentials/verify' \
--header 'Content-Type: application/json' \
--data-raw '{
  "verifiableCredential": "{{issued_credential}}"
}'
```
```shell [HTTPie]
printf '{
  "verifiableCredential": "{{issued_credential}}"
}'| http POST '{{credential_base}}/credentials/verify' \
 Content-Type:'application/json'
```
:::

**Response**: `201 Created`, with per-check results, e.g.:

```json
{
  "checks": [{ "proof": "OK", "expired": "OK" }]
}
```

***

### 3. OID4VCI: Negative Tests

Documents expected error responses for common failure conditions.

| Scenario                                  | Request                                                                                                                                             | Expected result              |
| ----------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------- |
| **Replay pre-auth code**                  | `POST /oid4vc/token` with an already-used `pre-authorized_code`                                                                                     | `400`: `"bad or used code"` |
| **Unknown `credential_configuration_id`** | `POST /oid4vc/offer` with a nonexistent configuration id                                                                                            | `404`: not enabled          |
| **Unsupported format**                    | `POST /oid4vc/offer` with a `format` not enabled on the schema (e.g. requesting `vc+sd-jwt` on a schema only configured for `jwt_vc_json`/`ldp_vc`) | `400`: format not supported |
| **Dereference unknown offer**             | `GET /oid4vc/offer/00000000-0000-0000-0000-000000000000`                                                                                            | `404`: not found or expired |
| **Missing Authorization header**          | `POST /oid4vc/credential` without a `Bearer` token                                                                                                  | `401`: missing bearer token |

Example with an unsupported format:

::: code-group
```shell [cURL]
curl --location --request POST '{{oid4vc_base}}/oid4vc/offer' \
--header 'Authorization: Bearer {{issuer_token}}' \
--header 'Content-Type: application/json' \
--data-raw '{ "credential_configuration_id": "{{schema_id}}", "format": "vc+sd-jwt", "claims": {} }'
```
```shell [HTTPie]
printf '{ "credential_configuration_id": "{{schema_id}}", "format": "vc+sd-jwt", "claims": {} }'| http POST '{{oid4vc_base}}/oid4vc/offer' \
 Authorization:'Bearer {{issuer_token}}' \
 Content-Type:'application/json'
```
:::

→ `400 Bad Request`

***

### 4. OID4VP: Presentation Flow

Verifier-initiated presentation flow using [DCQL](https://openid.net/specs/openid-4-verifiable-presentations-1_0.html) (Digital Credentials Query Language) and the `direct_post` response mode.

#### Verifier creates a presentation request

::: code-group
```shell [cURL]
curl --location --request POST '{{oid4vc_base}}/vp/request' \
--header 'Authorization: Bearer {{issuer_token}}' \
--header 'Content-Type: application/json' \
--data-raw '{
  "dcql_query": {
    "credentials": [
      {
        "id": "pilot_cred",
        "format": "jwt_vc_json",
        "claims": [{ "path": ["credentialSubject", "name"] }]
      }
    ]
  }
}'
```
```shell [HTTPie]
printf '{
  "dcql_query": {
    "credentials": [
      {
        "id": "pilot_cred",
        "format": "jwt_vc_json",
        "claims": [{ "path": ["credentialSubject", "name"] }]
      }
    ]
  }
}'| http POST '{{oid4vc_base}}/vp/request' \
 Authorization:'Bearer {{issuer_token}}' \
 Content-Type:'application/json'
```
:::

**Response**

```json
{
  "transaction_id": "...",
  "request_uri": "...",
  "qr_data": "openid4vp://..."
}
```

Pass `"signed": false` in the body to get an unsigned request object for this transaction.

#### Wallet fetches the request object

::: code-group
```shell [cURL]
curl --location --request GET '{{vp_request_uri}}'
```
```shell [HTTPie]
http GET '{{vp_request_uri}}'
```
:::

By default (`OID4VP_SIGN_REQUEST` unset or `true`) this returns a signed request object (JAR, `application/oauth-authz-req+jwt`) with a `did:`-prefixed `client_id`. It returns plain JSON instead when the request was created with `"signed": false`, when `OID4VP_SIGN_REQUEST=false` (the setting in the docs' Docker Compose files and Helm chart), or when `OID4VP_LEGACY_CLIENT_ID_SCHEME=true`. See [Wallet integration](/credentials/wallets/wallet-integration) for the modes. The example below is the unsigned request object. A signed one is a JWS (decode its payload to read `nonce`, `state` and `client_id`), with a `did:` `client_id`; the legacy mode uses the bare `response_uri` as `client_id`. The unsigned payload:

```json
{
  "client_id": "redirect_uri:http://localhost:3400/vp/response",
  "response_uri": "http://localhost:3400/vp/response",
  "nonce": "...",
  "state": "...",
  "dcql_query": { ... }
}
```

Keep `client_id` (as `vp_client_id`): the VP must be addressed to it.

#### Sign the VP token (wallet stand-in)

::: code-group
```shell [cURL]
curl --location --request POST '{{identity_base}}/utils/sign-jwt' \
--header 'Content-Type: application/json' \
--data-raw '{
  "DID": "{{holder_did}}",
  "payload": {
    "aud": "{{vp_client_id}}",
    "nonce": "{{vp_nonce}}",
    "vp": { "verifiableCredential": ["{{issued_credential}}"] }
  },
  "header": { "typ": "JWT" }
}'
```
```shell [HTTPie]
printf '{
  "DID": "{{holder_did}}",
  "payload": {
    "aud": "{{vp_client_id}}",
    "nonce": "{{vp_nonce}}",
    "vp": { "verifiableCredential": ["{{issued_credential}}"] }
  },
  "header": { "typ": "JWT" }
}'| http POST '{{identity_base}}/utils/sign-jwt' \
 Content-Type:'application/json'
```
:::

`aud` must be the request object's `client_id`, or the presentation fails with `audience mismatch`.

#### Submit the Verifiable Presentation (`direct_post`)

`vp_token` is a JSON object keyed by the DCQL credential query `id`, each value an array of presentations. A wallet posts it form-encoded, as a JSON string; a JSON body can send it as an object.

::: code-group
```shell [cURL]
curl --location --request POST '{{oid4vc_base}}/vp/response' \
--header 'Content-Type: application/json' \
--data-raw '{
  "state": "{{vp_state}}",
  "vp_token": { "pilot_cred": ["{{vp_jwt}}"] }
}'
```
```shell [HTTPie]
printf '{
  "state": "{{vp_state}}",
  "vp_token": { "pilot_cred": ["{{vp_jwt}}"] }
}'| http POST '{{oid4vc_base}}/vp/response' \
 Content-Type:'application/json'
```
:::

**Response**: `200 OK`, `{ "redirect_uri": null, "status": "ok" }`. If verification fails: `403`, with `{ "verified": false, "checks": {...}, "error": "..." }`.

#### Verifier polls the transaction status

::: code-group
```shell [cURL]
curl --location --request GET '{{oid4vc_base}}/vp/status/{{vp_transaction_id}}' \
--header 'Authorization: Bearer {{issuer_token}}'
```
```shell [HTTPie]
http GET '{{oid4vc_base}}/vp/status/{{vp_transaction_id}}' \
 Authorization:'Bearer {{issuer_token}}'
```
:::

**Response**: `200 OK`

```json
{
  "status": "verified",
  "verified": true,
  "checks": {
    "holderSignature": "OK",
    "nonce": "OK",
    "audience": "OK",
    "credentialSignatures": "OK",
    "holderBinding": "OK",
    "revocation": "OK",
    "dcql": "OK"
  },
  "claims": { ... },
  "holderDid": "..."
}
```

`audience` is reported for `jwt_vc_json`, `ldp_vc` and `vc+sd-jwt` presentations; `mso_mdoc` presentations report the other six checks.

***

### 5. OID4VP: Negative Tests

| Scenario                          | Request                                                                    | Expected result                                   |
| --------------------------------- | -------------------------------------------------------------------------- | ------------------------------------------------- |
| **Unknown `state`**               | `POST /vp/response` with a bogus `state`                                   | `400`: unknown or expired state                  |
| **Unknown transaction id**        | `GET /vp/status/00000000-0000-0000-0000-000000000000`                      | `404`: transaction not found                     |
| **Replay an already-verified VP** | `POST /vp/response` again with the same `state`/`vp_token`                 | `400`: transaction not pending (replay rejected) |
| **Holder-binding mismatch**       | An **impostor** DID signs someone else's credential and submits it as a VP | `403`: `"holder binding failed"`                 |

The holder-binding negative test repeats the full flow from Section 4 (fresh `/vp/request`, fetch request object) but signs the VP token with an `impostor_did` instead of `holder_did`, over the original holder's issued credential: the service must detect the DID mismatch and reject with `403`.

***

### 6. mso\_mdoc: Issuance & Verification

ISO/IEC 18013-5 mobile-document (mDL) format issuance and verification, using an EC P-256 issuer key. `mso_mdoc` is experimental: the issuer certificate is self-signed, so verifiers outside the deployment can't chain it to a trusted authority.

> mdoc **presentation** (OID4VP) requires a wallet to build a CBOR `DeviceResponse` signed with COSE, which can't be produced in a API endpoint.

#### Generate an mdoc issuer DID (EC P-256 / JsonWebKey2020)

::: code-group
```shell [cURL]
curl --location --request POST '{{identity_base}}/did/generate' \
--header 'Content-Type: application/json' \
--data-raw '{
  "content": [
    {
      "alsoKnownAs": ["postman-mdoc-issuer"],
      "services": [],
      "method": "rcw",
      "keyPairType": "JsonWebKey2020"
    }
  ]
}'
```
```shell [HTTPie]
printf '{
  "content": [
    {
      "alsoKnownAs": ["postman-mdoc-issuer"],
      "services": [],
      "method": "rcw",
      "keyPairType": "JsonWebKey2020"
    }
  ]
}'| http POST '{{identity_base}}/did/generate' \
 Content-Type:'application/json'
```
:::

Response DID's `verificationMethod[0].type` is `JsonWebKey2020` with `publicKeyJwk.crv: "P-256"`. Save its `id` as `mdoc_issuer_did`: it is the `author` of the mdoc schema below, so mdoc credentials are signed with this P-256 key.

#### Create an `mso_mdoc` schema

The same request as in Section 1, with a different `oid4vciConfig`:

::: code-group
```shell [cURL]
curl --location --request POST '{{schema_base}}/credential-schema' \
--header 'Content-Type: application/json' \
--data-raw '{
  "schema": {
    "type": "https://w3c-ccg.github.io/vc-json-schemas/",
    "version": "1.0.0",
    "name": "OID4VC Pilot Credential",
    "author": "{{mdoc_issuer_did}}",
    "authored": "2026-01-01T00:00:00.000Z",
    "schema": {
      "$id": "OID4VC-Pilot-Credential-1.0",
      "$schema": "https://json-schema.org/draft/2019-09/schema",
      "description": "Pilot credential for OID4VC Postman collection testing",
      "type": "object",
      "properties": {
        "name": {
          "type": "string"
        }
      },
      "required": [
        "name"
      ],
      "additionalProperties": true
    }
  },
  "tags": [
    "oid4vc-pilot"
  ],
  "status": "PUBLISHED",
  "oid4vciConfig": {
    "oid4vciEnabled": true,
    "oid4vciFormats": [
      "mso_mdoc"
    ],
    "display": [
      {
        "name": "Postman mDL Credential",
        "locale": "en-US"
      }
    ],
    "mdoc": {
      "docType": "org.iso.18013.5.1.mDL",
      "namespace": "org.iso.18013.5.1"
    }
  }
}'
```
```shell [HTTPie]
printf '{
  "schema": {
    "type": "https://w3c-ccg.github.io/vc-json-schemas/",
    "version": "1.0.0",
    "name": "OID4VC Pilot Credential",
    "author": "{{mdoc_issuer_did}}",
    "authored": "2026-01-01T00:00:00.000Z",
    "schema": {
      "$id": "OID4VC-Pilot-Credential-1.0",
      "$schema": "https://json-schema.org/draft/2019-09/schema",
      "description": "Pilot credential for OID4VC Postman collection testing",
      "type": "object",
      "properties": {
        "name": {
          "type": "string"
        }
      },
      "required": [
        "name"
      ],
      "additionalProperties": true
    }
  },
  "tags": [
    "oid4vc-pilot"
  ],
  "status": "PUBLISHED",
  "oid4vciConfig": {
    "oid4vciEnabled": true,
    "oid4vciFormats": [
      "mso_mdoc"
    ],
    "display": [
      {
        "name": "Postman mDL Credential",
        "locale": "en-US"
      }
    ],
    "mdoc": {
      "docType": "org.iso.18013.5.1.mDL",
      "namespace": "org.iso.18013.5.1"
    }
  }
}'| http POST '{{schema_base}}/credential-schema' \
 Content-Type:'application/json'
```
:::

::: v-pre
`GET /credential-schema/oid4vci-configs` on the Credential Schema service will list this schema with `formats: ["mso_mdoc"]` and the `mdoc.docType`/`mdoc.namespace` echoed back.
:::

#### Create an mdoc offer, exchange for token, request credential

Identical to the core issuance flow (`/oid4vc/offer` → `/oid4vc/token` → sign PoP JWT → `/oid4vc/credential`), except:

* `format` is `"mso_mdoc"`
* `credential_configuration_ids[0]` equals the schema id directly (no format suffix)
* The returned `credential` is a base64url-encoded CBOR structure: it contains **no** `.` (JWT-style) or `~` (SD-JWT-style) separators.

#### Verify an issued mdoc credential

::: code-group
```shell [cURL]
curl --location --request POST '{{credential_base}}/credentials/verify' \
--header 'Content-Type: application/json' \
--data-raw '{ "verifiableCredential": "{{mdoc_credential}}" }'
```
```shell [HTTPie]
printf '{ "verifiableCredential": "{{mdoc_credential}}" }'| http POST '{{credential_base}}/credentials/verify' \
 Content-Type:'application/json'
```
:::

**Response**

```json
{
  "checks": [{ "expired": "OK", "proof": "OK" }],
  "docType": "org.iso.18013.5.1.mDL"
}
```

#### Negative test: tampered mdoc

Submitting a corrupted credential (e.g. appending garbage bytes) to `/credentials/verify` must fail cleanly: either `checks[0].proof: "NOK"` or a populated `errors` array, never a silent pass.

***

### 7. W3C VC Render Method

Demonstrates the [W3C VC Render Method](https://www.w3.org/TR/vc-render-method/) spec: embedding a visual (SVG) rendering template in an issued credential, addressed by content digest.

#### Create a schema with an inline SVG `renderMethod`

The same request as in Section 1, with a different `oid4vciConfig`:

::: code-group
```shell [cURL]
curl --location --request POST '{{schema_base}}/credential-schema' \
--header 'Content-Type: application/json' \
--data-raw '{
  "schema": {
    "type": "https://w3c-ccg.github.io/vc-json-schemas/",
    "version": "1.0.0",
    "name": "OID4VC Pilot Credential",
    "author": "{{issuer_did}}",
    "authored": "2026-01-01T00:00:00.000Z",
    "schema": {
      "$id": "OID4VC-Pilot-Credential-1.0",
      "$schema": "https://json-schema.org/draft/2019-09/schema",
      "description": "Pilot credential for OID4VC Postman collection testing",
      "type": "object",
      "properties": {
        "name": {
          "type": "string"
        }
      },
      "required": [
        "name"
      ],
      "additionalProperties": true
    }
  },
  "tags": [
    "oid4vc-pilot"
  ],
  "status": "PUBLISHED",
  "oid4vciConfig": {
    "oid4vciEnabled": true,
    "oid4vciFormats": [
      "jwt_vc_json"
    ],
    "display": [
      {
        "name": "Postman Render Method Credential",
        "locale": "en-US"
      }
    ],
    "renderMethod": {
      "type": "SvgRenderingTemplate",
      "name": "Postman Card",
      "svg": "<svg xmlns='\''http://www.w3.org/2000/svg'\'' width='\''300'\'' height='\''150'\''><text x='\''10'\'' y='\''50'\''>{{credentialSubject.name}}</text></svg>"
    }
  }
}'
```
```shell [HTTPie]
printf '{
  "schema": {
    "type": "https://w3c-ccg.github.io/vc-json-schemas/",
    "version": "1.0.0",
    "name": "OID4VC Pilot Credential",
    "author": "{{issuer_did}}",
    "authored": "2026-01-01T00:00:00.000Z",
    "schema": {
      "$id": "OID4VC-Pilot-Credential-1.0",
      "$schema": "https://json-schema.org/draft/2019-09/schema",
      "description": "Pilot credential for OID4VC Postman collection testing",
      "type": "object",
      "properties": {
        "name": {
          "type": "string"
        }
      },
      "required": [
        "name"
      ],
      "additionalProperties": true
    }
  },
  "tags": [
    "oid4vc-pilot"
  ],
  "status": "PUBLISHED",
  "oid4vciConfig": {
    "oid4vciEnabled": true,
    "oid4vciFormats": [
      "jwt_vc_json"
    ],
    "display": [
      {
        "name": "Postman Render Method Credential",
        "locale": "en-US"
      }
    ],
    "renderMethod": {
      "type": "SvgRenderingTemplate",
      "name": "Postman Card",
      "svg": "<svg xmlns='\''http://www.w3.org/2000/svg'\'' width='\''300'\'' height='\''150'\''><text x='\''10'\'' y='\''50'\''>{{credentialSubject.name}}</text></svg>"
    }
  }
}'| http POST '{{schema_base}}/credential-schema' \
 Content-Type:'application/json'
```
:::

#### Issue the credential

Standard offer → token → PoP → `/oid4vc/credential` flow (Section 2). The decoded JWT payload's `vc.renderMethod`(or top-level `renderMethod`) contains:

```json
[
  {
    "type": "SvgRenderingTemplate",
    "id": ".../render-templates/...",
    "digestMultibase": "z..."
  }
]
```

* `id` is a URL hosting the rendered SVG template.
* `digestMultibase` is a multibase/multihash (SHA-256, base58btc) digest of the served template bytes.

#### Fetch the hosted render template & verify its digest

::: code-group
```shell [cURL]
curl --location --request GET '{{render_template_url}}'
```
```shell [HTTPie]
http GET '{{render_template_url}}'
```
:::

**Response**: `200 OK`, `Content-Type: image/svg+xml` with `Content-Disposition: attachment`, body containing `<svg`.

The consumer recomputes the multibase/multihash SHA-256 digest of the returned SVG bytes and asserts it equals the credential's `digestMultibase`. This is how a verifier confirms the rendering template hasn't been tampered with.

***

### 8. vc+sd-jwt: Issuance & Verification

IETF **SD-JWT VC** format ([draft-ietf-oauth-sd-jwt-vc](https://datatracker.ietf.org/doc/draft-ietf-oauth-sd-jwt-vc/)) with real selective disclosure.

#### Create a `vc+sd-jwt` schema

The same request as in Section 1, with a different `oid4vciConfig`:

::: code-group
```shell [cURL]
curl --location --request POST '{{schema_base}}/credential-schema' \
--header 'Content-Type: application/json' \
--data-raw '{
  "schema": {
    "type": "https://w3c-ccg.github.io/vc-json-schemas/",
    "version": "1.0.0",
    "name": "OID4VC Pilot Credential",
    "author": "{{issuer_did}}",
    "authored": "2026-01-01T00:00:00.000Z",
    "schema": {
      "$id": "OID4VC-Pilot-Credential-1.0",
      "$schema": "https://json-schema.org/draft/2019-09/schema",
      "description": "Pilot credential for OID4VC Postman collection testing",
      "type": "object",
      "properties": {
        "name": {
          "type": "string"
        }
      },
      "required": [
        "name"
      ],
      "additionalProperties": true
    }
  },
  "tags": [
    "oid4vc-pilot"
  ],
  "status": "PUBLISHED",
  "oid4vciConfig": {
    "oid4vciEnabled": true,
    "oid4vciFormats": [
      "vc+sd-jwt"
    ],
    "vct": "Postman SD-JWT Credential",
    "display": [
      {
        "name": "Postman SD-JWT Credential",
        "locale": "en-US"
      }
    ]
  }
}'
```
```shell [HTTPie]
printf '{
  "schema": {
    "type": "https://w3c-ccg.github.io/vc-json-schemas/",
    "version": "1.0.0",
    "name": "OID4VC Pilot Credential",
    "author": "{{issuer_did}}",
    "authored": "2026-01-01T00:00:00.000Z",
    "schema": {
      "$id": "OID4VC-Pilot-Credential-1.0",
      "$schema": "https://json-schema.org/draft/2019-09/schema",
      "description": "Pilot credential for OID4VC Postman collection testing",
      "type": "object",
      "properties": {
        "name": {
          "type": "string"
        }
      },
      "required": [
        "name"
      ],
      "additionalProperties": true
    }
  },
  "tags": [
    "oid4vc-pilot"
  ],
  "status": "PUBLISHED",
  "oid4vciConfig": {
    "oid4vciEnabled": true,
    "oid4vciFormats": [
      "vc+sd-jwt"
    ],
    "vct": "Postman SD-JWT Credential",
    "display": [
      {
        "name": "Postman SD-JWT Credential",
        "locale": "en-US"
      }
    ]
  }
}'| http POST '{{schema_base}}/credential-schema' \
 Content-Type:'application/json'
```
:::

Note the additional `vct` field (Verifiable Credential Type). It is optional: without it the schema name is used, and a value that isn't a URI is published as `<PUBLIC_URL>/vct/<slug>`.

#### Create offer, exchange token, request credential

Same flow as Section 2 with `format: "vc+sd-jwt"`. The offer body may include selectively-disclosable claims, e.g.:

```json
{
  "credential_configuration_id": "{{sdjwt_schema_id}}",
  "format": "vc+sd-jwt",
  "claims": { "name": "SD-JWT Holder", "age_over_18": true }
}
```

**Response** from `POST /oid4vc/credential`:

```json
{
  "format": "vc+sd-jwt",
  "credential": "<jwt>~<disclosure1>~<disclosure2>~..."
}
```

The `~`-separated suffix segments are the selective disclosures per the SD-JWT format.

#### Verify the issued SD-JWT credential

::: code-group
```shell [cURL]
curl --location --request POST '{{credential_base}}/credentials/verify' \
--header 'Content-Type: application/json' \
--data-raw '{ "verifiableCredential": "{{sdjwt_credential}}" }'
```
```shell [HTTPie]
printf '{ "verifiableCredential": "{{sdjwt_credential}}" }'| http POST '{{credential_base}}/credentials/verify' \
 Content-Type:'application/json'
```
:::

**Response**: `{ "checks": [{ "expired": "OK", "proof": "OK" }] }`.

***

### Appendix: Collection Variables

The Postman collection (`services/oid4vc-service/oid4vc-service.postman_collection.json` in `sunbird-rc-core`) uses these variables to pass state between requests (`issuer_token`, `credential_issuer` and `vp_client_id` are this page's own: the collection has no token and uses `oid4vc_base` as the proofs' audience); its presentation requests still send `vp_token` as a bare JWT addressed to the service URL, which v2.1.0.1 rejects, so follow Section 4 instead. When implementing your own client, model equivalent state:

| Variable                                                                        | Set by                                               | Used by                                                          |
| ------------------------------------------------------------------------------- | ---------------------------------------------------- | ---------------------------------------------------------------- |
| `issuer_token`                                                                  | Keycloak: the `admin-api` client's token (Registry setups) | `Authorization` on `POST /oid4vc/offer`, `POST /vp/request`, `GET /vp/status/{id}`; leave out when `ENABLE_AUTH` is off |
| `credential_issuer`                                                             | `GET /.well-known/openid-credential-issuer`          | PoP JWT `aud` |
| `issuer_did`, `holder_did`, `impostor_did`, `mdoc_issuer_did`                                    | `POST /did/generate`                                 | Schema `author`, PoP/VP JWT signing                              |
| `schema_id`, `mdoc_schema_id`, `render_schema_id`, `sdjwt_schema_id`            | `POST /credential-schema`                            | `credential_configuration_id` in `/oid4vc/offer`                 |
| `offer_id`                                                                      | `POST /oid4vc/offer`                                 | `GET /oid4vc/offer/{offer_id}`                                   |
| `pre_auth_code`                                                                 | `POST /oid4vc/offer` (via `credential_offer.grants`) | `POST /oid4vc/token`                                             |
| `access_token`, `c_nonce`                                                       | `POST /oid4vc/token`                                 | `POST /oid4vc/credential`(Authorization header, PoP JWT `nonce`) |
| `pop_jwt`                                                                       | `POST /utils/sign-jwt`                               | `POST /oid4vc/credential`(`proof.jwt`)                           |
| `issued_credential`, `mdoc_credential`, `render_credential`, `sdjwt_credential` | `POST /oid4vc/credential`                            | `POST /credentials/verify`, VP token payload                     |
| `vp_transaction_id`, `vp_request_uri`                                           | `POST /vp/request`                                   | `GET /vp/status/{id}`, wallet fetch of request object            |
| `vp_nonce`, `vp_state`, `vp_client_id`                                          | `GET {vp_request_uri}`                               | VP JWT payload (`nonce`, `aud`), `POST /vp/response`             |
| `vp_jwt`                                                                        | `POST /utils/sign-jwt`                               | `POST /vp/response` (`vp_token`)                                 |
| `render_template_url`, `render_digest`                                          | Decoded from issued render-method credential         | `GET {render_template_url}` digest check                         |

***

### Endpoint reference

Every endpoint the service serves.

<ApiOperation spec="oid4vc-api" path="/.well-known/openid-credential-issuer" method="get" />

<ApiOperation spec="oid4vc-api" path="/.well-known/openid-configuration" method="get" />

<ApiOperation spec="oid4vc-api" path="/.well-known/jwks.json" method="get" />

<ApiOperation spec="oid4vc-api" path="/oid4vc/offer" method="post" />

<ApiOperation spec="oid4vc-api" path="/oid4vc/offer/{id}" method="get" />

<ApiOperation spec="oid4vc-api" path="/oid4vc/token" method="post" />

<ApiOperation spec="oid4vc-api" path="/oid4vc/nonce" method="post" />

<ApiOperation spec="oid4vc-api" path="/oid4vc/credential" method="post" />

<ApiOperation spec="oid4vc-api" path="/oid4vc/deferred" method="post" />

<ApiOperation spec="oid4vc-api" path="/oid4vc/notification" method="post" />

<ApiOperation spec="oid4vc-api" path="/vp/request" method="post" />

<ApiOperation spec="oid4vc-api" path="/vp/request-object/{id}" method="get" />

<ApiOperation spec="oid4vc-api" path="/vp/response" method="post" />

<ApiOperation spec="oid4vc-api" path="/vp/status/{id}" method="get" />

<ApiOperation spec="oid4vc-api" path="/render-templates/{schemaId}" method="get" />

<ApiOperation spec="oid4vc-api" path="/contexts/{typeName}" method="get" />

<ApiOperation spec="oid4vc-api" path="/vct/{slug}" method="get" />

<ApiOperation spec="oid4vc-api" path="/.well-known/vct/vct/{slug}" method="get" />

<ApiOperation spec="oid4vc-api" path="/health" method="get" />
