---
title: "Work with the source code"
description: "Run the Sunbird RC Credentials services from source, to change or debug them."
---

# Work with the source code

For changing or debugging the Credentials services themselves. To run them, use the [Docker Compose setup](/credentials/install/docker-compose) instead.

The services are in [`services/`](https://github.com/Sunbird-RC/sunbird-rc-core/tree/{{version:credentials}}/services) in `sunbird-rc-core`.

* Node.js `v20.11.0` ([nodejs.org](https://nodejs.org/)) and `yarn`, plus Docker with Compose v2 for Postgres and Vault
* Runs identity-service, credential-schema, and credentials-service locally, plus the optional oid4vc-service (v2.1.0+) for OpenID4VCI / OpenID4VP. Vault and Postgres are required; run them from the [Docker Compose setup](/credentials/install/docker-compose) (`docker compose up -d --wait db vault vault-init`).
* Environment variables: the [Compose file]({{repo-url}}/public/examples/credentials-standalone/docker-compose.yml) shows the values each service expects (for example `DATABASE_URL`, and the Vault settings), and [Service configuration](/credentials/install/docker-compose#service-configuration) lists them.
* Per service: `cd` into the service directory, `yarn install`, `npx prisma migrate deploy` (creates the service's tables; the images do this on start), then `yarn start`. oid4vc-service has no database and uses npm instead (`npm install`, then `npm run start`).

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
    Creds -.-> OID4VC[OID4VC Service<br/>optional]
    Schema -.-> OID4VC
    Identity -.-> OID4VC
```
