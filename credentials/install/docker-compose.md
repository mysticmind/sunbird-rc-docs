---
title: "Credentials with Docker Compose"
description: "Run the Sunbird RC Credentials services with Docker Compose, on your machine or in production."
---

# Credentials with Docker Compose

Runs the Credentials services on their own: Postgres, Vault, Identity, Credential Schema and Credential Issuance at Credentials {{version:credentials}}, plus the optional OID4VC service for wallets. The files are in [`deploy/compose/credentials`]({{repo-tree}}/deploy/compose/credentials) in this documentation's repository, and [Issue credentials from your own system](/credentials/guides/issue-from-your-system) walks through using them. For production, add the settings in [Production](#production).

**You need** Docker with Compose v2, plus `curl` and `jq` for the commands and Python 3.9 or later for the example script, and about 2 GB of free memory. The images are built for `linux/amd64`; on Apple silicon they run under emulation, so the first start takes a few minutes.

Clone the `deploy` folder of this documentation's repository (only that folder is downloaded), go to the Credentials setup, and start it:

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/mysticmind/sunbird-rc-docs.git
cd sunbird-rc-docs && git sparse-checkout set deploy
cd deploy/compose/credentials
cp .env.example .env
docker compose up -d --wait
python3 try.py
```

`try.py` issues, verifies and revokes a credential. To update to a later release's files, run `git pull`: git ignores your `.env` and certificates in this folder.

To add the optional OID4VC service, start the stack with its Compose profile. For a real wallet, set `OID4VC_PUBLIC_URL` in `.env` to a URL the wallet can reach, including the port (for example `http://<host>:3400`). Keep the default, `http://localhost:3400`, to try the [OID4VC Service API](/credentials/api-reference/oid4vc-service-api) walkthrough (`python3 try-oid4vc.py`) from this machine: proofs must name that address.

```bash
docker compose --profile oid4vc up -d --wait
curl -fsS http://localhost:3400/health
```

