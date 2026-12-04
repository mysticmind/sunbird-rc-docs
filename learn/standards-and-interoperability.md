---
title: "Standards and interoperability"
description: "The open standards Sunbird RC implements, how far, and what it doesn't implement: credential formats, proofs, DIDs, revocation, wallet protocols and identity."
---

# Standards and interoperability

The open standards Sunbird RC implements, how far, and what it doesn't implement. Use it to check Sunbird RC against your requirements before you build on it.

This page describes **Registry {{version:registry}}** and **Credentials {{version:credentials}}**, and was checked against their source code. Status labels are explained on [Core capabilities](/learn/core-capabilities#status-labels), which also has the full list of capabilities in its [capability matrix](/learn/core-capabilities#capability-matrix).

## At a glance

| Area | Supported | Not supported |
| --- | --- | --- |
| Credential data model | W3C VC Data Model 1.1 and 2.0 | |
| Credential formats | `ldp_vc`, `jwt_vc_json`, `vc+sd-jwt`; `mso_mdoc` (experimental) | `dc+sd-jwt` as an issued format |
| Proofs and signatures | Ed25519Signature2020, Ed25519Signature2018, RsaSignature2018 (JSON-LD); ES256 (JWT, SD-JWT, mdoc) | JsonWebSignature2020, BBS+, Data Integrity cryptosuites such as `eddsa-rdfc-2022` |
| Identifiers | `did:web`, `did:rcw` (Sunbird RC's own method); [holders](/help/terminology#holder) may use `did:key`, `did:jwk` or a plain JWK | Universal [DID](/help/terminology#did) resolution; issuing real `did:key` DIDs |
| Key storage | HashiCorp [Vault](/help/terminology#vault) | Other key managers or HSMs |
| [Revocation](/help/terminology#revocation) | Database status, seen by verifying by id; a RevocationList2020 [status list](/help/terminology#status-list) (experimental: doesn't work in v2.1.0.1) | Revocation visible to [verifiers](/help/terminology#verifier) holding only the credential, StatusList2021, W3C Bitstring Status List, suspension |
| [Wallet](/help/terminology#wallet) issuance | [OpenID4VCI](/help/terminology#openid4vci), pre-authorized code flow (opt-in) | Authorization code flow, transaction codes (PIN), working deferred issuance |
| Wallet presentation | [OpenID4VP](/help/terminology#openid4vp) with [DCQL](/help/terminology#dcql) (opt-in) | DIF Presentation Exchange |
| Schemas | JSON Schema draft-07 (Registry); W3C CCG VC JSON Schema 2.0 with JSON Schema 2019-09 (Credentials) | |
| Identity and access | OAuth 2.0 and OpenID Connect bearer tokens; [Keycloak](/help/terminology#keycloak) by default, other providers through a plug-in (experimental) | |
| Ledgers and messaging | | Blockchain anchoring, DIDComm |

## Verifiable credentials

### Data model

Credentials follow the **W3C [Verifiable Credentials](/help/terminology#verifiable-credential) Data Model**. Both versions are accepted, chosen by the `@context` of the credential you issue:

* **1.1**: `https://www.w3.org/2018/credentials/v1`, with `issuanceDate` and `expirationDate`
* **2.0**: `https://www.w3.org/ns/credentials/v2`, with `validFrom` and `validUntil` (from Credentials v2.1.0)

Both contexts are bundled with the services, so signing and verifying need no external context fetch (except the RevocationList2020 context, if the status list is turned on). See [Data model versions](/credentials/architecture/technical-specification#data-model-versions).

### Formats and proofs

The format is chosen per credential when it is issued, on the Credential Issuance API or through OpenID4VCI.

| Format | What it is | Signature | Status |
| --- | --- | --- | --- |
| `ldp_vc` | JSON-LD credential with an embedded proof (the default) | Ed25519Signature2020, Ed25519Signature2018 or RsaSignature2018 | {{status:credentials-ldp-vc}} |
| `jwt_vc_json` | Credential as a signed JWT (VC-JWT, Data Model 1.1 style `vc` claim) | ES256 | {{status:credentials-jwt-formats}} |
| `vc+sd-jwt` | SD-JWT VC, with [selective disclosure](/help/terminology#selective-disclosure) of chosen top-level claims and holder key binding | ES256, SHA-256 disclosures | {{status:credentials-jwt-formats}} |
| `mso_mdoc` | ISO/IEC 18013-5 mobile document (MSO) | ES256, with a self-signed [issuer](/help/terminology#issuer) certificate and no trust chain | {{status:credentials-mdoc}} |

`vc+sd-jwt` is the media type name from the earlier SD-JWT VC drafts; the current drafts call it `dc+sd-jwt`. Sunbird RC issues `vc+sd-jwt`, and its verifier accepts both names in presentation requests.

Because the `mso_mdoc` issuer certificate is self-signed, verifiers outside the deployment can't chain it to a trusted issuing authority. Treat `mso_mdoc` as experimental.

## Identifiers and keys

| | Supported |
| --- | --- |
| **Issuer DIDs** | `did:rcw:<uuid>` (default; resolved only by the deployment that made it) and `did:web` (resolvable by anyone over HTTPS) |
| **Key types** | Ed25519VerificationKey2020, Ed25519VerificationKey2018, RsaVerificationKey2018, JsonWebKey2020 (EC P-256, for ES256) |
| **Key storage** | Private keys are generated in the Identity service and held in HashiCorp Vault; they are never returned |
| **Resolution** | The deployment's own DIDs, and `did:web` DIDs hosted elsewhere (needs `WEB_DID_BASE_URL`) |
| **Holder binding** (OpenID4VCI) | `did:web`, `did:key`, `did:jwk` or a JWK in the proof |

The Identity service accepts any method name when it creates a DID, but only `rcw` and `web` produce DIDs that work as such: `method: "key"` gives `did:key:<uuid>`, which is not a real `did:key`. There is no universal resolver, so DIDs of other methods from outside the deployment don't resolve. See [DID and key generation](/credentials/architecture/technical-specification#did-and-key-generation).

## Schemas

* **Registry** schemas are JSON Schema (validated as draft-07), with Sunbird RC's `_osConfig` extensions for privacy, ownership, [attestation](/help/terminology#attestation) and more. See [Schemas](/registry/schemas/creating-your-own-schemas).
* **[Credential schemas](/help/terminology#credential-schema)** wrap a JSON Schema (2019-09) in the W3C Credentials Community Group [VC JSON Schema](https://www.w3.org/TR/vc-json-schema/) 2.0 envelope, with versions and a status (draft, published, deprecated, revoked). The status is not checked when issuing, so a draft or revoked schema can still be used. See [Credential Schema](/credentials/architecture/technical-specification#credential-schema).

## Revocation and status

| | How it works | Status |
| --- | --- | --- |
| **Database status** | Revoking marks the credential revoked in the Credential Issuance service. Verifying by id reports it; verifying a presented credential doesn't, so verifiers outside the deployment can't see it. | {{status:credentials-issuance}} |
| **Status list** | Designed so that, with `STATUS_LIST_ENABLED=true`, each credential carries a **RevocationList2020** entry (the W3C Credentials Community Group draft; lists of 100,000 entries per issuer) and revoking flips its bit. **In v2.1.0.1 it doesn't work:** allocating an entry fails (`base64url.encode is not a function`, from the `@techsavvyash/bitstring` library), so no credential of any format gets one, and `vc+sd-jwt` credentials couldn't carry one anyway (the SD-JWT is built from the credential subject only). | {{status:credentials-status-list}} |

So in v2.1.0.1, the only way to see that a credential was revoked is to verify it by id through the issuing deployment (`GET /credentials/{id}/verify`). Sunbird RC doesn't implement StatusList2021 or the W3C Bitstring Status List, and has no suspension. The status list credential's id is a DID rather than an HTTPS URL, so a verifier outside the deployment needs the deployment's API to fetch it. See [Revocation](/credentials/architecture/technical-specification#revocation).

## Wallet protocols

Wallet protocols are provided by the [OID4VC service](/help/terminology#oid4vc-service), which is optional and enabled separately. See [Wallet integration](/credentials/wallets/wallet-integration).

### Issuance: OpenID4VCI {{status:credentials-oid4vci}}

* **Flow**: pre-authorized code only. The issuer creates a credential offer (shared by reference, as an `openid-credential-offer://` link or QR code), the wallet exchanges the code for an access token, then proves possession of its key with a JWT proof (ES256) and a nonce.
* **Not supported**: the authorization code flow, pushed authorization requests, and transaction codes (PIN).
* **Draft level**: issuer metadata and offers use the newer shapes (`credential_configurations_supported`, a nonce endpoint), while credential requests and responses use the earlier single `proof` and `credential` rather than the `proofs` and `credentials` of OpenID4VCI 1.0. `DRAFT13_COMPAT_MODE=true` switches to draft 13 shapes for wallets that need them.
* **Deferred issuance and notifications** {{status:credentials-oid4vci-deferred}}: the endpoints exist, but credentials are always issued immediately and notifications are only logged.

### Presentation: OpenID4VP {{status:credentials-oid4vp}}

* **Query language**: DCQL. DIF Presentation Exchange (`presentation_definition`) is not supported.
* **Request**: by reference (`request_uri`), answered with `direct_post`. The request object is signed (JAR) by default, with the verifier's DID as `client_id`: `VERIFIER_DID`, or else the issuer DID if it's a `did:web` (with neither, creating the request fails). With `OID4VP_SIGN_REQUEST=false` it's sent unsigned with a `redirect_uri:` client id, as the docs' setups do. A legacy `client_id_scheme` mode serves older wallets.
* **Formats verified**: `vc+sd-jwt` (with key binding), `jwt_vc_json`, `ldp_vc`, and `mso_mdoc` (not the full ISO/IEC 18013-7 profile).
* **Limits**: revocation is checked only through a status list, so in v2.1.0.1 a revoked credential presented to a verifier passes; for `ldp_vc` there is no separate holder signature check.

## Identity and access

* APIs are protected with **OAuth 2.0 bearer tokens** (JWTs checked against the provider's JWKS), issued by an **OpenID Connect** provider. Keycloak is the default; other providers plug in through an identity provider interface (the bundled generic IAM and Auth0 providers are experimental). See [Identity providers](/registry/identity/identity-providers).
* The Registry's Docker Compose setup runs with Keycloak sign-in on. The Credential Issuance service and the Claims service have no authentication of their own: keep them off the public network in production.

## QR codes and rendering

* Credentials can be rendered as HTML or PDF from Handlebars templates attached to their schema.
* The QR code on a rendered credential is encoded with MOSIP PixelPass. It holds a link to the credential's verify endpoint, or the whole credential with `QR_TYPE=W3C_VC`.
* Through OpenID4VCI, a credential can carry a W3C VC Render Method (`SvgRenderingTemplate`) so wallets can display it; this is experimental.

## Wallets tested

The OID4VC service's README reports these third-party wallets working with Sunbird RC:

| Wallet | Issuance | Presentation |
| --- | --- | --- |
| walt.id | `jwt_vc_json`, `vc+sd-jwt` | `vc+sd-jwt` |
| Paradym | | `jwt_vc_json`, `vc+sd-jwt` |

`DRAFT13_COMPAT_MODE` is intended for wallets on OpenID4VCI draft 13, such as MOSIP Inji, but no test with Inji has been reported. Other wallets may work; test yours against the profile above.

## Not implemented

To save you looking: Sunbird RC doesn't anchor anything on a blockchain or ledger, doesn't implement DIDComm, and doesn't ship a holder wallet. See [What you get and what you build](/learn/what-you-get-and-what-you-build).
