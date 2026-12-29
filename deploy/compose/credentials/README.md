# Sunbird RC Credentials on its own

A local stack of the Sunbird RC Credentials services (Identity, Credential Schema, Credential Issuance) with
Postgres and Vault, without the Registry, and a script that issues, verifies and revokes a credential against it.

The guide that explains each step is [Issue credentials from your own system](../../../credentials/guides/issue-from-your-system.md);
it shows the requests straight from `try.py`. The setup itself is on
[Credentials with Docker Compose](../../../credentials/install/docker-compose.md).

## Production

`docker-compose.prod.yml` (with `COMPOSE_FILE=docker-compose.yml:docker-compose.prod.yml` in `.env`) adds nginx with
HTTPS for wallets (`nginx/`, your certificate in `certs/`), Vault as a server that you initialise and unseal, the
services' ports on a private address only (`BIND_ADDRESS`: 3332, 3333, 3000 and the OID4VC service's 3400), and
restart policies. nginx serves only the OID4VC service's wallet-facing paths, and refuses creating offers and
presentation requests from outside. See "Production" on the docs page.

## Run it

Needs Docker with Compose, `curl` and `jq`, and Python 3.9 or later for the example scripts.

```bash
cp .env.example .env
docker compose up -d --wait
python3 try.py
```

`try.py` exits non-zero if any step fails, or if the revoked credential still verifies by id. To run it against
another deployment, set `IDENTITY`, `SCHEMA` and `CREDENTIAL` to its base URLs.

For wallets, add the OID4VC service with `--profile oid4vc`, and set `OID4VC_PUBLIC_URL` in `.env` to an address a
wallet can reach. `python3 try-oid4vc.py` then plays the wallet and the verifier: it issues a credential through
OpenID4VCI, presents it through OpenID4VP, checks the failure cases, and tries the other formats.

To stop, keeping the data:

```bash
docker compose --profile oid4vc down
```

Or to stop and delete the data, while the stack is up (after a plain `down`, Vault's unnamed volumes are left behind):

```bash
docker compose --profile oid4vc down -v
```

## Local use only

* Vault runs in **dev mode**: in memory and unsealed, with the root token from `.env`. Issuers' keys are lost when it
  stops. `vault-init` enables the KV v2 engine at `kv/` that the Identity service expects.
* The services run **without authentication**. The OID4VC service can check bearer tokens against your own OpenID
  Connect provider: set `OID4VC_ENABLE_AUTH`, `OID4VC_JWKS_URI` and `OID4VC_AUTH_ISSUER` in `.env`.

See "Before production" in the guide.

## Files

| File | What it is |
| --- | --- |
| `docker-compose.yml` | The services, every image written with its version |
| `docker-compose.prod.yml` | Production on one machine, on top of `docker-compose.yml` |
| `nginx/` | The OID4VC service's routes (`routes.conf`) and the HTTPS and plain-HTTP server templates, for production |
| `.env.example` | Passwords, switches, the OID4VC settings and the production ones (`BIND_ADDRESS`, `PUBLIC_HOST`) |
| `try.py` | Issuer DID, schema, issue, verify, formats, search, revoke |
| `try-oid4vc.py` | With the `oid4vc` profile: discovery, an offer, token, proof and credential, a presentation and its result, the failure cases, and the SD-JWT, mdoc and rendered-credential formats |

## Versions

The images in `docker-compose.yml` are the current Credentials release, written in full: there is nothing to pin. The
docs build fails if they fall behind `.vitepress/versions.json`, and `npm run new-release` updates them.

## Upstream

Written to be portable to `sunbird-rc-core`, which has no Credentials-only Compose setup today: its root
`docker-compose.yml` starts the whole platform, and its `.env.example` doesn't set the Vault and service URL
variables that the Credentials services need.

Tested with Credentials v2.2.0 (in which `try-oid4vc.py` stops at the credential request, a known problem) on Docker 29 (amd64 images under emulation on Apple silicon). Under emulation the
Credential Issuance service sometimes can't connect to Postgres within Prisma's default 5 second timeout, so
`DATABASE_URL` sets `connect_timeout=60`.
