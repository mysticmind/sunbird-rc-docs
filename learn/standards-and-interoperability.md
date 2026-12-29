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
| Credential formats | `ldp_vc`, `jwt_vc_json`, `dc+sd-jwt` (and its earlier name, `vc+sd-jwt`); `mso_mdoc` (experimental) | |
| Proofs and signatures | Ed25519Signature2020, Ed25519Signature2018, RsaSignature2018 and Data Integrity (`eddsa-rdfc-2022`, `ecdsa-rdfc-2019`) for JSON-LD; ES256 (JWT, SD-JWT, mdoc) | JsonWebSignature2020 on issued credentials, BBS+ |
| Identifiers | `did:web`, `did:rcw` (Sunbird RC's own method); [holders](/help/terminology#holder) may use `did:key`, `did:jwk` or a plain JWK | Universal [DID](/help/terminology#did) resolution; issuing real `did:key` DIDs |
| Key storage | HashiCorp [Vault](/help/terminology#vault): KV (default) or Transit; Azure Key Vault or Managed HSM; your own provider module | |
| [Revocation](/help/terminology#revocation) | Database status, seen by verifying by id; opt-in [status lists](/help/terminology#status-list) for revocation and suspension: W3C Bitstring Status List and IETF Token Status List | Status in `mso_mdoc` credentials; fetching other deployments' lists when verifying |
| [Wallet](/help/terminology#wallet) issuance | [OpenID4VCI](/help/terminology#openid4vci) (opt-in): pre-authorized code flow with optional transaction codes ([broken in v2.2.0](/credentials/wallets/wallet-integration#known-problem)), authorization code flow with your OpenID Connect provider | Working deferred issuance, batch issuance |
| Wallet presentation | [OpenID4VP](/help/terminology#openid4vp) with [DCQL](/help/terminology#dcql) or DIF Presentation Exchange (opt-in) | |
| Schemas | JSON Schema draft-07 (Registry); W3C CCG VC JSON Schema 2.0 with JSON Schema 2019-09 (Credentials) | |
| Identity and access | OAuth 2.0 and OpenID Connect bearer tokens; [Keycloak](/help/terminology#keycloak) by default, other providers through a plug-in (experimental) | |
| Other | | Blockchain anchoring, DIDComm, a holder wallet (see [What you get and what you build](/learn/what-you-get-and-what-you-build)) |

## Specification compliance

Each specification, its standing, and how far Sunbird RC follows it. Where Sunbird RC uses an earlier draft, verifiers and wallets built only for the current standard won't accept that part.

| Specification | Standing | Sunbird RC |
| --- | --- | --- |
| [W3C VC Data Model v2.0](https://www.w3.org/TR/vc-data-model-2.0/) | W3C Recommendation, May 2025 | Supported: the v2 context, `validFrom` and `validUntil`, and `EnvelopedVerifiableCredential` around the JWT formats |
| [W3C VC Data Model v1.1](https://www.w3.org/TR/vc-data-model-1.1/) | W3C Recommendation, March 2022 | Supported. The Registry's sample templates use it, and `jwt_vc_json` follows its JWT encoding (a `vc` claim) |
| [W3C VC Data Integrity 1.0](https://www.w3.org/TR/vc-data-integrity/), [EdDSA](https://www.w3.org/TR/vc-di-eddsa/) and [ECDSA](https://www.w3.org/TR/vc-di-ecdsa/) Cryptosuites v1.0 | W3C Recommendations, May 2025 | Supported from v2.2.0, by the issuer's key type: `eddsa-rdfc-2022` with a Multikey, `ecdsa-rdfc-2019` with P-256. The default key type still gives an Ed25519Signature2020 proof, an earlier Credentials Community Group (CCG) suite |
| [W3C Bitstring Status List v1.0](https://www.w3.org/TR/vc-bitstring-status-list/) | W3C Recommendation, May 2025 | Supported from v2.2.0 (opt-in), for revocation and suspension. RevocationList2020 lists made earlier still verify |
| [IETF Token Status List](https://datatracker.ietf.org/doc/draft-ietf-oauth-status-list/) | IETF specification | Supported from v2.2.0 (opt-in), for revocation of SD-JWT credentials |
| [W3C VC JOSE COSE](https://www.w3.org/TR/vc-jose-cose/) | W3C Recommendation, October 2026 | Not supported. `jwt_vc_json` wraps the credential in a `vc` claim; this standard signs the credential itself |
| [W3C VC JSON Schema](https://www.w3.org/TR/vc-json-schema/) | W3C Candidate Recommendation Draft, February 2025 | Not this specification. Credential schemas use its earlier CCG draft (`type: https://w3c-ccg.github.io/vc-json-schemas/`), not its `JsonSchema` or `JsonSchemaCredential` |
| [W3C DID v1.0](https://www.w3.org/TR/did-core/) | W3C Recommendation, July 2022 | Supported for DID documents. `did:rcw` is not a registered method and resolves only in the deployment that made it |
| [W3C Controlled Identifiers v1.0](https://www.w3.org/TR/cid-1.0/) | W3C Recommendation, May 2025 | Partly: Multikey verification methods for Ed25519 keys (from v2.2.0). Other keys are Ed25519VerificationKey2020 and 2018, RsaVerificationKey2018 and JsonWebKey2020 |
| [OpenID4VCI 1.0](https://openid.net/specs/openid-4-verifiable-credential-issuance-1_0.html) | OpenID Final Specification | Partly: the 1.0 shapes, one credential per offer, no working deferred issuance (see [Issuance](#issuance-openid4vci)) |
| [OpenID4VP 1.0](https://openid.net/specs/openid-4-verifiable-presentations-1_0.html) | OpenID Final Specification | Partly: DCQL and `direct_post`, plus Presentation Exchange from the earlier drafts (see [Presentation](#presentation-openid4vp)) |
| [IETF SD-JWT VC](https://datatracker.ietf.org/doc/draft-ietf-oauth-sd-jwt-vc/) | IETF Internet-Draft | Issued under the current name, `dc+sd-jwt`, or the earlier `vc+sd-jwt` (see [Formats and proofs](#formats-and-proofs)) |

## Verifiable credentials

### Data model

**W3C [Verifiable Credentials](/help/terminology#verifiable-credential) Data Model**, either version, chosen by the credential's `@context`:

* **1.1**: `https://www.w3.org/2018/credentials/v1`, with `issuanceDate` and `expirationDate`
* **2.0**: `https://www.w3.org/ns/credentials/v2`, with `validFrom` and `validUntil` (from Credentials v2.1.0)

Both contexts are bundled, so signing and verifying fetch nothing external. See [Data model versions](/credentials/architecture/technical-specification#data-model-versions).

### Formats and proofs

Chosen per credential at issuance, on the Credential Issuance API or through OpenID4VCI.

| Format | What it is | Signature | Status |
| --- | --- | --- | --- |
| `ldp_vc` | JSON-LD credential with an embedded proof (the default) | By key type: Ed25519Signature2020 (default), Ed25519Signature2018, RsaSignature2018, or Data Integrity (`eddsa-rdfc-2022`, `ecdsa-rdfc-2019`) | {{status:credentials-ldp-vc}} |
| `jwt_vc_json` | Credential as a signed JWT (VC-JWT, Data Model 1.1 style `vc` claim) | ES256 | {{status:credentials-jwt-formats}} |
| `dc+sd-jwt`, `vc+sd-jwt` | SD-JWT VC, with [selective disclosure](/help/terminology#selective-disclosure) of chosen top-level claims and holder key binding | ES256, SHA-256 disclosures | {{status:credentials-jwt-formats}} |
| `mso_mdoc` | ISO/IEC 18013-5 mobile document (MSO) | ES256, with a self-signed [issuer](/help/terminology#issuer) certificate: verifiers outside the deployment can't chain it to a trusted authority | {{status:credentials-mdoc}} |

`dc+sd-jwt` is the current name and `vc+sd-jwt` the earlier drafts'; only the `typ` header differs, and the verifier accepts both. The Credential Issuance API issues whichever you ask for. The OID4VC service issues `dc+sd-jwt`, or `vc+sd-jwt` with `DRAFT13_COMPAT_MODE=true`.

## Identifiers and keys

| | Supported |
| --- | --- |
| **Issuer DIDs** | `did:rcw:<uuid>` (default; resolved only by the deployment that made it) and `did:web` (resolvable by anyone over HTTPS) |
| **Key types** | Ed25519VerificationKey2020 (default), Multikey (Ed25519), Ed25519VerificationKey2018, RsaVerificationKey2018, JsonWebKey2020 (EC P-256) |
| **Key storage** | HashiCorp Vault KV by default; or Vault Transit, Azure Key Vault or your own provider, where keys never leave the provider ([Key providers](/credentials/install/docker-compose#key-providers)). No API returns a private key |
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
| **Status lists** | With `STATUS_LIST_ENABLED=true`, each credential carries a revocation and a suspension entry, pointing at signed lists your deployment publishes: W3C Bitstring Status List, and for SD-JWT also an IETF Token Status List (revocation only). `mso_mdoc` has none. | {{status:credentials-status-list}} |

Without status lists, only the issuing deployment can tell a credential was revoked. With them, a verifier elsewhere can check, if it can fetch the list and resolve the issuer's DID (`did:web`). Sunbird RC's own verifier reads its deployment's lists only: it refuses a credential whose list it can't check, unless `ALLOW_UNCHECKED_STATUS=true`. See [Revocation](/credentials/architecture/technical-specification#revocation).

## Wallet protocols

Provided by the optional [OID4VC service](/help/terminology#oid4vc-service). See [Wallet integration](/credentials/wallets/wallet-integration).

### Issuance: OpenID4VCI {{status:credentials-oid4vci}}

* **Pre-authorized code**: an offer by reference (`openid-credential-offer://` link or QR code), a code exchanged for an access token, then a JWT proof of key possession (ES256 or EdDSA) with a nonce. From v2.2.0 an offer can also need a transaction code (`tx_code`). **Broken in v2.2.0**: see [Known problem](/credentials/wallets/wallet-integration#known-problem).
* **Authorization code** (from v2.2.0): the holder signs in at your OpenID Connect provider, with PKCE. Tested with Keycloak and a scripted sign-in, not with a phone wallet.
* **Not supported**: pushed authorization requests, more than one credential per offer.
* **Draft level**: OpenID4VCI 1.0 shapes; the credential endpoint accepts `proof` or `proofs` and returns both `credential` and `credentials`. `DRAFT13_COMPAT_MODE=true` switches to draft 13 shapes for wallets that need them.
* **Deferred issuance and notifications** {{status:credentials-oid4vci-deferred}}: the endpoints exist, but credentials are always issued immediately and notifications are only logged.

### Presentation: OpenID4VP {{status:credentials-oid4vp}}

* **Query language**: DCQL or, from v2.2.0, DIF Presentation Exchange (`presentation_definition`).
* **Request**: by reference (`request_uri`), answered with `direct_post`. Signed (JAR) by default with the verifier's DID as `client_id` (`VERIFIER_DID`, or a `did:web` issuer DID; with neither, creating the request fails). The docs' setups send it unsigned (`OID4VP_SIGN_REQUEST=false`), with a `redirect_uri:` client id. A legacy `client_id_scheme` mode serves older wallets.
* **Formats verified**: `dc+sd-jwt` and `vc+sd-jwt` (with key binding), `jwt_vc_json`, `ldp_vc`, and `mso_mdoc` (not the full ISO/IEC 18013-7 profile).
* **Limits**: revocation is checked only through status lists, so a revoked credential issued without them passes, reported as `NOT_CHECKED`.

## Identity and access

* **OAuth 2.0 bearer tokens** (JWTs checked against the provider's JWKS) from an **OpenID Connect** provider: Keycloak by default; others through an identity provider interface (the bundled generic IAM and Auth0 providers are experimental). See [Identity providers](/registry/identity/identity-providers).
* The Credential Issuance and Claims services have no authentication of their own: keep them off the public network in production.

## QR codes and rendering

* HTML or PDF, from Handlebars templates attached to the schema.
* The QR code (MOSIP PixelPass) holds a link to the credential's verify endpoint, or the whole credential with `QR_TYPE=W3C_VC`.
* Through OpenID4VCI, a credential can carry a W3C VC Render Method (`SvgRenderingTemplate`) for wallets to display it (experimental).

## Wallets tested

Reported working in the OID4VC service's README, on an earlier version than {{version:credentials}}:

| Wallet | Issuance | Presentation |
| --- | --- | --- |
| walt.id | `jwt_vc_json`, `vc+sd-jwt` | `vc+sd-jwt` |
| Paradym | | `jwt_vc_json`, `vc+sd-jwt` |

`DRAFT13_COMPAT_MODE` targets draft-13 wallets such as MOSIP Inji, but no Inji test has been reported. Other wallets may work; test yours against the profile above.
