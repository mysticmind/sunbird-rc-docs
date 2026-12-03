---
title: "Credentialling Services setup"
---

# Credentialling Services setup

Run the services from source for development, or with Docker Compose, which also covers [production](#production).

:::::: tabs
== Development

* Node.js version: `v20.11.0`
* Runs identity-service, credential-schema, and credentials-service locally, plus the optional oid4vc-service (v2.1.0+) for OpenID4VCI / OpenID4VP. Vault is required; the Docker Compose setup runs one.
* Environment variables: the [Compose file]({{repo-url}}/public/examples/credentials-standalone/docker-compose.yml) shows the values each service expects (for example `DATABASE_URL`, and the Vault settings), and [Service configuration](#service-configuration) lists them.
* Per service: `cd` into the service directory, `yarn install`, then `yarn start`. oid4vc-service uses npm instead (`npm install`, then `npm run start`).

**Dependency chain**

```mermaid
flowchart LR
    Vault --> Identity[Identity Service]
    DB[(Database)] --> Identity
    DB --> Schema[Credential Schema Service]
    Identity --> Schema
    DB --> Creds[Credentials Service]
    Identity --> Creds
    Schema --> Creds
```

== Docker Compose

The docs site serves a Compose setup for the Credentials services on their own: Postgres, Vault, `identity`, `credential-schema` and `credential` at Credentials {{version:credentials}}, plus the optional OID4VC service. [Issue Credentials from Your Own System](/credentials/guides/issue-from-your-system) walks through it.

```bash
mkdir sunbird-rc-credentials && cd sunbird-rc-credentials
for f in docker-compose.yml .env.example try.sh; do
  curl -fsSO {{repo-raw}}/public/examples/credentials-standalone/$f
done
cp .env.example .env
docker compose up -d --wait
bash try.sh                  # issues, verifies and revokes a credential
```

To add the optional OID4VC service (v2.1.0+), start the stack with its Compose profile. Set `OID4VC_PUBLIC_URL` in `.env` to a URL a wallet can reach, including the port (for example `http://<host>:3400`).

```bash
docker compose --profile oid4vc up -d --wait
curl -f http://localhost:3400/health
```

::: warning Local use only
Vault runs in dev mode (in memory, so keys are lost when it stops) and the services run without authentication. For a deployment, add the production settings described in [Production](#production).
:::

Swagger UI: `<service-url>/api` on each service (for example `http://localhost:3332/api`).

::::::

## Production

Production runs from the same files as the Docker Compose tab, with [`docker-compose.prod.yml`]({{repo-url}}/public/examples/credentials-standalone/docker-compose.prod.yml) on top:

* **Private ports.** The services have no authentication of their own, so their ports listen only on `BIND_ADDRESS` (`127.0.0.1` by default). Set it to a private address your own system can reach, never a public one.
* **Wallets over HTTPS.** With the `oid4vc` profile, Caddy serves the OID4VC service at `WALLET_HOST` over HTTPS, with certificates from Let's Encrypt (point the host's DNS at the server, and open ports 80 and 443).
* **Vault as a server**, with its data on a volume, and **restarts** unless stopped.

```bash
curl -fsS -O {{repo-raw}}/public/examples/credentials-standalone/docker-compose.prod.yml
echo "COMPOSE_FILE=docker-compose.yml:docker-compose.prod.yml" >> .env
docker compose up -d vault         # Vault first: the services can't start until it is unsealed
```

Change `POSTGRES_PASSWORD`, set `BIND_ADDRESS` (and `WALLET_HOST`), then set up Vault the first time: initialise and unseal it, enable the `kv/` store, and give the Identity service a token that can only use it. The commands are the same as for the Registry, in [Start, and set up Vault the first time](/registry/install/docker-compose#start-and-set-up-vault-the-first-time). Set `VAULT_TOKEN` in `.env` to that token, then:

```bash
docker compose up -d --wait        # add --profile oid4vc for wallets
```

After every restart of Vault, unseal it again. Back up the `db-data` and `vault-data` volumes, and keep Vault's unseal keys apart from them.

## Service configuration

Environment variables passed to each credentialling service.

:::: tabs
== Identity Service

| Env var            | Description                                                                       |
| ------------------ | --------------------------------------------------------------------------------- |
| `DATABASE_URL`     | `postgres://<username>:<password>@<db_url>:<db_port>/<db_name>`                   |
| `VAULT_BASE_URL`   | Base URL of the HashiCorp Vault API, e.g. `http://<vault_address>:8200/v1`        |
| `VAULT_TOKEN`      | Vault API token                                                                   |
| `VAULT_ROOT_PATH`  | Vault root path for the key-value store, e.g. `http://<vault_address>:8200/v1/kv` |
| `VAULT_TIMEOUT`    | API timeout for Vault in ms (e.g. `5000`)                                         |
| `VAULT_PROXY`      | `false`                                                                           |
| `SIGNING_ALGORITHM`| Default signature suite for new DIDs, e.g. `Ed25519Signature2020`                 |
| `JWKS_URI`         | JWKS URI of the OAuth2 resource server for handling Bearer tokens                 |
| `ENABLE_AUTH`      | Enable/disable authentication (e.g. `false`). If unset, auth is on                |
| `WEB_DID_BASE_URL` | Base URL to generate a web-based DID                                              |
| `PORT`             | Listen port (default `3332`)                                                      |

The Compose file also passes `VAULT_ADDR`, which the Vault container uses; identity-service itself reads `VAULT_BASE_URL`.

Supported signature suites: `Ed25519Signature2020`, `Ed25519Signature2018`, `RsaSignature2018`. From v2.1.0, `/did/generate` also accepts `keyPairType: "JsonWebKey2020"` (EC P-256), which `mso_mdoc` issuer DIDs require.

== Credential Schema Service

| Env var             | Description                                                     |
| ------------------- | --------------------------------------------------------------- |
| `DATABASE_URL`      | `postgres://<username>:<password>@<db_url>:<db_port>/<db_name>` |
| `IDENTITY_BASE_URL` | Identity service URL, e.g. `http://identity:3332`               |
| `JWKS_URI`          | JWKS URI of the OAuth2 resource server                          |
| `ENABLE_AUTH`       | Enable/disable authentication                                   |
| `PORT`              | Listen port (default `3333`)                                    |

== Credential Issuance Service

| Env var                       | Description                                                                                |
| ----------------------------- | ------------------------------------------------------------------------------------------ |
| `DATABASE_URL`                | `postgres://<username>:<password>@<db_url>:<db_port>/<db_name>`                            |
| `IDENTITY_BASE_URL`           | Identity service URL, e.g. `http://identity:3332`                                          |
| `SCHEMA_BASE_URL`             | Credential schema service URL, e.g. `http://credential-schema:3333`                        |
| `CREDENTIAL_SERVICE_BASE_URL` | Base URL for the credential service, used to set the verify URL in the QR code             |
| `QR_TYPE`                     | Set to `W3C_VC` to embed a compressed VC in the QR code instead of a verify-credential URL |
| `STATUS_LIST_ENABLED`         | Set to `true` to embed a status list entry in issued credentials and check it on verify (default off) |
| `PORT`                        | Listen port (default `3000`)                                                               |

The Compose file also passes `JWKS_URI` and `ENABLE_AUTH` here, but credentials-service has no auth guard and does not read them.

== OID4VC Service

Optional, v2.1.0 and later. Defaults below are the service defaults from `services/oid4vc-service/src/config/configuration.ts`; the Compose files override some of them (noted).

| Env var                          | Default                  | Description                                                                                                       |
| -------------------------------- | ------------------------ | ----------------------------------------------------------------------------------------------------------------- |
| `PORT`                           | `3400`                   | Listen port                                                                                                       |
| `PUBLIC_URL`                     | `http://localhost:3400`  | Wallet-facing base URL, used in issuer metadata, offer URIs and the PoP `aud`. Compose: `OID4VC_PUBLIC_URL`       |
| `INTERNAL_URL`                   | `PUBLIC_URL`             | URL other containers use to reach this service. Compose: `OID4VC_INTERNAL_URL`                                    |
| `CREDENTIAL_SERVICE_BASE_URL`    | `http://localhost:3000`  | credentials-service URL                                                                                           |
| `IDENTITY_BASE_URL`              | `http://localhost:3332`  | identity-service URL                                                                                              |
| `SCHEMA_BASE_URL`                | `http://localhost:3333`  | credential-schema URL                                                                                             |
| `SESSION_STORE`                  | `memory`                 | `memory` (single instance) or `redis` (production). Compose: `OID4VC_SESSION_STORE`                               |
| `REDIS_URL`                      | `redis://localhost:6379` | Redis URL when `SESSION_STORE=redis`. Compose: `OID4VC_REDIS_URL`                                                 |
| `ISSUER_DID`                     | empty                    | DID that signs access tokens and request objects. Empty means auto-generated on first boot (dev only)             |
| `VERIFIER_DID`                   | empty                    | DID used as the signed OpenID4VP `client_id`; should be a resolvable `did:web`. Compose: `OID4VC_VERIFIER_DID`    |
| `OID4VP_ENABLED`                 | `true`                   | Enables the `/vp/*` verifier endpoints                                                                            |
| `DRAFT13_COMPAT_MODE`            | `false`                  | Emit OpenID4VCI draft-13 shapes. Compose: `OID4VC_DRAFT13_COMPAT`                                                 |
| `OID4VP_SIGN_REQUEST`            | `true`                   | Sign the OpenID4VP request object (JAR). The shipped Compose files default it to `false`                          |
| `OID4VP_LEGACY_CLIENT_ID_SCHEME` | `false`                  | Pre-draft-22 unsigned request shape (forces unsigned)                                                             |
| `ENABLE_AUTH`                    | `false`                  | Bearer auth on `POST /oid4vc/offer`, `POST /vp/request` and `GET /vp/status/:id`. Unlike the other services, unset means off |
| `JWKS_URI`                       | empty                    | JWKS URI used to validate Bearer tokens when `ENABLE_AUTH=true`                                                   |
| `AUTH_ISSUER`                    | empty                    | Accepted token `iss` values, comma-separated. Empty means derived from `JWKS_URI`                                 |
| `OFFER_TTL`, `NONCE_TTL`, `ACCESS_TOKEN_TTL`, `DEFERRED_TTL`, `VP_TXN_TTL` | `600`, `300`, `300`, `86400`, `300` | Lifetimes in seconds                                                  |
::::
