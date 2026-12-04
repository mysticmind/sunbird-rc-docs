---
title: "Technical specification"
description: "Data models, schemas, issuance, verification, revocation, DIDs and wallet protocols for Sunbird RC Credentials."
---

# Technical specification

Data models, schemas, issuance, verification, [revocation](/help/terminology#revocation), [DIDs](/help/terminology#did) and [wallet](/help/terminology#wallet) protocols for Sunbird RC Credentials.

Feedback on the specification is welcome in the [Sunbird RC Technical Specification Feedback](https://github.com/Sunbird-RC/community/discussions/categories/sunbird-rc-technical-specification-feedback) category of GitHub Discussions.

## Introduction

A **[Verifiable Credential](/help/terminology#verifiable-credential) (VC)** is a digitally signed, tamper-evident statement issued by one party (the [Issuer](/help/terminology#issuer)) about a subject, held by another (the [Holder](/help/terminology#holder)), and checked by a third (the [Verifier](/help/terminology#verifier)), without the verifier needing to call back the issuer online.

Sunbird RC Credentials builds, signs, stores and verifies these credentials on top of registry data, and exposes standards-based protocols ([OpenID4VCI](/help/terminology#openid4vci) and [OpenID4VP](/help/terminology#openid4vp)) so wallets that support them can fetch and present them.

## Core principles

| Principle | What it means |
| --- | --- |
| **Portable** | Once issued, a credential is controlled by its holder and can be carried, stored and presented independently of the issuer's systems. |
| **Tamper-evident** | Every credential is cryptographically signed by the issuer. Any modification after issuance invalidates the signature. |
| **Interoperable** | Issuance and verification run over open protocols (W3C VC Data Model, OpenID4VCI, OpenID4VP), so credentials from one deployment can be verified by other parties that can resolve the issuer's DID (use `did:web` for that), not just other Sunbird RC instances. See [Standards and interoperability](/learn/standards-and-interoperability) for the profile supported. |

## Terminology

The terms as this specification uses them; the [Glossary](/help/terminology) covers the rest of the docs.

| Term | Definition |
| --- | --- |
| **Issuer** | The entity that creates and digitally signs a credential. |
| **Holder** | The entity (usually the subject) that receives and stores a credential, typically in a wallet. |
| **Verifier** | The entity that checks a credential's or presentation's validity. |
| **Verifiable Credential (VC)** | A signed, machine-verifiable statement about a subject, per the W3C VC Data Model. |
| **Verifiable Presentation (VP)** | A holder-constructed, signed bundle of one or more credentials (or selected claims from them) shared with a verifier. |
| **DID** | Decentralized Identifier: identifies issuers (`did:rcw`, resolved by this deployment, or `did:web`, resolvable by anyone). Credentials and schemas get DID-shaped ids that resolve only with `RESOLVABLE_CREDENTIAL_IDS` / `RESOLVABLE_SCHEMA_IDS` set to `true`. |
| **Proof** | The cryptographic signature block attached to a credential, binding it to the issuer's key. |
| **Credential Schema** | The JSON Schema defining a credential type's structure, stored and versioned in the Credential Schema service. |
| **Status List** | A bitstring-based revocation mechanism (RevocationList2020-style): one bit per credential, one list per issuer. |
| **DCQL** | Digital Credentials Query Language: how a verifier describes which claims/credentials it needs in an OpenID4VP request. |

## Data model versions

Sunbird RC issues and verifies credentials against both the **W3C VC Data Model 1.1** and **2.0** contexts:

| Version | Validity fields |
| --- | --- |
| **1.1** | `issuanceDate` / `expirationDate` |
| **2.0** | `validFrom` / `validUntil` |

Both field sets are optional on the internal credential type, so either context validates.

::: tip
**Works offline.** The 2.0 context (`https://www.w3.org/ns/credentials/v2`) is bundled locally in both the Credential Issuance and Identity microservices, so 2.0 credentials sign and verify offline the same way 1.1 credentials already did, with no network fetch of the context document at runtime.
:::

## Credential Schema

Schemas are stored as JSON documents combining metadata (the [VC JSON Schema](https://www.w3.org/TR/vc-json-schema/) envelope) with an embedded JSON Schema (2019-09) for the credential subject. A create request (`POST /credential-schema`):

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

The inner schema needs all of `$id`, `$schema`, `description`, `type`, `properties`, `required` and `additionalProperties`. With `"additionalProperties": false`, list `id` among the properties if credentials have a subject id. The service gives the schema a `did:schema:<uuid>` id (with no DID document unless `RESOLVABLE_SCHEMA_IDS=true`); the version defaults to `0.0.0`. A schema's status (draft, published, deprecated, revoked) is not checked when issuing directly.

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

Updating a schema (`PUT /credential-schema/{id}/{ver}`) creates a new version without its `oid4vciConfig` in v2.1.0.1, so the new version is no longer offered. Create a new schema with the config instead.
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
2. Gives the credential a `did:rcw:<uuid>` id. It has a (keyless) DID document in the Identity service only with `RESOLVABLE_CREDENTIAL_IDS=true`, or always with `method: "web"`
3. With `STATUS_LIST_ENABLED=true`, reserves a Status List index for future revocation (this fails in v2.1.0.1; see [Revocation](#revocation))
4. Has the Identity service sign the credential in the requested format: `ldp_vc` with Ed25519Signature2020/2018 or RsaSignature2018; `jwt_vc_json` and `vc+sd-jwt` with ES256; `mso_mdoc` (experimental) with ES256 COSE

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
  "status": "ISSUED",
  "checks": [{ "revoked": "OK", "expired": "OK", "proof": "OK" }]
}
```

Each check is `OK` or `NOK`; a bad signature is `proof: NOK`. `replay` is added for `ldp_vc` when `options.challenge` or `options.domain` is passed. Errors that stop verification (an issuer DID that can't be resolved, an unsupported proof type) come back as `{"errors": [...]}`.

Verifying by id (`GET /credentials/{id}/verify`) reports the database revocation status. Verifying a credential in the body (`POST /credentials/verify`) doesn't, so `revoked` appears there only when `STATUS_LIST_ENABLED=true` and the credential carries a status list entry, which v2.1.0.1 doesn't add (see [Revocation](#revocation)).

## Revocation

```http
DELETE /credentials/{id}
```

Marks the credential `REVOKED` in the database. With `STATUS_LIST_ENABLED=true`, it is also meant to flip the credential's bit in a per-issuer RevocationList2020 status list (bitstring, 100,000 entries per list, allocated on issuance). The signed Status List credential is served at:

```http
GET /credentials/status-list/{id}
```

A separate endpoint lists an issuer's revoked credentials from the database (the Registry uses it):

```http
GET /credentials/revocation-list?issuerId={issuerId}
```

::: warning Status lists don't work in v2.1.0.1
Tested with the v2.1.0.1 images: with `STATUS_LIST_ENABLED=true`, allocating a status list index fails (the Credential Issuance service logs `Error allocating status list index` and `TypeError: base64url.encode is not a function`), and the credential is issued without a `credentialStatus` entry, in every format. Revocation is then visible only by verifying by id. Separately, `vc+sd-jwt` credentials are built from the credential subject alone, so they would not carry a status entry even if allocation worked.
:::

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

**Supported key types:** Ed25519VerificationKey2020/2018, RsaVerificationKey2018 and JsonWebKey2020 (EC P-256). A JsonWebKey2020 DID signs the ES256 formats only, not `ldp_vc`. For `jwt_vc_json` and `vc+sd-jwt`, the Identity service adds a P-256 key (`#jwt-key-1`) to the issuer DID the first time it signs. A DID that already has a P-256 key (a JsonWebKey2020 DID) signs with that key, `#key-0`, instead, and it isn't listed in the OID4VC service's key set. Pass `"withKey": false` to create a DID with no keys (from v2.1.0.1).

::: tip
Keys are generated on request and held in [Vault](/help/terminology#vault), never returned in plaintext.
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

`/oid4vc/deferred` and `/oid4vc/notification` exist but are placeholders in v2.1.0.1: credentials are always issued immediately, and notifications are only logged.

Discovery via `/.well-known/openid-credential-issuer`.

== Verification (OpenID4VP)

1. `POST /vp/request` (DCQL)
2. `GET /vp/request-object/:id`
3. `POST /vp/response`
4. `GET /vp/status/:id`
::::

Wallets that support this profile (OpenID4VCI pre-authorized code flow, OpenID4VP with DCQL) can fetch and present credentials issued through this service, without a Sunbird-specific SDK. See [Standards and interoperability](/learn/standards-and-interoperability#wallet-protocols) for the draft levels and the wallets tested.

## Use cases

* Issuing and verifying academic transcripts and marksheets
* Employment verification (offer letters, experience certificates)
* Health credentials (vaccination, licenses)
* Government-issued certificates (birth, caste, income) with [attestation](/help/terminology#attestation) workflows
* Cross-registry attested credentials (e.g. an education registry attesting a claim raised against a student registry)
