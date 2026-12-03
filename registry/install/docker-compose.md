---
title: "Docker Compose Setup"
---

# Docker Compose Setup

::: info
**System requirements**: 4 cores · 8 GB RAM · 100 GB disk minimum.
:::

::::: steps
:::: step
### Get the compose file and environment template

Download the latest [docker-compose.yml](https://github.com/Sunbird-RC/sunbird-rc-core/blob/main/docker-compose.yml) and modify values as needed. Then download or create a `.env` file from the [`.env.example`](https://github.com/Sunbird-RC/sunbird-rc-core/blob/main/.env.example) template. The template only holds credentials and Keycloak settings; add the variables in the next step yourself.

::: tip
If you clone the `sunbird-rc-core` repository instead, note that it also contains a `docker-compose.override.yml` for local development. A plain `docker compose up` applies it automatically, switching the registry and V2 services to locally built `:local` images and mapping Postgres to host port `5433`. It is skipped when you pass files explicitly with `-f` (as in the image-pin workaround below).
:::
::::

:::: step
### Set the required environment variables

| ENV               | Value     | Description                                                                                     |
| ----------------- | --------- | ----------------------------------------------------------------------------------------------- |
| `RELEASE_VERSION` | `{{version:registry}}`  | The Registry [release](/use/releases). The images it doesn't cover are pinned below. |
| `SCHEMA_DIR`      | `schemas` | Relative path to the directory where schemas are created.                                       |

::: warning
Not every image that goes with this release has the `{{version:registry}}` tag. Three Registry services have no `{{version:registry}}` image, so `docker compose pull` fails for them with `RELEASE_VERSION={{version:registry}}`, and the recommended Credentials release is the `{{version:credentials}}` patch. Pin these images in a `docker-compose.pins.yml` next to your `docker-compose.yml`:

```yaml [docker-compose.pins.yml]
services:
  # Registry services with no {{version:registry}} image
  notification-ms:
    image: ghcr.io/sunbird-rc/sunbird-rc-notification-service:{{version:registry:sunbird-rc-notification-service}}
  id-gen-service:
    image: ghcr.io/sunbird-rc/id-gen-service:{{version:registry:id-gen-service}}
  encryption-service:
    image: ghcr.io/sunbird-rc/encryption-service:{{version:registry:encryption-service}}
  # Credentials {{version:credentials}}
  identity:
    image: ghcr.io/sunbird-rc/sunbird-rc-identity-service:{{version:credentials:sunbird-rc-identity-service}}
  credential-schema:
    image: ghcr.io/sunbird-rc/sunbird-rc-credential-schema:{{version:credentials:sunbird-rc-credential-schema}}
  credential:
    image: ghcr.io/sunbird-rc/sunbird-rc-credentials-service:{{version:credentials:sunbird-rc-credentials-service}}
  oid4vc-service:
    image: ghcr.io/sunbird-rc/sunbird-rc-oid4vc-service:{{version:credentials:sunbird-rc-oid4vc-service}}
```

Credentials `{{version:credentials}}` creates credential, status list and schema ids without DID documents by default; see the [release notes](/credentials/releases/{{version:credentials}}) to keep them resolvable. To stay on Credentials `v2.1.0`, leave out the four Credentials entries.

Then run Compose with both files, for example `docker compose -f docker-compose.yml -f docker-compose.pins.yml pull` followed by `docker compose -f docker-compose.yml -f docker-compose.pins.yml up -d`, and pass the same two `-f` options to the other `docker compose` commands on this page. Passing `-f` also stops Compose from loading the repository's local-development `docker-compose.override.yml`, which is what you want for a release install.
:::
::::

:::: step
### Add schemas and imports

Create the schema files in the `schemas` directory. Then create an `imports` directory and download the Keycloak realm file and the sample signing key file into it.

::: warning
The sample signing keys are for local use only — replace them before going to production.
:::
::::

::: step
### Set up Keycloak

```bash
docker-compose up -d db
docker-compose up -d keycloak
```

Open the Keycloak admin console at `http://localhost:8080/auth/`, go to **Clients** → `admin-api` → **Credentials** → **Regenerate Secret**, copy the value, and set `KEYCLOAK_SECRET` in `.env` with it.
:::

::: step
### Start everything and verify

```bash
docker-compose up -d
docker-compose ps
```

The registry swagger JSON is then available at `http://localhost:8091/api/docs/swagger.json` (the compose file maps the registry's container port `8081` to host port `8091`).
:::
:::::

## Signing, DIDs and Claims (Signature V2)

The compose file also starts Vault and the Credentials services (`identity`, `credential-schema`, `credential`), but signing, DIDs and claims are off by default, and the `identity` service needs an initialised, unsealed Vault. From the directory that holds `docker-compose.yml` and `.env`, run the [`enable-v2.sh`](https://github.com/Sunbird-RC/sunbird-rc-core/blob/main/enable-v2.sh) script from the `sunbird-rc-core` repository:

```bash
bash enable-v2.sh
```

It adds the Signature V2, DID, Claims and Vault settings to `.env` (skipping any already set), initialises and unseals Vault (saving the unseal keys and root token to `keys.txt`, which you must keep safe), starts the V2 services and restarts the registry with signing enabled. The script runs plain `docker compose` without `-f`, so in a clone of the repository it also loads the local-development `docker-compose.override.yml`; run it from a directory without that file to use the published images.

## Optional: OID4VCI / OID4VP (oid4vc-service)

`oid4vc-service` is opt-in: it belongs to the `oid4vc` compose profile and does not start with a plain `docker compose up -d`.

```bash
docker compose --profile oid4vc up -d
```

If you use the image pins above, add the same `-f` options to this command.

It listens on port `3400`, and nginx proxies `/oid4vc/`, `/vp/` and the OID4VCI `.well-known` routes to it. To have the registry create a wallet offer after it issues a credential, add these to the `registry` service's `environment` in `docker-compose.yml` (the compose file does not pass them by default, and the built-in `localhost` offer URL does not reach another container):

```yaml
      - oid4vc_enabled=true
      - oid4vc_offer_url=http://oid4vc-service:3400/oid4vc/offer
```

With the flag off, the registry never calls the service. See the [Environment Variable Reference](/registry/configure/environment-variables).

