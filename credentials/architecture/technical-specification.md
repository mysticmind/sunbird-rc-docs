---
title: "Technical specification"
description: "Data models, schemas, issuance, verification, revocation, DIDs and wallet protocols for Sunbird RC Credentials."
---

# Technical specification

Data models, schemas, issuance, verification, [revocation](/help/terminology#revocation), [DIDs](/help/terminology#did) and [wallet](/help/terminology#wallet) protocols for Sunbird RC Credentials.

Terms are in the [Glossary](/help/terminology). Feedback is welcome in the [Technical Specification Feedback](https://github.com/Sunbird-RC/community/discussions/categories/sunbird-rc-technical-specification-feedback) category of GitHub Discussions.

Sunbird RC Credentials builds, signs, stores and verifies [verifiable credentials](/help/terminology#verifiable-credential) from any trusted source (a Sunbird RC Registry or your own system), and offers them to wallets over [OpenID4VCI](/help/terminology#openid4vci) and [OpenID4VP](/help/terminology#openid4vp). Every credential is signed by its [issuer](/help/terminology#issuer), so any change breaks the signature. Who can verify one depends on the issuer's DID: anyone with `did:web`; only through your deployment with the default `did:rcw`. Revocation is seen by verifying by id through your deployment, or from published status lists when they are on (see [Revocation](#revocation)).

## Data model versions

Sunbird RC issues and verifies credentials against both the **W3C VC Data Model 1.1** and **2.0** contexts:

| Version | Validity fields |
| --- | --- |
| **1.1** | `issuanceDate` / `expirationDate` |
| **2.0** | `validFrom` / `validUntil` |

Both field sets are optional on the internal credential type, so either context validates.

Both contexts are bundled in the Credential Issuance and Identity services, so signing and verifying fetch no context document at runtime.

## Credential Schema

Schemas are stored as JSON documents combining metadata (the W3C Credentials Community Group's VC JSON Schema envelope, an earlier draft of [W3C VC JSON Schema](https://www.w3.org/TR/vc-json-schema/)) with an embedded JSON Schema (2019-09) for the credential subject. A create request (`POST /credential-schema`):

```json
{
  "schema": {
    "type": "https://w3c-ccg.github.io/vc-json-schemas/",
    "version": "1.0.0",
    "name": "Proof of Marks",
    "author": "did:rcw:<issuer-uuid>",
    "authored": "2026-01-01T00:00:00Z",
    "schema": {
      "$id": "Proof-of-Marks-1.0",
      "$schema": "https://json-schema.org/draft/2019-09/schema",
      "description": "The holder scored these marks",
      "type": "object",
      "properties": {
        "id": { "type": "string" },
        "studentName": { "type": "string" },
        "marks": { "type": "number" }
      },
      "required": ["studentName", "marks"],
      "additionalProperties": false
    }
  },
  "tags": ["marks"],
  "status": "PUBLISHED"
}
```

The inner schema needs all of `$id`, `$schema`, `description`, `type`, `properties`, `required` and `additionalProperties`. With `"additionalProperties": false`, list `id` among the properties if credentials have a subject id. The service gives the schema a `did:schema:<uuid>` id (with no DID document, unless `RESOLVABLE_SCHEMA_IDS=true`); the version defaults to `0.0.0`. A schema's status (draft, published, deprecated, revoked) is not checked when issuing directly.

### Wallet-interoperability config (`oid4vciConfig`)

A schema can opt into OpenID4VCI issuance by setting an `oid4vciConfig` block:

```json
{
  "oid4vciConfig": {
    "oid4vciEnabled": true,
    "oid4vciFormats": ["ldp_vc", "jwt_vc_json", "vc+sd-jwt", "mso_mdoc"],
    "display": [{ "name": "Proof of Marks", "locale": "en" }],
    "vct": "ProofOfMarks",
    "mdoc": { "docType": "org.example.marks.1", "namespace": "org.example.marks.1" },
    "renderMethod": { "type": "SvgRenderingTemplate", "name": "default", "svg": "..." }
  }
}
```

::: info
Only PUBLISHED schemas with `oid4vciEnabled: true` are surfaced by the [OID4VC service](/help/terminology#oid4vc-service)'s credential-offer flow. `mso_mdoc` is experimental, and `renderMethod` applies only to `ldp_vc` and `jwt_vc_json`.

Updating a schema (`PUT /credential-schema/{id}/{ver}`) creates a new version without its `oid4vciConfig` in v2.2.0, so the new version is no longer offered. Create a new schema with the config instead.
:::

## Credential Issuance API

```http
POST /credentials/issue
{
  "credential": {
    "@context": ["https://www.w3.org/2018/credentials/v1", { "@vocab": "https://example.org/terms#" }],
    "type": ["VerifiableCredential", "ProofOfMarks"],
    "issuer": "did:rcw:<issuer-uuid>",
    "issuanceDate": "2026-01-01T00:00:00Z",
    "credentialSubject": { "id": "did:example:student-1", "studentName": "Asha Rao", "marks": 87 }
  },
  "credentialSchemaId": "did:schema:<uuid>",
  "credentialSchemaVersion": "1.0.0",
  "tags": ["marks-2024"],
  "format": "ldp_vc"
}
```

The service:

1. Validates the subject against the schema
2. Gives the credential a `did:rcw:<uuid>` id. It has no DID document unless `RESOLVABLE_CREDENTIAL_IDS=true`; `method: "web"` gives a resolvable `did:web` id
3. With `STATUS_LIST_ENABLED=true`, reserves a random position in the issuer's revocation and suspension lists (see [Revocation](#revocation))
4. Has the Identity service sign the credential in the requested format: `ldp_vc` with the proof that fits the issuer's key (see [key types](#did-and-key-generation)); `jwt_vc_json`, `dc+sd-jwt` and `vc+sd-jwt` with ES256; `mso_mdoc` (experimental) with ES256 COSE

## Credential Verification API

```http
POST /credentials/verify
{
  "verifiableCredential": { "...signed VC..." },
  "options": { "challenge": "...", "domain": "..." }
}
```

```http
GET /credentials/{id}/verify
```

Response:

```json
{
  "verified": true,
  "status": "ISSUED",
  "checks": [{ "revoked": "OK", "statusPolicy": "OK", "expired": "OK", "validFrom": "OK", "proof": "OK" }],
  "statusCheck": { "result": "OK", "accepted": true, "details": [{ "purpose": "revocation", "result": "OK", "reason": "DB_STATE" }] },
  "validity": { "notBefore": "2026-01-01T00:00:00.000Z", "notAfter": null }
}
```

`verified` is the overall result: read it first. Each entry in `checks` is `OK` or `NOK`: `proof` (the signature), `expired` and `validFrom` (the dates, with 5 minutes' clock tolerance, `VERIFY_CLOCK_SKEW_SECONDS`), `revoked` and `suspended` (when known), and `statusPolicy` (whether the status is acceptable). `replay` is added when you pass `options.challenge` or `options.domain`. Failures add `errors`, with a `code` such as `SIGNATURE_INVALID` where there is one.

The two calls differ in where the status comes from:

| | Status comes from | Without status lists |
| --- | --- | --- |
| `GET /credentials/{id}/verify` | The database, and the status lists | Sees every revocation |
| `POST /credentials/verify` | The credential's own status list entries | `statusCheck.result` is `NOT_CHECKED`, with a warning, and a revoked credential still gives `verified: true` |

`POST /credentials/verify` refuses a credential whose entry it can't check, such as another deployment's list, unless `ALLOW_UNCHECKED_STATUS=true`.

## Revocation

```http
POST /credentials/{id}/revoke
{ "reasonCode": "ISSUED_IN_ERROR", "note": "Wrong grade" }
```

Marks the credential `REVOKED`, permanently, and records the reason. `GET /credentials/status-reasons` lists the reason codes, and `GET /credentials/{id}/status-history` every change to a credential. `DELETE /credentials/{id}` also revokes, without a reason.

An issuer's revoked credentials, from the database (the Registry uses it):

```http
GET /credentials/revocation-list?issuerId={issuerId}
```

### Status lists {{status:credentials-status-list}}

Off by default. With `STATUS_LIST_ENABLED=true`, new credentials carry entries that let a verifier check them without asking about a particular credential:

| Format | Entry in the credential | List |
| --- | --- | --- |
| `ldp_vc`, `jwt_vc_json` | `credentialStatus`: `BitstringStatusListEntry` for `revocation` and `suspension` | `GET /credentials/status-list/{id}` |
| `dc+sd-jwt`, `vc+sd-jwt` | The same, and `status.status_list` for revocation | The same, and `GET /credentials/status-list/{id}/token` |
| `mso_mdoc` | None | |

* **Suspension** is reversible: `POST /credentials/{id}/suspend`, then `/reinstate`. It needs an entry, so credentials issued without status lists can't be suspended (409).
* **Lists** are signed by the issuer, 131,072 entries each, at random positions, and may be cached for 5 minutes (`STATUS_LIST_TTL`).
* **JSON-LD credentials must be VC 2.0.** With `STATUS_LIST_CREDENTIAL_VERSION=2.0`, as in the docs' setups, a VC 1.1 request is converted; without it, it is refused (400).
* **Set the public address first.** `CREDENTIAL_SERVICE_PUBLIC_URL` is signed into each credential: use a lasting HTTPS address that serves `/credentials/status-list/`. The production setups publish that path and nothing else of the service.
* **Credentials issued before** you turn it on get no entry; revocation of those is still seen only by verifying by id.

## DID and key generation

```http
POST /did/generate
{
  "content": [
    { "method": "web", "keyPairType": "Ed25519VerificationKey2020" }
  ]
}
```

By default, DIDs are minted as `did:rcw:<uuid>`. Passing `method: "web"` produces `did:web:<host>:<uuid>` instead (host derived from `WEB_DID_BASE_URL`, which should be an `https://` URL).

Any other `method` value is accepted but only names the DID: `method: "key"` gives `did:key:<uuid>`, which is not a real `did:key` (whose identifier encodes the public key), and other parties can't resolve it. Use `rcw` for DIDs that only this deployment resolves, and `web` for DIDs others must resolve.

The key type decides the `ldp_vc` proof:

| `keyPairType` | `ldp_vc` proof |
| --- | --- |
| `Ed25519VerificationKey2020` (default) | Ed25519Signature2020 |
| `Multikey` (from v2.2.0) | Data Integrity, `eddsa-rdfc-2022` |
| `JsonWebKey2020` (EC P-256) | Data Integrity, `ecdsa-rdfc-2019` (from v2.2.0) |
| `Ed25519VerificationKey2018` | Ed25519Signature2018 |
| `RsaVerificationKey2018` | RsaSignature2018 |

`SIGNING_ALGORITHM` sets the default for new DIDs. Any of them signs the ES256 formats too: the Identity service adds a P-256 key (`#jwt-key-1`) to the DID the first time, unless it already has one (a `JsonWebKey2020` DID signs with `#key-0`, which isn't in the OID4VC service's key set). `"withKey": false` makes a DID that only identifies something and can't sign.

::: tip
Keys are held in [Vault](/help/terminology#vault) by default and never returned. To keep them in Vault Transit or Azure Key Vault, see [Key providers](/credentials/install/docker-compose#key-providers).
:::

Resolution:

```http
GET /did/resolve/{id}
GET /{id}/did.json
```

The Identity service resolves DIDs from its own database, and `did:web` DIDs hosted elsewhere over HTTPS. Resolving another host's `did:web` only works when `WEB_DID_BASE_URL` is set. It doesn't use a universal resolver, so other DID methods from outside the deployment don't resolve.

## Wallet interoperability (OpenID4VCI / OpenID4VP)

Beyond the direct issue/verify APIs above, the OID4VC service exposes the same issuance and verification capability over open wallet protocols. It ships with every release from v2.1.0 (`ghcr.io/sunbird-rc/sunbird-rc-oid4vc-service`), alongside Identity, Credential Schema and Credential Issuance, and is started separately (the `oid4vc` Docker Compose profile).

:::: tabs
== Issuance (OpenID4VCI)

1. `POST /oid4vc/offer`
2. `GET /oid4vc/offer/:id`
3. `POST /oid4vc/token`
4. `POST /oid4vc/nonce`
5. `POST /oid4vc/credential`

`/oid4vc/deferred` and `/oid4vc/notification` exist but are placeholders in v2.2.0: credentials are always issued immediately, and notifications are only logged.

Discovery via `/.well-known/openid-credential-issuer`.

== Verification (OpenID4VP)

1. `POST /vp/request` (DCQL or Presentation Exchange)
2. `GET /vp/request-object/:id`
3. `POST /vp/response`
4. `GET /vp/status/:id`
::::

In v2.2.0 the pre-authorized flow fails at the last step: see the [known problem](/credentials/wallets/wallet-integration#known-problem). See [Standards and interoperability](/learn/standards-and-interoperability#wallet-protocols) for the draft levels and the wallets tested.
