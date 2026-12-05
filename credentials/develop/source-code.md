---
title: "Work with the source code"
description: "Run the Sunbird RC Credentials services from source, to change or debug them."
---

# Work with the source code

Run the Credentials services from [`sunbird-rc-core`](https://github.com/Sunbird-RC/sunbird-rc-core)'s `services/` folder, to change or debug them. To run them without building, use the [Docker Compose setup](/credentials/install/docker-compose).

**You need** Node.js 20 (the images use 20.11.0) with `yarn`, Docker with Compose v2, and Python 3.9 or later for the check at the end.

```mermaid
flowchart LR
    Vault --> Identity[Identity]
    DB[(PostgreSQL)] --> Identity
    DB --> Schema[Credential Schema]
    Identity --> Schema
    DB --> Issuance[Credential Issuance]
    Identity --> Issuance
    Schema --> Issuance
    Issuance -.-> OID4VC["OID4VC (optional)"]
    Schema -.-> OID4VC
    Identity -.-> OID4VC
```

Start them in that order: each needs the ones before it.

::::: steps
::: step
### Get the source

```bash
git clone --depth 1 --branch {{version:credentials}} https://github.com/Sunbird-RC/sunbird-rc-core.git
CORE=$PWD/sunbird-rc-core
```
:::

::: step
### Start Postgres and Vault

From the [Docker Compose setup](/credentials/install/docker-compose)'s files, which publish Postgres on 5432 and Vault on 8200:

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/mysticmind/sunbird-rc-docs.git
cd sunbird-rc-docs && git sparse-checkout set deploy
cd deploy/compose/credentials
cp .env.example .env
docker compose up -d --wait db vault vault-init
source .env
DB=postgres://postgres:$POSTGRES_PASSWORD@localhost:5432/credentials
```
:::

::: step
### Run the Identity service

In the same shell. A dependency is fetched from GitHub over SSH; the `GIT_CONFIG_*` variables fetch it over HTTPS instead, as the services' Dockerfiles do, without changing your git settings. Each service then generates its database client, creates its tables (`prisma migrate deploy`) in its own schema, and starts:

```bash
cd $CORE/services/identity-service
GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=url.https://github.com/.insteadOf GIT_CONFIG_VALUE_0=ssh://git@github.com/ yarn install
export DATABASE_URL="$DB?schema=identity" VAULT_BASE_URL=http://localhost:8200/v1 VAULT_ROOT_PATH=http://localhost:8200/v1/kv \
  VAULT_TOKEN VAULT_TIMEOUT=5000 VAULT_PROXY=false SIGNING_ALGORITHM=Ed25519Signature2020 ENABLE_AUTH=false PORT=3332
npx prisma generate && npx prisma migrate deploy && yarn start
```
:::

::: step
### Run Credential Schema and Credential Issuance

Each in a new shell, after setting `CORE` and `DB` there as above (and `source .env` in the setup's folder):

```bash
cd $CORE/services/credential-schema
GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=url.https://github.com/.insteadOf GIT_CONFIG_VALUE_0=ssh://git@github.com/ yarn install
export DATABASE_URL="$DB?schema=credential_schema" IDENTITY_BASE_URL=http://localhost:3332 ENABLE_AUTH=false PORT=3333
npx prisma generate && npx prisma migrate deploy && yarn start
```

```bash
cd $CORE/services/credentials-service
GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=url.https://github.com/.insteadOf GIT_CONFIG_VALUE_0=ssh://git@github.com/ yarn install
export DATABASE_URL="$DB?schema=credentials" IDENTITY_BASE_URL=http://localhost:3332 SCHEMA_BASE_URL=http://localhost:3333 \
  CREDENTIAL_SERVICE_BASE_URL=http://localhost:3000 PORT=3000
npx prisma generate && npx prisma migrate deploy && yarn start
```

The other settings are in [Service configuration](/credentials/install/docker-compose#service-configuration). The
OID4VC service has no database and uses npm: `npm install`, then `npm run start`, with the settings in its tab there.
:::

::: step
### Check them

From the setup's folder, run its example script against the services you built:

```bash
python3 try.py
```
:::
:::::
