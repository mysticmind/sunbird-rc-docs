# Sunbird RC Credentials on its own

A local stack of the Sunbird RC Credentials services (Identity, Credential Schema, Credential Issuance) with
Postgres and Vault, without the Registry, and a script that issues, verifies and revokes a credential against it.

The guide that explains each step is
"Issue credentials from your own system"
(`credentials/guides/issue-from-your-system.md`); it shows the requests straight from `try.sh`.

## Production

`docker-compose.prod.yml` (with `COMPOSE_FILE=docker-compose.yml:docker-compose.prod.yml` in `.env`) adds nginx with
HTTPS (`nginx/`, your certificate in `certs/`), Vault as a server that you initialise and unseal, no published internal ports, and restart policies. See
"Production" on `credentials/install/docker-compose.md`.

## Run it

Needs Docker with Compose, `curl` and `jq`.

```bash
cp .env.example .env
docker compose up -d --wait
bash try.sh
```

`try.sh` exits non-zero if any step fails, or if the revoked credential still verifies by id. To run it against
another deployment, set `IDENTITY`, `SCHEMA` and `CREDENTIAL` to its base URLs.

Stop and remove everything, data included:

```bash
docker compose down -v
```

## Local use only

* Vault runs in **dev mode**: in memory and unsealed, with the root token from `.env`. Issuers' keys are lost when it
  stops. `vault-init` enables the KV v2 engine at `kv/` that the Identity service expects.
* The services run **without authentication**.

See "Before production" in the guide.

## Versions

The images in `docker-compose.yml` are the current Credentials release, written in full: there is nothing to pin. The
docs build fails if they fall behind `.vitepress/versions.json`, and `npm run new-release` updates them.

## Upstream

Written to be portable to `sunbird-rc-core`, which has no Credentials-only Compose setup today: its root
`docker-compose.yml` starts the whole platform, and its `.env.example` doesn't set the Vault and service URL
variables that the Credentials services need.

Tested with Credentials v2.1.0.1 on Docker 29 (amd64 images under emulation on Apple silicon). Under emulation the
Credential Issuance service sometimes can't connect to Postgres within Prisma's default 5 second timeout, so
`DATABASE_URL` sets `connect_timeout=60`.