In v2.2.0, wallets [can't collect credentials](/credentials/wallets/wallet-integration#known-problem) from pre-authorized offers, so `try-oid4vc.py` stops at that step.

::: warning Local use only
As downloaded, Vault runs in dev mode (in memory, so keys are lost when it stops) and the services run without authentication. For a deployment, add the settings in [Production](#production).
:::

Swagger UI: `<service-url>/api` on each service (for example `http://localhost:3332/api`).

To stop the services and keep the data:

```bash
docker compose --profile oid4vc down
```

Or to stop them and delete the data:

```bash
docker compose --profile oid4vc down -v
```

To delete the data later, run `down -v` while the stack is up: after a plain `down`, it can't find Vault's unnamed volumes, which are left behind.

On Kubernetes, use the Helm chart's Credentials-only mode: see [Kubernetes (Helm)](/use/kubernetes). To change the services themselves, see [Work with the source code](/credentials/develop/source-code).

## Production

Production runs from the same files as above, with [`docker-compose.prod.yml`]({{repo-url}}/deploy/compose/credentials/docker-compose.prod.yml) on top:

* **Private ports.** The services run without authentication (Credential Issuance has none; the setups turn it off on the others), so their ports listen only on `BIND_ADDRESS` (`127.0.0.1` by default). Set it to a private address your own system can reach, never a public one.
* **Issuer calls stay private.** nginx refuses creating offers and presentation requests, and reading their status, from outside: your systems call the OID4VC service on `BIND_ADDRESS:3400`.
* **Wallets over HTTPS.** With the `oid4vc` profile, nginx (`sunbird-rc-core`'s image) serves the OID4VC service at `PUBLIC_HOST` over HTTPS, with your certificate in `certs/` (`fullchain.pem` and `privkey.pem`). Point the host's DNS at the server and open ports 80 and 443; behind a load balancer that terminates TLS, set `PROXY_TEMPLATE=http`.
* **Status lists over HTTPS.** With `STATUS_LIST_ENABLED=true`, the same nginx publishes `/credentials/status-list/`, which verifiers fetch, so start the `oid4vc` profile for it too.
* **Vault as a server**, with its data on a volume, and **restarts** unless stopped.

The production files are already in the folder (`docker-compose.prod.yml` and `nginx/`):

```bash
mkdir -p certs
echo "COMPOSE_FILE=docker-compose.yml:docker-compose.prod.yml" >> .env
docker compose up -d vault
```

Vault starts first: the services can't start until it is unsealed.

Change `POSTGRES_PASSWORD`, set `BIND_ADDRESS` (and `PUBLIC_HOST`), then set up Vault the first time: initialise and unseal it, enable the `kv/` store, and give the Identity service a token that can only use it. The commands are the same as for the Registry, in [Start, and set up Vault the first time](/registry/install/docker-compose#start-and-set-up-vault-the-first-time). Set `VAULT_TOKEN` in `.env` to that token, then:

```bash
docker compose up -d --wait
```

Add `--profile oid4vc` for wallets.

After every restart of Vault, unseal it again. Back up Postgres and Vault, and keep Vault's unseal keys apart from them: see [Backup and restore](/registry/configure/backup-and-restore#docker-compose).

## Service configuration

Environment variables passed to each Credentials service.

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
| `SIGNING_ALGORITHM`| Default signature suite, and so key type, for new DIDs (default `Ed25519Signature2020`; `eddsa-rdfc-2022` for W3C Data Integrity) |
| `KEY_PROVIDER`     | Where signing keys are kept (default `vault-kv`): see [Key providers](#key-providers) |
| `JWKS_URI`         | JWKS URI of the OAuth2 resource server for handling Bearer tokens                 |
| `ENABLE_AUTH`      | Set `false` to turn authentication off. Unset or empty means on                   |
| `WEB_DID_BASE_URL` | Base URL to generate a web-based DID                                              |
| `PORT`             | Listen port (default `3332`)                                                      |

The Compose file also passes `VAULT_ADDR` to identity-service, which doesn't read it: it uses `VAULT_BASE_URL`.

The key type of the issuer DID decides the proof: see [DID and key generation](/credentials/architecture/technical-specification#did-and-key-generation). `mso_mdoc` (experimental) needs an issuer DID made with `keyPairType: "JsonWebKey2020"`.

== Credential Schema Service

| Env var             | Description                                                     |
| ------------------- | --------------------------------------------------------------- |
| `DATABASE_URL`      | `postgres://<username>:<password>@<db_url>:<db_port>/<db_name>` |
| `IDENTITY_BASE_URL` | Identity service URL, e.g. `http://identity:3332`               |
| `RESOLVABLE_SCHEMA_IDS` | `true` gives schema ids a DID document, as before v2.2.0 (default `false`) |
| `JWKS_URI`          | JWKS URI of the OAuth2 resource server                          |
| `ENABLE_AUTH`       | Set `false` to turn authentication off. Unset or empty means on |
| `PORT`              | Listen port (default `3333`)                                    |

== Credential Issuance Service

| Env var                       | Description                                                                                |
| ----------------------------- | ------------------------------------------------------------------------------------------ |
| `DATABASE_URL`                | `postgres://<username>:<password>@<db_url>:<db_port>/<db_name>`                            |
| `IDENTITY_BASE_URL`           | Identity service URL, e.g. `http://identity:3332`                                          |
| `SCHEMA_BASE_URL`             | Credential schema service URL, e.g. `http://credential-schema:3333`                        |
| `CREDENTIAL_SERVICE_BASE_URL` | Base URL for the credential service, used to set the verify URL in the QR code             |
| `QR_TYPE`                     | Set to `W3C_VC` to embed a compressed VC in the QR code instead of a verify-credential URL |
| `STATUS_LIST_ENABLED`         | `true` gives new credentials revocation and suspension entries in published [status lists](/credentials/architecture/technical-specification#revocation) (default off). Don't turn it off again: credentials that have entries then fail verification |
| `CREDENTIAL_SERVICE_PUBLIC_URL` | Address verifiers fetch status lists from, signed into each credential. The production files set it to `PUBLIC_HOST` |
| `STATUS_LIST_CREDENTIAL_VERSION` | With status lists on, `2.0` converts VC 1.1 JSON-LD requests to VC 2.0; empty (the service default) refuses them. The Compose files set `2.0` |
| `STATUS_LIST_TTL`             | How long, in seconds, a list may be cached (default `300`): how late a verifier may see a revocation |
| `STATUS_SUSPENSION_ENABLED`   | `false` leaves out suspension entries (default `true`) |
| `ALLOW_UNCHECKED_STATUS`      | `true` accepts credentials whose status list can't be checked (default `false`) |
| `RESOLVABLE_CREDENTIAL_IDS`   | `true` gives credential ids a DID document, as before v2.2.0 (default `false`) |
| `PORT`                        | Listen port (default `3000`)                                                               |

The Compose file also passes `JWKS_URI` and `ENABLE_AUTH` here, but credentials-service has no auth guard and does not read them.

== OID4VC Service

Optional. Defaults below are the service defaults from `services/oid4vc-service/src/config/configuration.ts`; the Compose files override some of them (noted).

| Env var                          | Default                  | Description                                                                                                       |
| -------------------------------- | ------------------------ | ----------------------------------------------------------------------------------------------------------------- |
| `PORT`                           | `3400`                   | Listen port                                                                                                       |
| `PUBLIC_URL`                     | `http://localhost:3400`  | Wallet-facing base URL, used in issuer metadata, offer URIs and the PoP `aud`. Compose: `OID4VC_PUBLIC_URL`       |
| `INTERNAL_URL`                   | `PUBLIC_URL`             | URL other containers use to reach this service. Compose sets it to `http://oid4vc-service:3400`                     |
| `CREDENTIAL_SERVICE_BASE_URL`    | `http://localhost:3000`  | credentials-service URL                                                                                           |
| `IDENTITY_BASE_URL`              | `http://localhost:3332`  | identity-service URL                                                                                              |
| `SCHEMA_BASE_URL`                | `http://localhost:3333`  | credential-schema URL                                                                                             |
| `SESSION_STORE`                  | `memory`                 | `memory` (single instance) or `redis` (several replicas). Compose sets `memory`; on Kubernetes, setting `oid4vc.redisUrl` switches to `redis` |
| `REDIS_URL`                      | `redis://localhost:6379` | Redis URL when `SESSION_STORE=redis` (Redis is not part of the Compose setup)                                      |
| `ISSUER_DID`                     | empty                    | DID that signs access tokens, and the fallback issuer for schemas without an author. Empty means a new `did:rcw` is generated at every start, so tokens don't survive a restart (dev only). Compose: `OID4VC_ISSUER_DID` |
| `VERIFIER_DID`                   | empty                    | DID used as the signed OpenID4VP `client_id`; should be a resolvable `did:web`. Compose: `OID4VC_VERIFIER_DID`    |
| `OID4VP_ENABLED`                 | `true`                   | Enables the `/vp/*` verifier endpoints                                                                            |
| `DRAFT13_COMPAT_MODE`            | `false`                  | Emit OpenID4VCI draft-13 shapes. Compose: `OID4VC_DRAFT13_COMPAT`                                                 |
| `OID4VP_SIGN_REQUEST`            | `true`                   | Sign the OpenID4VP request object (JAR). The shipped Compose files default it to `false`                          |
| `OID4VP_LEGACY_CLIENT_ID_SCHEME` | `false`                  | Pre-draft-22 unsigned request shape (forces unsigned)                                                             |
| `ENABLE_AUTH`                    | `false`                  | Bearer auth on `POST /oid4vc/offer`, `POST /vp/request` and `GET /vp/status/:id`. Unlike the other services, unset means off. This setup has no Keycloak: to turn it on, set `OID4VC_ENABLE_AUTH=true`, `OID4VC_JWKS_URI` and `OID4VC_AUTH_ISSUER` in `.env` for your own OpenID Connect provider |
| `JWKS_URI`                       | empty                    | JWKS URI used to validate Bearer tokens when `ENABLE_AUTH=true`                                                   |
| `AUTH_ISSUER`                    | empty                    | Accepted token `iss` values, comma-separated. Empty means derived from `JWKS_URI`                                 |
| `OFFER_TTL`, `NONCE_TTL`, `ACCESS_TOKEN_TTL`, `DEFERRED_TTL`, `VP_TXN_TTL` | `600`, `300`, `300`, `86400`, `300` | Lifetimes in seconds                                                  |
| `OIDC_ISSUER`                    | empty                    | Your OpenID Connect provider, for authorization code offers (from v2.2.0)                                          |
| `OIDC_AUDIENCE`                  | empty                    | `aud` its access tokens must carry; set it to `PUBLIC_URL`. Empty accepts tokens issued for any application        |
| `OFFER_REQUIRES_STAFF`           | `false`                  | Also require the issuer-staff role to create offers (from v2.2.0)                                                  |
| `REJECT_UNREQUESTED_DISCLOSURES` | `false`                  | Refuse presentations that disclose more than was asked for (from v2.2.0)                                           |
::::

### Key providers {#key-providers}

From v2.2.0, the Identity service can keep signing keys outside Vault's key-value store, so that they never leave the provider (`KEY_PROVIDER`):

| `KEY_PROVIDER` | Keys are in | Key types |
| --- | --- | --- |
| `vault-kv` (default) | Vault KV; the Identity service reads a key to sign | Ed25519, P-256, RSA |
| `vault-transit` | Vault Transit | Ed25519, P-256 |
| `azure-keyvault` | Azure Key Vault or Managed HSM | P-256 only |
| `custom` | Your own module (`KEY_PROVIDER_MODULE`) | Your choice |

Choose before you create issuer DIDs: existing DIDs can't sign after a switch, and there is no migration tool. The docs' setups use `vault-kv` and don't pass the other providers' settings; those weren't tested here. They are in [`KEY_MANAGEMENT.md`](https://github.com/Sunbird-RC/sunbird-rc-core/blob/v2.2.0/KEY_MANAGEMENT.md).
