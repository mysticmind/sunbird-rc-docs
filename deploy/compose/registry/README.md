# Sunbird RC Registry

A local stack of the Sunbird RC Registry with Postgres, Keycloak and the Claims service, authentication on, plus two
optional profiles: `credentials` (Vault and the Credentials services, for signed credentials from records) and
`oid4vc` (OpenID4VCI and OpenID4VP for wallets). `try.py` runs a first flow against it.

The docs page that explains it is [Registry with Docker Compose](../../../registry/install/docker-compose.md); it shows
the requests straight from `try.py`. With the `oid4vc` profile, creating wallet offers and presentation requests needs
a token from the setup's Keycloak (see the page's "Wallets" section).

## Production

`docker-compose.prod.yml` (with `COMPOSE_FILE=docker-compose.yml:docker-compose.prod.yml` in `.env`) adds nginx with
HTTPS (`nginx/`, your certificate in `certs/`), Vault as a server that you initialise and unseal, the Credentials and
OID4VC services on a private address only (`BIND_ADDRESS`), and restart policies. nginx refuses the OID4VC
issuer-side calls (creating offers and presentation requests, and reading their status) from outside, and serves the
wallet-facing paths and the documents credentials link to. `docker-compose.ca.yml` adds a certificate authority the
Registry must trust (`certs/ca.pem`), for a certificate that isn't from a public one. See "Production" on the docs page.

## Run it

Needs Docker with Compose, `curl` and `jq`, and Python 3.9 or later for `try.py`.

```bash
cp .env.example .env
docker compose up -d --wait
python3 try.py
```

Signed credentials: set `DID_ENABLED=true` and `SIGNATURE_ENABLED=true` in `.env`, then

```bash
docker compose --profile credentials up -d --wait
python3 try.py
```

With signing on, `try.py` also creates a record, fetches its signed credential, verifies it, revokes it and verifies again.

Add `--profile oid4vc` for wallets. To stop, keeping the data:

```bash
docker compose --profile credentials --profile oid4vc down
```

Or to stop and delete the data, while the stack is up (after a plain `down`, Vault's unnamed volumes are left behind):

```bash
docker compose --profile credentials --profile oid4vc down -v
```

## Files

| File | What it is |
| --- | --- |
| `docker-compose.yml` | The services. Every Sunbird RC image is written with its version (nothing to pin) |
| `docker-compose.prod.yml` | Production on one machine, on top of `docker-compose.yml` |
| `docker-compose.ca.yml` | Production with a certificate from your own certificate authority (`certs/ca.pem`) |
| `nginx/` | The gateway's routes (`routes.conf`) and its HTTPS and plain-HTTP server templates, for production |
| `.env.example` | Passwords, secrets and switches, including the production ones (`PUBLIC_HOST`, `BIND_ADDRESS`) |
| `realm-export.json` | The `sunbird-rc` Keycloak realm from `sunbird-rc-core` (`imports/realm-export.json` at the Registry release) |
| `schemas/Learner.json` | A sample schema, with ownership, private fields and a credential template |
| `try.py` | Admin token, invite, owner sign-in, read, search; with signing on, a signed credential, verified, revoked and verified again |

## How it differs from sunbird-rc-core's docker-compose.yml

Written to be portable to `sunbird-rc-core`. Compared with its root `docker-compose.yml` at `v2.2.0`:

* **Image versions written in full**, from the releases: no `RELEASE_VERSION`, no pin file. Upstream uses
  `RELEASE_VERSION` for images that have no `v2.2.0` tag (notification, ID generation, encryption), `:latest` for
  Keycloak, and no tag for eight others.
* **`platform: linux/amd64`** on the Sunbird RC images, which are published for amd64 only; without it, Docker on
  Apple silicon fails to pull some of them ("no matching manifest for linux/arm64").
* **`keycloak-init`** sets the `admin-api` client secret from `.env` with `kcadm.sh`. The exported realm can't carry
  the secret, so upstream asks you to regenerate it in the Keycloak console and copy it.
* **Keycloak's healthcheck** asks for the realm on the container's own address: this Keycloak doesn't listen on
  `localhost` inside its container.
* **Authentication and claims on**; upstream's defaults turn both off.
* **`elastic_search_password` and `sunbird_sso_publickey`** are set (empty): the registry doesn't start without them,
  even with native search.
* **Optional services as profiles**: `credentials` and `oid4vc`. Upstream starts all 23 services every time.
* **Each Credentials service gets its own Postgres schema** (`?schema=` in `DATABASE_URL`): sharing the `registry`
  database's `public` schema with the Registry and Keycloak, Prisma refuses to migrate (P3005).
* **`connect_timeout=60`** on the Credentials services' database URLs: under emulation, Prisma's default 5 seconds is
  sometimes too short.
* **Signature V2 without `enable-v2.sh`**: set `DID_ENABLED` and `SIGNATURE_ENABLED` and start the `credentials`
  profile; Vault runs in dev mode with a `vault-init` job that enables the KV v2 engine.
* **OID4VC authentication on**, against this setup's Keycloak (`ENABLE_AUTH=true`, `JWKS_URI`, `AUTH_ISSUER`), with
  the service waiting for Keycloak; upstream runs it with authentication off, so anyone can create an offer.
* **nginx routes for production**: upstream's paths, plus `/.well-known/jwks.json` (where the OID4VC service's discovery
  says its keys are), `/.well-known/oauth-authorization-server` and the documents issued credentials link to (`/render-templates/`, `/contexts/`, `/vct/`), and
  403 for the issuer-side OID4VC calls.

Not included: Elasticsearch, notifications, ID generation, encryption, metrics (Kafka, ClickHouse, Redis), MinIO,
public key and context proxy services, DigiLocker, bulk issuance. (nginx is in the production file only.)

## Found while testing

* `nginx/nginx.conf`: the `/oid4vc-jwks.json` route always answers 500. Its `rewrite ... break` comes before the
  `set $oid4vc_upstream ...` that names the target, and `break` skips the rewrite-module directives after it, so
  `proxy_pass` gets an empty variable ("invalid URL prefix"). Putting `set` first fixes it (done in `nginx/routes.conf`).
* Records created by invitation aren't signed: `invite_signature_enabled` defaults to `true`, which skips signing.
* A `credentialTemplate`'s `credentialSubject` needs an `id`, or the Credential Issuance service fails with
  "Argument subjectId ... is missing". `{{osid}}` can't be used for it: it's empty when the template is filled.
* A token's issuer must equal `OAUTH2_RESOURCES_0_URI` (`http://keycloak:8080/...`); `try.py` requests tokens at that
  address, connecting to `127.0.0.1` (like curl's `--resolve`).

More, with what the docs say about each, is on the docs' [Tested setups](../../../learn/tested-setups.md) page.

Tested with Registry v2.2.0 and Credentials v2.2.0 on Docker 29 (amd64 images under emulation on Apple silicon).
