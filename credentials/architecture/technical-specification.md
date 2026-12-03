---
title: "Technical Specification"
description: "Data models, schemas, issuance, verification, revocation, DIDs and wallet protocols for Sunbird RC credentialling."
---

# Technical Specification

Data models, schemas, issuance, verification, revocation, DIDs and wallet protocols for Sunbird RC credentialling.

Feedback on the specification is welcome in the [Sunbird RC Technical Specification Feedback](https://github.com/Sunbird-RC/community/discussions/categories/sunbird-rc-technical-specification-feedback) category of GitHub Discussions.

## Introduction

A **Verifiable Credential (VC)** is a digitally signed, tamper-evident statement issued by one party (the Issuer) about a subject, held by another (the Holder), and checked by a third (the Verifier) — without the verifier needing to call back the issuer online.

Sunbird RC's credentialing subsystem builds, signs, stores and verifies these credentials on top of registry data, and exposes standards-based protocols (OpenID4VCI and OpenID4VP) so wallets that support them can fetch and present them.

## Core principles

| Principle | What it means |
| --- | --- |
| **Portable** | Once issued, a credential is controlled by its holder and can be carried, stored and presented independently of the issuer's systems. |
| **Tamper-evident** | Every credential is cryptographically signed by the issuer. Any modification after issuance invalidates the signature. |
| **Interoperable** | Issuance and verification run over open protocols (W3C VC Data Model, OpenID4VCI, OpenID4VP), so credentials from one deployment can be verified by any conformant party — not just other Sunbird RC instances. |

## Terminology

| Term | Definition |
| --- | --- |
| **Issuer** | The entity that creates and digitally signs a credential. |
| **Holder** | The entity (usually the subject) that receives and stores a credential, typically in a wallet. |
| **Verifier** | The entity that checks a credential's or presentation's validity. |
| **Verifiable Credential (VC)** | A signed, machine-verifiable statement about a subject, per the W3C VC Data Model. |
| **Verifiable Presentation (VP)** | A holder-constructed, signed bundle of one or more credentials (or selected claims from them) shared with a verifier. |
| **DID** | Decentralized Identifier — a web-resolvable identifier used for issuers, and minted per-credential as the credential's own id. |
| **Proof** | The cryptographic signature block attached to a credential, binding it to the issuer's key. |
| **Credential Schema** | The JSON Schema defining a credential type's structure, stored and versioned in the Credential Schema service. |
| **Status List** | A bitstring-based revocation mechanism (RevocationList2020-style) — one bit per credential, one list per issuer. |
| **DCQL** | Digital Credentials Query Language — how a verifier describes which claims/credentials it needs in an OpenID4VP request. |

## Data model versions

Sunbird RC issues and verifies credentials against both the **W3C VC Data Model 1.1** and **2.0** contexts:

| Version | Validity fields |
| --- | --- |
| **1.1** | `issuanceDate` / `expirationDate` |
| **2.0** | `validFrom` / `validUntil` |

Both field sets are optional on the internal credential type, so either context validates.

::: tip
**Works offline.** The 2.0 context (`https://www.w3.org/ns/credentials/v2`) is bundled locally in both the Credential Issuance and Identity microservices, so 2.0 credentials sign and verify offline the same way 1.1 credentials already did — no network fetch of the context document at runtime.
:::

## Credential Schema

Schemas are stored as JSON documents combining metadata with an embedded JSON Schema for the credential subject. Example (`services/credential-schema/samples/proof_of_marks.json`, trimmed):

```json
{
  "@context": ["https://www.w3.org/2018/credentials/v1"],
  "type": "ProofOfMarks",
  "version": "1.0.0",
  "name": "ProofOfMarks",
  "author": "did:example:issuer",
  "authored": "2024-01-01T00:00:00Z",
  "schema": {
    "$id": "proof-of-marks.json",
    "$schema": "http://json-schema.org/draft-07/schema",
    "type": "object",
    "properties": {
      "studentName": { "type": "string" },
      "marks": { "type": "number" }
    },
    "required": ["studentName", "marks"],
    "additionalProperties": false
  }
}
```

### Wallet-interoperability config (`oid4vciConfig`)

A schema can opt into OpenID4VCI issuance by setting an `oid4vciConfig` block:

```json
{
  "oid4vciConfig": {
    "oid4vciEnabled": true,
    "oid4vciFormats": ["ldp_vc", "jwt_vc_json", "vc+sd-jwt", "mso_mdoc"],
    "display": [{ "name": "Proof of Marks", "locale": "en" }],
    "vct": "ProofOfMarks",
    "mdoc": { "docType": "org.iso.18013.5.1.mDL", "namespace": "org.iso.18013.5.1" },
    "renderMethod": { "type": "SvgRenderingTemplate", "name": "default", "svg": "..." }
  }
}
```

::: info
Only schemas with `oid4vciEnabled: true` are surfaced by the OID4VC service's credential-offer flow.
:::

## Credential Issuance API

```http
POST /credentials/issue
{
  "credential": { "...W3C credentialSubject fields..." },
  "credentialSchemaId": "proof-of-marks",
  "credentialSchemaVersion": "1.0.0",
  "tags": ["marks-2024"],
  "format": "ldp_vc"
}
```

The service:

1. Validates the subject against the schema
2. Mints the credential's id as a fresh DID (via the Identity service)
3. Optionally reserves a Status List index for future revocation
4. Signs the credential in the requested format — `ldp_vc` via jsonld-signatures Ed25519Signature2020/2018 or RsaSignature2018; `jwt_vc_json` / `vc+sd-jwt` / `mso_mdoc` via the Identity service's enveloped-proof signer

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
  "status": "...",
  "checks": [{ "active": true, "revoke": false, "expired": false, "proof": true }],
  "warnings": [],
  "errors": []
}
```

Verification checks the signature proof and, if the credential carries a status-list entry, checks the corresponding bit for revocation.

## Revocation

```http
DELETE /credentials/{id}
```

Marks the credential `REVOKED` in the database and — when `STATUS_LIST_ENABLED` is set — flips its bit in a per-issuer Status List (bitstring, 100,000 entries per list, allocated on issuance). The signed Status List credential itself can be served:

```http
GET /credentials/status-list/{id}
GET /credentials/revocation-list?issuerId={issuerId}
```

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

**Supported key types:** Ed25519VerificationKey2020/2018, RsaVerificationKey2018 and JsonWebKey2020 (EC P-256, used for `mso_mdoc`'s COSE ES256 signing).

::: tip
Keys are generated on request and held in Vault — never returned in plaintext.
:::

Resolution:

```http
GET /did/resolve/{id}
GET /{id}/did.json
```

The Identity service resolves DIDs from its own database, and `did:web` DIDs hosted elsewhere over HTTPS. Resolving another host's `did:web` only works when `WEB_DID_BASE_URL` is set. It doesn't use a universal resolver, so other DID methods from outside the deployment don't resolve.

## Wallet interoperability (OpenID4VCI / OpenID4VP)

Beyond the direct issue/verify APIs above, the OID4VC service exposes the same issuance and verification capability over open wallet protocols. This service now ships as part of the standard release build (`ghcr.io/sunbird-rc/sunbird-rc-oid4vc-service`), alongside Identity, Credential Schema and Credential Issuance.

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

This lets any OpenID4VCI/VP-compliant wallet — not just a Sunbird-built one — fetch and present credentials issued through this service.

## Use cases

* Issuing and verifying academic transcripts and marksheets
* Employment verification (offer letters, experience certificates)
* Health credentials (vaccination, licenses)
* Government-issued certificates (birth, caste, income) with attestation workflows
* Cross-registry attested credentials (e.g. an education registry attesting a claim raised against a student registry)
