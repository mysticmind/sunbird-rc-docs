---
title: "Wallet integration (OpenID4VC)"
---

# Wallet integration (OpenID4VC) {{status:credentials-oid4vp}}

::: info
**Applies to** Sunbird RC v2.1.0 and later · **Service** `oid4vc-service` · **Protocols** OpenID4VCI (pre-authorized code flow), OpenID4VP (DCQL); see [Wallet compatibility flags](/credentials/wallets/wallet-integration#wallet-compatibility-flags) for draft levels
:::

From v2.1.0, Sunbird RC speaks wallet protocols directly: a wallet that supports the profile below (OpenID4VCI pre-authorized code flow, OpenID4VP with DCQL) can receive a credential from a Sunbird RC issuer and present it back to a Sunbird RC verifier without a Sunbird-specific SDK or proprietary API. The protocols are implemented at mixed draft levels and only some wallets have been tried: see [Standards and interoperability](/learn/standards-and-interoperability#wallet-protocols).

:::: steps
::: step
### Try it

No demo issuer or verifier app ships with the release. To try both halves of the flow, follow the [OID4VC Service API](/credentials/api-reference/oid4vc-service-api) walkthrough, or import the Postman collection [`oid4vc-service.postman_collection.json`](https://github.com/Sunbird-RC/sunbird-rc-core/blob/{{version:credentials}}/services/oid4vc-service/oid4vc-service.postman_collection.json) from `sunbird-rc-core` (its presentation requests use an older `vp_token` shape; see the walkthrough).
:::

::: step
### Issuer flow

A schema must be PUBLISHED and opt in with an `oid4vciConfig` block (`oid4vciEnabled: true`, plus `oid4vciFormats`) before it's visible to wallets. Discovery is a live lookup, so newly-opted-in schemas show up immediately: no cache to bust. Then call `POST /oid4vc/offer` and show the returned `qr_data` to the holder as a QR code.

::: warning
Updating a schema (`PUT /credential-schema/{id}/{ver}`) creates a new version without its `oid4vciConfig` in v2.1.0.1, so it stops being offered. Create a new schema with the config instead.
:::
:::

::: step
### Verifier flow

Create a presentation request with a DCQL query (`POST /vp/request`), show the returned `qr_data` as a QR code, and the holder scans it with the same wallet and consents to disclosure. Poll `GET /vp/status/:id` for the result.

The status reports six core checks: `holderSignature`, `nonce`, `credentialSignatures`, `holderBinding`, `revocation`, `dcql` (plus `audience` for non-mdoc presentations). All passing means the presenter controls the holder key, the credential's signature is valid, it's bound to that holder, and the disclosed claims satisfy the query; see the limits below for revocation and `ldp_vc`. Any failure shows which stage failed.

::: warning What the checks cover in v2.1.0.1
* `revocation` can only see revocations recorded in a status list, and in v2.1.0.1 no credential gets a status list entry (allocation fails even with `STATUS_LIST_ENABLED=true`; see [Revocation](/credentials/architecture/technical-specification#revocation)). So a revoked credential still passes. The check is attempted only for `jwt_vc_json` and `vc+sd-jwt` presentations (and `vc+sd-jwt` credentials can't carry a status entry); for `ldp_vc` and `mso_mdoc` it is reported as passed without a check.
* For `ldp_vc`, there is no separate holder signature: `holderSignature` reflects the credential's own proof, and holder binding only requires the credential subject to have an id.
:::
:::
::::

For setup, see the [Docker Compose setup](/credentials/install/docker-compose); for a request-by-request walkthrough, the [OID4VC Service API](/credentials/api-reference/oid4vc-service-api).

## Wallet compatibility flags

Three flags exist purely to accommodate wallets at different points on the OpenID4VC standards timeline. None affect the credential itself, only the protocol envelope.

| Flag                             | Default | Effect                                                                                                                                                                                                                                            |
| -------------------------------- | ------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `DRAFT13_COMPAT_MODE`            | `false` | Emit OpenID4VCI draft-13 shapes instead of the newer ones (`credentials_supported` in metadata, `credentials` in the offer object, `user_pin_required` in the grant). Intended for draft-13 wallets such as MOSIP Inji; no test with Inji has been reported. |
| `OID4VP_SIGN_REQUEST`            | `true`  | Sign the OpenID4VP request object as a JAR with a `did:`-prefixed `client_id`. Set `false` for unsigned plain JSON; overridable per-request via `{"signed": false}`. The shipped Docker Compose files set it to `false` unless you override it, since signing needs a resolvable `did:web` in `VERIFIER_DID`. |
| `OID4VP_LEGACY_CLIENT_ID_SCHEME` | `false` | Emit the pre-draft-22 shape: `client_id` is the bare `response_uri`, with `client_id_scheme: "redirect_uri"` as a separate field, unsigned. Needed by walt.id.                                                                                   |

**OpenID4VP request modes**

| Mode               | `client_id`                                    | Signing                                | Selected by                           |
| ------------------ | ---------------------------------------------- | -------------------------------------- | ------------------------------------- |
| signed *(service default)* | `VERIFIER_DID` (a `did:web`), or `ISSUER_DID` if that is a `did:web` | JWS, `application/oauth-authz-req+jwt` | `OID4VP_SIGN_REQUEST` unset or `true` |
| unsigned *(Compose default)* | `redirect_uri:<response_uri>`        | none, plain JSON                       | `OID4VP_SIGN_REQUEST=false`, or `{"signed": false}` per request |
| legacy             | `<response_uri>` + separate `client_id_scheme` | none, plain JSON                       | `OID4VP_LEGACY_CLIENT_ID_SCHEME=true` |

::: info
Per spec, the `redirect_uri` client-id scheme must never be signed, which is why choosing signed mode forces the `did:` prefix.
:::

## What the wallet actually talks to

Issuer/verifier-side calls like `POST /oid4vc/offer` and `POST /vp/request` are never wallet-facing.

:::: tabs
== Issuance (OpenID4VCI)

| Endpoint                                    | Purpose                                                     |
| ------------------------------------------- | ----------------------------------------------------------- |
| `GET /.well-known/openid-credential-issuer` | Discovery, live from `credential-schema`'s opted-in schemas |
| `GET /oid4vc/offer/:id`                     | Dereference the offer deep link                             |
| `POST /oid4vc/token`                        | `pre-authorized_code` grant → access token + `c_nonce`      |
| `POST /oid4vc/credential`                   | Proof-of-possession JWT → signed credential                 |

== Presentation (OpenID4VP)

| Endpoint                            | Purpose                                      |
| ----------------------------------- | -------------------------------------------- |
| `GET /vp/request-object/:id`        | Fetch the request object (JWS or plain JSON) |
| `POST /vp/response` (`direct_post`) | Submit the `vp_token`                        |
::::

Deep links: `openid-credential-offer://...` (offers), `openid4vp://...` (presentation requests), both delivered as `qr_data`. Holder binding accepts a `did:key`, `did:jwk` or inline JWK, or a DID this deployment's Identity service resolves (its own DIDs, or `did:web`) as `kid` in the PoP JWT, so wallets that don't publish DIDs still work. `oid4vc-service` itself holds no credential keys or storage; only short-lived session state and its own protocol signing key (which lives in Vault via `identity-service`).

For the environment variables (TTL settings, auth, issuer DID), see [Service configuration](/credentials/install/docker-compose#service-configuration). Each credential is signed by its schema's `author` DID, falling back to `ISSUER_DID`.

::: tip
**Wallets tested so far.** The `oid4vc-service` Postman collection issues `jwt_vc_json`, `vc+sd-jwt` and `mso_mdoc` and presents `jwt_vc_json`. Its README reports these third-party wallets working: walt.id for `jwt_vc_json` and `vc+sd-jwt` issuance and `vc+sd-jwt` presentation, and Paradym for `jwt_vc_json` and `vc+sd-jwt` presentation. Other wallets may work but haven't been reported.
:::

**Next:** [OpenID for Verifiable Credentials](/credentials/wallets/openid4vci) and the [OID4VC service API](/credentials/api-reference/oid4vc-service-api). Other reading paths: [Where to start](/learn/where-to-start).
