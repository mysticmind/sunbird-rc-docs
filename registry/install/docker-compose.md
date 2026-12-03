---
title: "Docker Compose Setup"
description: "Run the Sunbird RC Registry with Docker Compose: Keycloak, the Registry and the Claims service, with optional signed credentials and wallet support."
---

# Docker Compose Setup

Runs the Registry with Postgres, Keycloak (sign-in) and the Claims service (attestation), with authentication on. Two optional profiles add signed credentials from records (the Credentials services) and wallet support (OpenID4VCI / OpenID4VP).

The Compose file sets the image of every service to the version that goes with **Registry {{version:registry}}** and **Credentials {{version:credentials}}**, so there is nothing to pin. The files are in [`public/examples/registry`]({{repo-url}}/public/examples/registry) in this documentation's repository, with a `try.sh` that runs the first flow below.

::: info
**System requirements**: 4 cores · 8 GB RAM · 20 GB disk for a local setup. The images are built for `linux/amd64`; on Apple silicon they run under emulation, so the first start takes several minutes.
:::

::::: steps
:::: step
### Get the files

```bash
mkdir sunbird-rc-registry && cd sunbird-rc-registry && mkdir schemas
for f in docker-compose.yml .env.example realm-export.json try.sh schemas/Learner.json; do
  curl -fsS -o $f {{repo-raw}}/public/examples/registry/$f
done
cp .env.example .env
```

| File | What it is |
| --- | --- |
| [`docker-compose.yml`]({{repo-url}}/public/examples/registry/docker-compose.yml) | The services, with their images and settings |
| [`.env.example`]({{repo-url}}/public/examples/registry/.env.example) | Passwords, secrets and switches; copy it to `.env` |
| [`realm-export.json`]({{repo-url}}/public/examples/registry/realm-export.json) | The `sunbird-rc` Keycloak realm, imported on first start |
| [`schemas/Learner.json`]({{repo-url}}/public/examples/registry/schemas/Learner.json) | A sample schema; replace it with your own |
| [`try.sh`]({{repo-url}}/public/examples/registry/try.sh) | Runs the first flow on this page |
::::

:::: step
### Set the passwords and secrets

`.env` works as it is on your own machine. Anywhere else, change these first:

| Variable | What it is |
| --- | --- |
| `POSTGRES_PASSWORD` | The database password |
| `KEYCLOAK_ADMIN_USER`, `KEYCLOAK_ADMIN_PASSWORD` | Keycloak's own administrator, for its console at `http://localhost:8080/auth/` |
| `KEYCLOAK_SECRET` | The secret of the `admin-api` client, which the Registry and your back-end systems use. The `keycloak-init` service sets it in Keycloak, so there is nothing to copy from the Keycloak console |
| `KEYCLOAK_DEFAULT_USER_PASSWORD` | The password the Registry gives the record owners it creates in Keycloak |
::::

:::: step
### Add your schemas

Put your schema files in `schemas/`; the sample `Learner.json` shows the shape. See [Creating your own schemas](/registry/schemas/creating-your-own-schemas) and [Schema configuration](/registry/schemas/schema-configuration).

The Registry reads schema files when it starts, so restart it after changing one:

```bash
docker compose restart registry
```
::::

:::: step
### Start the Registry

```bash
docker compose up -d --wait
```

`--wait` returns once every service reports healthy.

| Service | Port | What it does |
| --- | --- | --- |
| `registry` | 8081 | The Registry APIs; Swagger at `http://localhost:8081/swagger-ui.html` |
| `keycloak` | 8080 | Sign-in for administrators and record owners |
| `claim-ms` | 8082 | Attestation claims |
| `db` | | Postgres, for all of them |
| `keycloak-init` | | Sets the `admin-api` secret from `.env`, then exits |
::::

:::: step
### Try it

Run the whole flow with `bash try.sh`, or step by step:

<<< @/public/examples/registry/try.sh#setup{bash}

A token's issuer must match the address the Registry knows Keycloak by, `http://keycloak:8080`, so the script asks for tokens at that address, pointed at your machine with `--resolve`. Your own applications must do the same: request tokens from the URL the Registry is configured with (`OAUTH2_RESOURCES_0_URI`).

**An administrator token**, from the `admin-api` client's service account, which has the `admin` role:

<<< @/public/examples/registry/try.sh#admin-token{bash}

**Invite a learner.** The Registry creates the record and, from the schema's `ownershipAttributes`, a Keycloak account for its owner:

<<< @/public/examples/registry/try.sh#invite{bash}

**The learner signs in** with their email and the default password, and reads their own record:

<<< @/public/examples/registry/try.sh#owner{bash}

**The administrator reads and searches.** Search leaves out the fields the schema marks private (`email` and `phone`):

<<< @/public/examples/registry/try.sh#admin-read{bash}
::::
:::::

## Signed credentials (Signature V2)

To have the Registry issue a signed verifiable credential for each record, set both of these to `true` in `.env` and start the `credentials` profile, which adds Vault and the Credentials services:

```bash
# in .env: DID_ENABLED=true and SIGNATURE_ENABLED=true
docker compose --profile credentials up -d --wait
```

The Registry restarts with signing on. A schema needs a `credentialTemplate` for its records to be signed; in the sample, it maps the learner's fields into a W3C credential. The template's `credentialSubject` must have an `id`, or issuing fails.

Records you create are signed; records created by invitation are not (by default, `invite_signature_enabled=true` skips signing for invites). With signing on, `try.sh` also creates a record and fetches its credential:

<<< @/public/examples/registry/try.sh#signed{bash}

The credential is an `ldp_vc` with an `Ed25519Signature2020` proof, issued by a DID the Registry creates for the schema. See [Signature V1 or V2](/registry/develop/source-code#signature-v1-or-v2).

::: info
Vault runs in dev mode in this setup: in memory, so the issuer's keys are lost when it stops. See "Before production" below.
:::

## Wallets: OpenID4VCI and OpenID4VP

To issue credentials to wallets and verify presentations from them, also start the `oid4vc` profile, and set `OID4VC_PUBLIC_URL` in `.env` to a URL a wallet can reach, port included:

```bash
docker compose --profile credentials --profile oid4vc up -d --wait
curl -f http://localhost:3400/health
```

With `OID4VC_ENABLED=true` in `.env`, the Registry also creates a wallet offer for each credential it issues. See [Wallet Integration](/credentials/wallets/wallet-integration).

## Not included

These services are in the full `sunbird-rc-core` Compose file but not in this setup: Elasticsearch search, notifications, ID generation, field encryption, metrics (Kafka, ClickHouse), file storage (MinIO), nginx, the public key and context proxy services, DigiLocker and bulk issuance. Their settings are in the [Environment Variable Reference](/registry/configure/environment-variables).

## Before production

This setup is for local use. Before anything else:

* **Secrets**: change every password and secret in `.env`, and keep `.env` out of version control.
* **Keycloak**: run it with its own database and TLS, at a public URL your users and the Registry both use.
* **Vault**: run Vault in production mode, with storage, unsealing and key backups (see "Deploy Vault" in [Credentials setup](/credentials/install/services-setup)).
* **Network**: put the Registry and the Credentials services behind a gateway with TLS; the Credential Issuance service has no authentication of its own.

## Stop and clean up

```bash
docker compose --profile credentials --profile oid4vc down      # stop, keep the data
docker compose --profile credentials --profile oid4vc down -v   # stop and delete the data
```
