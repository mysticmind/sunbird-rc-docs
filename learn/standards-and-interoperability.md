---
title: "Standards and interoperability"
description: "The open standards Sunbird RC implements, how far, and what it doesn't implement: credential formats, proofs, DIDs, revocation, wallet protocols and identity."
---

# Standards and interoperability

The open standards Sunbird RC implements, how far, and what it doesn't. Checked against the source of **Registry {{version:registry}}** and **Credentials {{version:credentials}}**. Status labels: [Core capabilities](/learn/core-capabilities#status-labels), which also has the full [capability matrix](/learn/core-capabilities#capability-matrix).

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
| Other | | Blockchain anchoring, DIDComm, a holder wallet (see [What you get and what you build](/learn/what-you-get-and-what-you-build)) |

## Specification compliance

Each specification, its standing, and how far Sunbird RC follows it. Where Sunbird RC uses an earlier draft, verifiers and wallets built only for the current standard won't accept that part.

| Specification | Standing | Sunbird RC |
| --- | --- | --- |
| [W3C VC Data Model v2.0](https://www.w3.org/TR/vc-data-model-2.0/) | W3C Recommendation, May 2025 | Supported: the v2 context, `validFrom` and `validUntil`, and `EnvelopedVerifiableCredential` around the JWT formats |
| [W3C VC Data Model v1.1](https://www.w3.org/TR/vc-data-model-1.1/) | W3C Recommendation, March 2022 | Supported. The Registry's sample templates use it, and `jwt_vc_json` follows its JWT encoding (a `vc` claim) |
| [W3C VC Data Integrity 1.0](https://www.w3.org/TR/vc-data-integrity/), [EdDSA Cryptosuites v1.0](https://www.w3.org/TR/vc-di-eddsa/) | W3C Recommendations, May 2025 | Not supported. `ldp_vc` proofs use Ed25519Signature2020, Ed25519Signature2018 or RsaSignature2018, earlier Credentials Community Group (CCG) suites |
| [W3C Bitstring Status List v1.0](https://www.w3.org/TR/vc-bitstring-status-list/) | W3C Recommendation, May 2025 | Not supported. The status list is RevocationList2020, the CCG draft it replaces, and doesn't work in v2.1.0.1 |
| [W3C VC JOSE COSE](https://www.w3.org/TR/vc-jose-cose/) | W3C Recommendation, October 2026 | Not supported. `jwt_vc_json` wraps the credential in a `vc` claim; this standard signs the credential itself |
| [W3C VC JSON Schema](https://www.w3.org/TR/vc-json-schema/) | W3C Candidate Recommendation Draft, February 2025 | Not this specification. Credential schemas use its earlier CCG draft (`type: https://w3c-ccg.github.io/vc-json-schemas/`), not its `JsonSchema` or `JsonSchemaCredential` |
| [W3C DID v1.0](https://www.w3.org/TR/did-core/) | W3C Recommendation, July 2022 | Supported for DID documents. `did:rcw` is not a registered method and resolves only in the deployment that made it |
| [W3C Controlled Identifiers v1.0](https://www.w3.org/TR/cid-1.0/) | W3C Recommendation, May 2025 | Not supported: no Multikey. Keys are Ed25519VerificationKey2020 and 2018, RsaVerificationKey2018 and JsonWebKey2020 |
| [OpenID4VCI 1.0](https://openid.net/specs/openid-4-verifiable-credential-issuance-1_0.html) | OpenID Final Specification | Partly: a mix of draft and 1.0 shapes (see [Issuance](#issuance-openid4vci)) |
| [OpenID4VP 1.0](https://openid.net/specs/openid-4-verifiable-presentations-1_0.html) | OpenID Final Specification | Partly: DCQL and `direct_post` (see [Presentation](#presentation-openid4vp)) |
| [IETF SD-JWT VC](https://datatracker.ietf.org/doc/draft-ietf-oauth-sd-jwt-vc/) | IETF Internet-Draft | Issued under the earlier drafts' name, `vc+sd-jwt` (see [Formats and proofs](#formats-and-proofs)) |

## Verifiable credentials

### Data model

**W3C [Verifiable Credentials](/help/terminology#verifiable-credential) Data Model**, either version, chosen by the credential's `@context`:

* **1.1**: `https://www.w3.org/2018/credentials/v1`, with `issuanceDate` and `expirationDate`
* **2.0**: `https://www.w3.org/ns/credentials/v2`, with `validFrom` and `validUntil` (from Credentials v2.1.0)

Both contexts are bundled, so signing and verifying fetch nothing external (except the RevocationList2020 context, with the status list on). See [Data model versions](/credentials/architecture/technical-specification#data-model-versions).

### Formats and proofs

Chosen per credential at issuance, on the Credential Issuance API or through OpenID4VCI.

| Format | What it is | Signature | Status |
| --- | --- | --- | --- |
| `ldp_vc` | JSON-LD credential with an embedded proof (the default) | Ed25519Signature2020, Ed25519Signature2018 or RsaSignature2018 | {{status:credentials-ldp-vc}} |
| `jwt_vc_json` | Credential as a signed JWT (VC-JWT, Data Model 1.1 style `vc` claim) | ES256 | {{status:credentials-jwt-formats}} |
| `vc+sd-jwt` | SD-JWT VC, with [selective disclosure](/help/terminology#selective-disclosure) of chosen top-level claims and holder key binding | ES256, SHA-256 disclosures | {{status:credentials-jwt-formats}} |
| `mso_mdoc` | ISO/IEC 18013-5 mobile document (MSO) | ES256, with a self-signed [issuer](/help/terminology#issuer) certificate: verifiers outside the deployment can't chain it to a trusted authority | {{status:credentials-mdoc}} |

`vc+sd-jwt` is the earlier SD-JWT VC drafts' name; current drafts call it `dc+sd-jwt`. Sunbird RC issues `vc+sd-jwt`, and its verifier accepts both.

## Identifiers and keys

| | Supported |
| --- | --- |
| **Issuer DIDs** | `did:rcw:<uuid>` (default; resolved only by the deployment that made it) and `did:web` (resolvable by anyone over HTTPS) |
| **Key types** | Ed25519VerificationKey2020, Ed25519VerificationKey2018, RsaVerificationKey2018, JsonWebKey2020 (EC P-256, for ES256) |
| **Key storage** | Private keys are generated in the Identity service and held in HashiCorp Vault; they are never returned |
| **Resolution** | The deployment's own DIDs, and `did:web` DIDs hosted elsewhere (needs `WEB_DID_BASE_URL`) |
| **Holder binding** (OpenID4VCI) | `did:web`, `did:key`, `did:jwk` or a JWK in the proof |

Only `rcw` and `web` produce working DIDs: the Identity service accepts any method name, but `method: "key"` gives `did:key:<uuid>`, not a real `did:key`. With no universal resolver, other methods' DIDs from outside the deployment don't resolve. See [DID and key generation](/credentials/architecture/technical-specification#did-and-key-generation).

## Schemas

* **Registry** schemas are JSON Schema (validated as draft-07), with Sunbird RC's `_osConfig` extensions for privacy, ownership, [attestation](/help/terminology#attestation) and more. See [Schemas](/registry/schemas/creating-your-own-schemas).
* **[Credential schemas](/help/terminology#credential-schema)** wrap a JSON Schema (2019-09) in the W3C Credentials Community Group's VC JSON Schema 2.0 envelope (an earlier draft, not the [W3C VC JSON Schema](https://www.w3.org/TR/vc-json-schema/) specification), with versions and a status (draft, published, deprecated, revoked). The status is not checked when issuing, so a draft or revoked schema can still be used. See [Credential Schema](/credentials/architecture/technical-specification#credential-schema).

## Revocation and status

| | How it works | Status |
| --- | --- | --- |
| **Database status** | Revoking marks the credential revoked. Verifying by id (`GET /credentials/{id}/verify`) reports it; verifying a presented credential doesn't. | {{status:credentials-issuance}} |
| **Status list** | With `STATUS_LIST_ENABLED=true`, each credential is meant to carry a **RevocationList2020** entry (W3C CCG draft; 100,000 entries per issuer list). **Doesn't work in v2.1.0.1:** allocating an entry fails (`base64url.encode is not a function`, in `@techsavvyash/bitstring`), so no credential gets one; `vc+sd-jwt` couldn't carry one anyway (it's built from the credential subject only). | {{status:credentials-status-list}} |

So in v2.1.0.1 only the issuing deployment can tell a credential was revoked. Even with a working list, its id is a DID, not an HTTPS URL, so outside verifiers would need the deployment's API to fetch it. See [Revocation](/credentials/architecture/technical-specification#revocation).

## Wallet protocols

Provided by the optional [OID4VC service](/help/terminology#oid4vc-service). See [Wallet integration](/credentials/wallets/wallet-integration).

### Issuance: OpenID4VCI {{status:credentials-oid4vci}}

* **Flow**: pre-authorized code only: an offer by reference (`openid-credential-offer://` link or QR code), a code exchanged for an access token, then a JWT proof of key possession (ES256) with a nonce.
* **Not supported**: authorization code flow, pushed authorization requests, transaction codes (PIN).
* **Draft level**: issuer metadata and offers use the newer shapes (`credential_configurations_supported`, a nonce endpoint), while credential requests and responses use the earlier single `proof` and `credential` rather than the `proofs` and `credentials` of OpenID4VCI 1.0. `DRAFT13_COMPAT_MODE=true` switches to draft 13 shapes for wallets that need them.
* **Deferred issuance and notifications** {{status:credentials-oid4vci-deferred}}: the endpoints exist, but credentials are always issued immediately and notifications are only logged.

### Presentation: OpenID4VP {{status:credentials-oid4vp}}

* **Query language**: DCQL. DIF Presentation Exchange (`presentation_definition`) is not supported.
* **Request**: by reference (`request_uri`), answered with `direct_post`. Signed (JAR) by default with the verifier's DID as `client_id` (`VERIFIER_DID`, or a `did:web` issuer DID; with neither, creating the request fails). The docs' setups send it unsigned (`OID4VP_SIGN_REQUEST=false`), with a `redirect_uri:` client id. A legacy `client_id_scheme` mode serves older wallets.
* **Formats verified**: `vc+sd-jwt` (with key binding), `jwt_vc_json`, `ldp_vc`, and `mso_mdoc` (not the full ISO/IEC 18013-7 profile).
* **Limits**: revocation is checked only through a status list, so in v2.1.0.1 a revoked credential passes; `ldp_vc` gets no separate holder signature check.

## Identity and access

* **OAuth 2.0 bearer tokens** (JWTs checked against the provider's JWKS) from an **OpenID Connect** provider: Keycloak by default; others through an identity provider interface (the bundled generic IAM and Auth0 providers are experimental). See [Identity providers](/registry/identity/identity-providers).
* The Credential Issuance and Claims services have no authentication of their own: keep them off the public network in production.

## QR codes and rendering

* HTML or PDF, from Handlebars templates attached to the schema.
* The QR code (MOSIP PixelPass) holds a link to the credential's verify endpoint, or the whole credential with `QR_TYPE=W3C_VC`.
* Through OpenID4VCI, a credential can carry a W3C VC Render Method (`SvgRenderingTemplate`) for wallets to display it (experimental).

## Wallets tested

Reported working in the OID4VC service's README (v2.1.0.1):

| Wallet | Issuance | Presentation |
| --- | --- | --- |
| walt.id | `jwt_vc_json`, `vc+sd-jwt` | `vc+sd-jwt` |
| Paradym | | `jwt_vc_json`, `vc+sd-jwt` |

`DRAFT13_COMPAT_MODE` targets draft-13 wallets such as MOSIP Inji, but no Inji test has been reported. Other wallets may work; test yours against the profile above.
