---
title: "OpenID for Verifiable Credentials (OID4VCI)"
---

# OpenID for Verifiable Credentials (OID4VCI) {{status:credentials-oid4vci}}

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
| `credentials-service` | `/credentials/issue`, `/credentials/verify` | Builds and signs the VC, stores it; keys stay in Vault |
| `credential-schema`   | `/credential-schema/oid4vci-configs`        | Drives the published issuer metadata                   |

::: info
`oid4vc-service` itself holds no credential keys or storage; only its own short-lived session state and (optionally) its own OAuth/protocol signing key, delegated to `identity-service`.
:::

## Supported credential formats

Chosen per credential type via `oid4vciConfig.oid4vciFormats`:

| Format        | Selective disclosure | Notes                                                    |
| ------------- | -------------------- | -------------------------------------------------------- |
| `ldp_vc`      | No                   | Linked Data Proof (Ed25519Signature2020)                 |
| `jwt_vc_json` | No                   | ES256, signed by identity-service                        |
| `vc+sd-jwt`   | Yes                  | ES256, via `_sd` digests of top-level claims              |
| `mso_mdoc`    | Per-element          | Experimental: ES256 COSE\_Sign1, ISO/IEC 18013-5, self-signed issuer certificate |

`ldp_vc` and `jwt_vc_json` credentials can also carry a W3C VC Render Method entry (inline SVG or a hosted URL) for wallet-side visual rendering; this is experimental.

## Issuance flow

:::: steps
::: step
### Discovery

`GET /.well-known/openid-credential-issuer`: `oid4vc-service` looks up opted-in, PUBLISHED schemas live from `credential-schema` and returns one `credential_configurations_supported` entry per schema and format. The entry ID is the bare `<schemaId>` for a single-format schema, and `<schemaId>_<format>` when the schema enables several formats.
:::

::: step
### Offer creation (issuer-side)

`POST /oid4vc/offer` with `{credential_configuration_id, format, claims}`, returns `{offer_id, credential_offer_uri, credential_offer, qr_data}`.
:::

::: step
### Wallet dereferences the offer

`GET /oid4vc/offer/:id` returns the `credential_offer`, including a `pre-authorized_code` grant.
:::

::: step
### Token exchange

`POST /oid4vc/token` with the single-use pre-authorized code (a replay returns `400 invalid_grant`), returns a short-lived access token plus a single-use `c_nonce`.
:::

::: step
### Credential issuance

The wallet presents a proof-of-possession (bound via `kid`, or an inline JWK/`did:jwk`); `oid4vc-service` verifies it, delegates to `credentials-service` (which delegates signing to `identity-service`), and returns the signed credential.
:::
::::

## Presentation flow

:::: steps
::: step
### Request

Requests are signed (JAR, with a `did:` `client_id`) when `OID4VP_SIGN_REQUEST` is `true` (the service default) and `VERIFIER_DID` is a `did:web`. The shipped Docker Compose files send them unsigned, with a `redirect_uri:` `client_id`. A legacy pre-draft-22 mode is also available (see [Wallet integration](/credentials/wallets/wallet-integration), Wallet compatibility flags).
:::

::: step
### Response

The wallet posts to `/vp/response` (`direct_post`) with its `vp_token`: a JSON object keyed by the DCQL credential query id, each value an array of presentations.
:::

::: step
### Verification chain

`oid4vc-service` checks, in order: holder/device signature, nonce/session-transcript freshness, each embedded credential's signature and revocation status, holder binding, and finally DCQL satisfaction against the disclosed claims. Some checks are limited in v2.1.0.1: see What the checks cover on [Wallet integration](/credentials/wallets/wallet-integration#verifier-flow).
:::

::: step
### Status

`GET /vp/status/:id` reports whether the presentation verified.
:::
::::

For the configuration reference, see [Service configuration](/credentials/install/docker-compose#service-configuration). The `services/oid4vc-service/README.md` in `sunbird-rc-core` has background on the design; its setup steps differ from this site's.

## Getting started

With the [Credentials Docker Compose setup](/credentials/install/docker-compose) (or the [Registry's](/registry/install/docker-compose#wallets-openid4vci-and-openid4vp), with `--profile credentials` added):

```bash
docker compose --profile oid4vc up -d --wait
curl -s http://localhost:3400/health
```

For a request-by-request walkthrough, see the [OID4VC Service API](/credentials/api-reference/oid4vc-service-api); for production, see [Production](/credentials/install/docker-compose#production).
