---
title: "OID4VC service API"
---

# OID4VC service API

<ApiVersion spec="oid4vc-api" />

The **oid4vc-service** implements OpenID for Verifiable Credential Issuance (**OID4VCI**) and OpenID for Verifiable Presentations (**OID4VP**) for the Sunbird RC stack. It issues and verifies credentials in multiple formats (`jwt_vc_json`, `ldp_vc`, `vc+sd-jwt`, and `mso_mdoc`, which is experimental) and supports the [W3C VC Render Method](https://www.w3.org/TR/vc-render-method/) for rendering credentials visually.

> **Prerequisite:** the Credentials services running: Postgres, Vault, Identity, Credential Schema, Credential Issuance and the OID4VC service (`identity`, `credential-schema`, `credential` and `oid4vc-service` in the Docker Compose and Helm setups), plus Redis when `SESSION_STORE=redis`.

> **Authentication:** with `ENABLE_AUTH=true`, the issuer and verifier calls (`POST /oid4vc/offer`, `POST /vp/request` and `GET /vp/status/:id`) need an `Authorization: Bearer <token>` header, checked against the realm in `JWKS_URI` (any valid token from that realm; there is no role check). The wallet-facing calls stay open. With the Registry (Docker Compose or Helm), authentication is on, using the setup's Keycloak; with Credentials only, it's off unless you point it at your own provider. In production, the gateway refuses those three calls from outside: make them to the service directly.

## Run the walkthrough

The walkthrough below plays both sides, with curl standing in for the wallet. Every step is in [`try-oid4vc.sh`]({{repo-url}}/deploy/compose/credentials/try-oid4vc.sh), in the [Credentials setup](/credentials/install/docker-compose)'s folder, which runs them all and checks each response:

```bash
docker compose --profile oid4vc up -d --wait
bash try-oid4vc.sh
```

Or paste the steps below one after another, in one shell (bash, or zsh). With the Registry's setup, where creating offers needs a token, run it from the Credentials folder of the same clone with the `admin-api` token, which you get as [Try it](/registry/install/docker-compose#try-it) does:

```bash
ISSUER_TOKEN=$(curl -s --resolve keycloak:8080:127.0.0.1 http://keycloak:8080/auth/realms/sunbird-rc/protocol/openid-connect/token \
  -d grant_type=client_credentials -d client_id=admin-api -d client_secret="$KEYCLOAK_SECRET" | jq -r .access_token)
```

First, the services' addresses and a few helpers: `as_issuer` adds the token to the issuer and verifier calls, `status_of` prints a response's status code, and `check` compares it with the expected one:

<<< @/deploy/compose/credentials/try-oid4vc.sh#setup{bash}

On Kubernetes, set `OID4VC`, `IDENTITY`, `SCHEMA` and `CREDENTIAL` to the port-forwarded addresses (see [Kubernetes (Helm)](/use/kubernetes#try-it)).

## 0. Discovery

A wallet starts from the issuer's metadata. `credential_issuer` is the service's public address (`OID4VC_PUBLIC_URL`): proofs must be addressed to it.

<<< @/deploy/compose/credentials/try-oid4vc.sh#discovery{bash}

## 1. Issuer, holder and an OID4VCI-enabled schema

DIDs for the issuer and for the holder (in a real flow, the wallet holds the holder's key):

<<< @/deploy/compose/credentials/try-oid4vc.sh#did{bash}

Pass `"keyPairType": "JsonWebKey2020"` for an EC P-256 key, which `mso_mdoc` issuers need (see [Other formats](#_6-other-formats)).

A schema is offered to wallets once it's `PUBLISHED` and opted in with an `oid4vciConfig` block. Its `author` is the DID that signs its credentials:

<<< @/deploy/compose/credentials/try-oid4vc.sh#schema{bash}

The issuer metadata then lists one configuration per format, `<schemaId>_<format>`.

| `oid4vciConfig` field | What it is |
| --- | --- |
| `oid4vciEnabled` | Must be `true`, and the schema PUBLISHED, for wallets to be offered it |
| `oid4vciFormats` | One or more of `jwt_vc_json`, `ldp_vc`, `vc+sd-jwt`, `mso_mdoc` (experimental). Defaults to `ldp_vc` |
| `display` | Display metadata shown in the issuer metadata and wallets |
| `vct` | (SD-JWT only) the credential type. Defaults to the schema name; a value that isn't a URI is published as `<PUBLIC_URL>/vct/<slug>` |
| `mdoc` | (mso_mdoc only) `{ docType, namespace, elementMapping? }` per ISO/IEC 18013-5 |
| `renderMethod` | (optional, experimental) a W3C VC Render Method template for `ldp_vc` and `jwt_vc_json` credentials: `{ type, name, url }` or `{ type, name, svg }` |

::: warning
Updating a schema (`PUT /credential-schema/{id}/{ver}`) creates a new version without its `oid4vciConfig` in v2.1.0.1, so it stops being offered. Create a new schema instead.
:::

## 2. Issue a credential to the wallet

The issuer creates an offer for the holder's data. `qr_data` is what a wallet scans; it carries the offer's address, and the wallet fetches the offer from it:

<<< @/deploy/compose/credentials/try-oid4vc.sh#offer{bash}

`credential_configuration_id` can be the schema id with a `format`, as here, or a configuration from the metadata (`<schemaId>_<format>`) on its own.

The wallet exchanges the offer's pre-authorized code for an access token and a `c_nonce` (each code works once):

<<< @/deploy/compose/credentials/try-oid4vc.sh#token{bash}

It proves it holds the holder's key, signing the `c_nonce` for the issuer's address. Here the Identity service signs for it, as the holder's DID is there:

<<< @/deploy/compose/credentials/try-oid4vc.sh#proof{bash}

Each `c_nonce` works once, and a rejected proof uses it up too: take the fresh `c_nonce` from the error response before trying again.

With the access token and the proof, it gets the credential, which anyone can then verify with the Credential Issuance service:

<<< @/deploy/compose/credentials/try-oid4vc.sh#credential{bash}

The credential is a JWT here (`jwt_vc_json`), signed by the schema's `author`. Verifying it gives `[{"expired":"OK","proof":"OK"}]`.

## 3. Issuance failures

Each of these prints `ok:` with its status code: a code used twice (400), an unknown schema (404), a format the schema doesn't offer (400), an unknown offer (404), and asking for a credential without an access token (401):

<<< @/deploy/compose/credentials/try-oid4vc.sh#issue-failures{bash}

## 4. Present it to a verifier

The verifier asks for credentials with a [DCQL](https://openid.net/specs/openid-4-verifiable-presentations-1_0.html) query, here for any `jwt_vc_json` credential with a `name`. The wallet fetches the request object from `request_uri`:

<<< @/deploy/compose/credentials/try-oid4vc.sh#vp-request{bash}

The docs' setups return the request object unsigned, with a `redirect_uri:` `client_id` (`OID4VP_SIGN_REQUEST=false`). By default the service signs it (a JWT with a `did:` `client_id`), using `VERIFIER_DID` or else a `did:web` issuer DID; decode its payload to read `nonce`, `state` and `client_id`. On Kubernetes, the request URI carries the public address, so the step reaches it through `OID4VC` instead.

The holder signs a presentation of the credential for the verifier (`aud` is the request's `client_id`, with its `nonce`), and posts it with the request's `state`. `vp_token` is keyed by the DCQL query's `id`. The verifier then reads the result:

<<< @/deploy/compose/credentials/try-oid4vc.sh#vp-response{bash}

The response is `{"redirect_uri":null,"status":"ok"}`, and the status is `verified`, with seven checks: `holderSignature`, `nonce`, `audience`, `credentialSignatures`, `holderBinding`, `revocation` and `dcql`. See [what they cover](/credentials/wallets/wallet-integration) and their limits in v2.1.0.1 (revocation is checked only through a status list, which doesn't work in this release).

## 5. Presentation failures

The same presentation again (400, the transaction isn't pending), an unknown `state` (400), an unknown transaction (404), and an impostor presenting someone else's credential (403, `holder binding failed`):

<<< @/deploy/compose/credentials/try-oid4vc.sh#vp-failures{bash}

## 6. Other formats

The issuance steps of section 2, as one function, so each format below is one line:

<<< @/deploy/compose/credentials/try-oid4vc.sh#issue-function{bash}

**`vc+sd-jwt`**, with selective disclosure: the credential is the signed JWT followed by one `~`-separated disclosure per claim, so a holder can reveal only some of them. The same schema offers it:

<<< @/deploy/compose/credentials/try-oid4vc.sh#sd-jwt{bash}

**`mso_mdoc`** (experimental), the ISO/IEC 18013-5 mobile document: its issuer needs an EC P-256 DID (`JsonWebKey2020`), and its schema an `mdoc` block. The credential is base64url-encoded CBOR. Verifying it returns its `docType`, and a tampered copy fails (`proof: NOK`, or an error). Presenting an mdoc needs a wallet that builds a COSE-signed `DeviceResponse`, so it isn't shown here.

<<< @/deploy/compose/credentials/try-oid4vc.sh#mdoc{bash}

**A rendered credential** ([W3C VC Render Method](https://www.w3.org/TR/vc-render-method/), experimental): the schema's `renderMethod` holds an SVG template, and the credential links to it by URL with a `digestMultibase` (a SHA-256 multihash of the template), so a verifier can fetch it and confirm it wasn't changed. The service serves it as `image/svg+xml`:

<<< @/deploy/compose/credentials/try-oid4vc.sh#render{bash}

***

## Endpoint reference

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
