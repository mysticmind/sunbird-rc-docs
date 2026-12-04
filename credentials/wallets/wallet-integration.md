---
title: "Wallet integration (OpenID4VC)"
description: "How standards-based wallets receive and present Sunbird RC credentials through the OID4VC service: OpenID4VCI issuance and OpenID4VP presentation."
---

# Wallet integration (OpenID4VC) {{status:credentials-oid4vp}}

::: info
**Applies to** Sunbird RC v2.1.0 and later · **Service** `oid4vc-service` · **Protocols** [OpenID4VCI](/help/terminology#openid4vci) (pre-authorized code flow), [OpenID4VP](/help/terminology#openid4vp) ([DCQL](/help/terminology#dcql)); see [Wallet compatibility flags](/credentials/wallets/wallet-integration#wallet-compatibility-flags) for draft levels
:::

From v2.1.0, Sunbird RC speaks [wallet](/help/terminology#wallet) protocols directly: a wallet that supports the profile below (OpenID4VCI pre-authorized code flow, OpenID4VP with DCQL) can receive a credential from a Sunbird RC [issuer](/help/terminology#issuer) and present it back to a Sunbird RC [verifier](/help/terminology#verifier) without a Sunbird-specific SDK or proprietary API. The protocols are implemented at mixed draft levels and only some wallets have been tried: see [Standards and interoperability](/learn/standards-and-interoperability#wallet-protocols).

::::: steps
:::: step
### Try it

No demo issuer or verifier app ships with the release. To try both halves of the flow, follow the [OID4VC Service API](/credentials/api-reference/oid4vc-service-api) walkthrough, or import the Postman collection [`oid4vc-service.postman_collection.json`](https://github.com/Sunbird-RC/sunbird-rc-core/blob/{{version:credentials}}/services/oid4vc-service/oid4vc-service.postman_collection.json) from `sunbird-rc-core` (its presentation requests use an older `vp_token` shape; see the walkthrough).
::::

:::: step
### Issuer flow

A schema must be PUBLISHED and opt in with an `oid4vciConfig` block (`oid4vciEnabled: true`, plus `oid4vciFormats`) before it's visible to wallets. Discovery is a live lookup, so newly-opted-in schemas show up immediately: no cache to bust. Then call `POST /oid4vc/offer` and show the returned `qr_data` to the [holder](/help/terminology#holder) as a QR code.

::: warning
Updating a schema (`PUT /credential-schema/{id}/{ver}`) creates a new version without its `oid4vciConfig` in v2.1.0.1, so it stops being offered. Create a new schema with the config instead.
:::
::::

:::: step
### Verifier flow

Create a presentation request with a DCQL query (`POST /vp/request`), show the returned `qr_data` as a QR code, and the holder scans it with the same wallet and consents to disclosure. Poll `GET /vp/status/:id` for the result.

The status reports six core checks: `holderSignature`, `nonce`, `credentialSignatures`, `holderBinding`, `revocation`, `dcql` (plus `audience` for non-mdoc presentations). All passing means the presenter controls the holder key, the credential's signature is valid, it's bound to that holder, and the disclosed claims satisfy the query; see the limits below for [revocation](/help/terminology#revocation) and `ldp_vc`. Any failure shows which stage failed.

::: warning What the checks cover in v2.1.0.1
* `revocation` can only see revocations recorded in a [status list](/help/terminology#status-list), and in v2.1.0.1 no credential gets a status list entry (allocation fails even with `STATUS_LIST_ENABLED=true`; see [Revocation](/credentials/architecture/technical-specification#revocation)). So a revoked credential still passes. The check is attempted for credentials presented in a JWT VP or as an SD-JWT; for `mso_mdoc` it is reported as passed without a check.
* Credentials issued through OpenID4VCI list the service's internal address (`INTERNAL_URL`, for example `http://oid4vc-service:3400/contexts/...`) in their `@context`. A verifier outside your network can't fetch it, so `ldp_vc` credentials from this flow can't be verified elsewhere unless that address is reachable.
* An `ldp_vc` credential verifies only inside a JWT presentation (the `vp_token` entry is a JWT VP). Presented as a plain JSON-LD object, it always fails in v2.1.0.1: the service asks for the verifier's nonce in the issuer's own proof, which it never carries.
:::
::::
:::::

For setup, see the [Docker Compose setup](/credentials/install/docker-compose); for a request-by-request walkthrough, the [OID4VC Service API](/credentials/api-reference/oid4vc-service-api).

## How the OID4VC service works {{status:credentials-oid4vci}}

`oid4vc-service` is a protocol façade: it speaks OpenID4VCI (issuance, pre-authorized code flow) and OpenID4VP (presentation, DCQL queries) on the wallet-facing side, and delegates everything else internally.

```mermaid
flowchart LR
    Wallet -->|OpenID4VCI / OpenID4VP| OID4VC[oid4vc-service]
    OID4VC -->|issue / verify| Creds[credentials-service]
    OID4VC -->|oid4vci-configs| Schema[credential-schema]
    OID4VC -->|token signing, DID resolution| Identity[identity-service]
    Creds -->|signing| Identity
    Identity --> Vault[(Vault)]
```

| Service               | Endpoints used                              | Role                                                   |
| --------------------- | ------------------------------------------- | ------------------------------------------------------ |
| `credentials-service` | `/credentials/issue`, `/credentials/verify` | Builds and signs the VC, stores it; keys stay in [Vault](/help/terminology#vault) |
| `credential-schema`   | `/credential-schema/oid4vci-configs`        | Drives the published issuer metadata                   |

::: info
`oid4vc-service` itself holds no credential keys or storage; only its own short-lived session state and (optionally) its own OAuth/protocol signing key, delegated to `identity-service`.
:::

### Supported credential formats

Chosen per credential type via `oid4vciConfig.oid4vciFormats`:

| Format        | [Selective disclosure](/help/terminology#selective-disclosure) | Notes                                                    |
| ------------- | -------------------- | -------------------------------------------------------- |
| `ldp_vc`      | No                   | Linked Data Proof (Ed25519Signature2020 with the default key type; it follows the issuer DID's key) |
| `jwt_vc_json` | No                   | ES256, signed by identity-service                        |
| `vc+sd-jwt`   | Yes                  | ES256, via `_sd` digests of top-level claims              |
| `mso_mdoc`    | Per-element          | Experimental: ES256 COSE\_Sign1, ISO/IEC 18013-5, self-signed issuer certificate |

`ldp_vc` and `jwt_vc_json` credentials can also carry a W3C VC Render Method entry (inline SVG or a hosted URL) for wallet-side visual rendering; this is experimental.

### Issuance flow

::::: steps
:::: step
#### Discovery

`GET /.well-known/openid-credential-issuer`: `oid4vc-service` looks up opted-in, PUBLISHED schemas live from `credential-schema` and returns one `credential_configurations_supported` entry per schema and format. The entry ID is the bare `<schemaId>` for a single-format schema, and `<schemaId>_<format>` when the schema enables several formats.
::::

:::: step
#### Offer creation (issuer-side)

`POST /oid4vc/offer` with `{credential_configuration_id, format, claims}`, returns `{offer_id, credential_offer_uri, credential_offer, qr_data}`. Your issuer system calls it directly, not through the public gateway, which refuses it (as it does `POST /vp/request` and `GET /vp/status/:id`). With the Registry setups it needs a bearer token from the `sunbird-rc` realm (`ENABLE_AUTH=true`).
::::

:::: step
#### Wallet dereferences the offer

`GET /oid4vc/offer/:id` returns the `credential_offer`, including a `pre-authorized_code` grant.
::::

:::: step
#### Token exchange

`POST /oid4vc/token` with the single-use pre-authorized code (a replay returns `400 invalid_grant`), returns a short-lived access token plus a single-use `c_nonce`.
::::

:::: step
#### Credential issuance

The wallet presents a proof-of-possession (bound via `kid`, or an inline JWK/`did:jwk`); `oid4vc-service` verifies it, delegates to `credentials-service` (which delegates signing to `identity-service`), and returns the signed credential.
::::
:::::

### Presentation flow

::::: steps
:::: step
#### Request

Requests are signed (JAR, with a `did:` `client_id`) when `OID4VP_SIGN_REQUEST` is `true` (the service default) and there is a `VERIFIER_DID` (or, failing that, a `did:web` `ISSUER_DID`). The shipped Docker Compose files send them unsigned, with a `redirect_uri:` `client_id`. A legacy pre-draft-22 mode is also available (see [Wallet compatibility flags](#wallet-compatibility-flags)).
::::

:::: step
#### Response

The wallet posts to `/vp/response` (`direct_post`) with its `vp_token`: a JSON object keyed by the DCQL credential query id, each value an array of presentations.
::::

:::: step
#### Verification chain

`oid4vc-service` checks, in order: holder/device signature, nonce/session-transcript freshness, each embedded credential's signature and revocation status, holder binding, and finally DCQL satisfaction against the disclosed claims. Some checks are limited in v2.1.0.1: see What the checks cover under [Verifier flow](#verifier-flow).
::::

:::: step
#### Status

`GET /vp/status/:id` reports whether the presentation verified.
::::
:::::

For the configuration reference, see [Service configuration](/credentials/install/docker-compose#service-configuration). The `services/oid4vc-service/README.md` in `sunbird-rc-core` has background on the design; its setup steps differ from this site's.

### Run the service

With the [Credentials Docker Compose setup](/credentials/install/docker-compose) (or the [Registry's](/registry/install/docker-compose#wallets-openid4vci-and-openid4vp), with `--profile credentials` added):

In the Credentials setup:

```bash
docker compose --profile oid4vc up -d --wait
```

In the Registry setup, where the OID4VC service needs the Credentials services too:

```bash
docker compose --profile credentials --profile oid4vc up -d --wait
```

Then check it:

```bash
curl -fsS http://localhost:3400/health
```

For a request-by-request walkthrough, see the [OID4VC Service API](/credentials/api-reference/oid4vc-service-api); for production, see [Production](/credentials/install/docker-compose#production).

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

::: tabs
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
:::

Deep links: `openid-credential-offer://...` (offers), `openid4vp://...` (presentation requests), both delivered as `qr_data`. Holder binding accepts a `did:key`, `did:jwk` or inline JWK, or a [DID](/help/terminology#did) this deployment's Identity service resolves (its own DIDs, or `did:web`) as `kid` in the PoP JWT, so wallets that don't publish DIDs still work.

For the environment variables (TTL settings, auth, issuer DID), see [Service configuration](/credentials/install/docker-compose#service-configuration). Each credential is signed by its schema's `author` DID, falling back to `ISSUER_DID`.

::: tip
**Wallets tested so far.** The `oid4vc-service` Postman collection issues `jwt_vc_json`, `vc+sd-jwt` and `mso_mdoc` and presents `jwt_vc_json`. Its README reports these third-party wallets working: walt.id for `jwt_vc_json` and `vc+sd-jwt` issuance and `vc+sd-jwt` presentation, and Paradym for `jwt_vc_json` and `vc+sd-jwt` presentation. Other wallets may work but haven't been reported.
:::

**Next:** the [OID4VC service API](/credentials/api-reference/oid4vc-service-api). Other reading paths: [Where to start](/learn/where-to-start).
