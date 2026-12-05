---
title: "Work with the source code"
---

# Work with the source code

Use the `sunbird-rc-core` project: the `java` folder contains all the registry modules plus the claims service.

## Is this the right page for you?

This page is for building and running the **Registry** from source, for example to contribute code or to debug locally. Sunbird RC has two components, Registry and Credentials, which can be used on their own or together. Pick the path that matches what you need:

| You want to…                                      | Start here                                                                                                                                                      |
| ------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Try Sunbird RC quickly, or deploy it, without building anything | [Registry with Docker Compose](/registry/install/docker-compose)                                                         |
| Run only the Credentials services | [Credentials with Docker Compose](/credentials/install/docker-compose) |
| Build and run the Registry from source            | This page                                                                                                                                                       |
| Use Registry and Credentials together from source | This page, then enable **Credentials (Signature V2)** under [Feature services](#feature-services)                                                               |

## Where things are

| What | Where |
| --- | --- |
| Backend repositories | [github.com/Sunbird-RC](https://github.com/Sunbird-RC) |
| Deployment | [Registry with Docker Compose](/registry/install/docker-compose), for development and production |
| Schemas | Your own: in `schemas/` for the [Docker Compose setup](/registry/install/docker-compose); in `java/registry/src/main/resources/public/_schemas` when running from source (create the folder; see [Create your own schemas](/registry/schemas/creating-your-own-schemas)) |

::: info
sunbird-rc-core's own `docker-compose.yml` mounts `java/registry/src/main/resources/public/_schemas` by default (`SCHEMA_DIR`), but that folder isn't in the repository, so without `SCHEMA_DIR` it starts with no schemas.
:::

## Build and run from source

::: info
**Already running Sunbird RC?** Read the release notes for the version you're moving to before rebuilding: [Registry v2.1.0](/registry/releases/v2.1.0) and [Credentials v2.1.0](/credentials/releases/v2.1.0). If your registry signs with the legacy signer, see **Signature V1 or V2** below before changing any signature settings.
:::

::: info
**You need** JDK 11 ([Adoptium](https://adoptium.net/); the build uses the Maven wrapper, so no Maven install), `curl` and Docker with Compose v2.
:::

::::: steps
::: step
### Add your schemas

Create a `_schemas/` folder at `java/registry/src/main/resources/public/` and place your schema files there. See [Create your own schemas](/registry/schemas/creating-your-own-schemas) to write your own. The files are copied into the build, so rebuild after changing them.
:::

::: step
### Compile the registry

```bash
$ sh configure-dependencies.sh
$ cd java
$ ./mvnw clean install -DskipTests
$ cd ..
```

This produces `java/registry/target/registry.jar`.
:::

::: step
### Start the dependent services

Use the files of the [Docker Compose setup](/registry/install/docker-compose) to run Postgres and Keycloak:

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/mysticmind/sunbird-rc-docs.git
cd sunbird-rc-docs && git sparse-checkout set deploy
cd deploy/compose/registry
cp .env.example .env
docker compose up -d --wait db keycloak keycloak-init
```

Keycloak imports the `sunbird-rc` realm, and `keycloak-init` sets the `admin-api` client's secret to `KEYCLOAK_SECRET` from `.env`. For other feature services, see **Feature services** below.
:::

::: step
### Set the environment

Give the registry the same values (see the [Environment Variable Reference](/registry/configure/environment-variables), and the `registry` service in the [Docker Compose setup's file]({{repo-url}}/deploy/compose/registry/docker-compose.yml) for more examples):

```bash
source .env
export connectionInfo_uri=jdbc:postgresql://localhost:5432/registry connectionInfo_username=postgres \
  connectionInfo_password=$POSTGRES_PASSWORD sunbird_sso_admin_client_secret=$KEYCLOAK_SECRET \
  sunbird_keycloak_user_set_password=true sunbird_keycloak_user_password=$KEYCLOAK_DEFAULT_USER_PASSWORD \
  elastic_search_password=
```

`elastic_search_password` is required by the configuration even with Elasticsearch off.

The registry's defaults already point at Keycloak on `http://localhost:8080`, so request tokens from that address too. Claims are on by default (`claims_enabled=true`): to work on attestation, run the Claims service from source as well (`java/claim`; the Compose file's `claim-ms` waits for a registry inside Compose); otherwise also export `claims_enabled=false`.
:::

::: step
### Run the registry

```bash
$ java -jar java/registry/target/registry.jar
```

Or, from `java/registry`, `../mvnw spring-boot:run`.
:::
:::::

## Feature services

Most can run via the project's `docker-compose.yml` for local dev. Enable or disable each with its own flag:

| Service                      | Flag                                                                      | Notes                                                                                                                                                                                                                                                                               |
| ---------------------------- | ------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Encryption Service           | `encryption_enabled=true`                                                 |                                                                                                                                                                                                                                                                                     |
| ID Gen Service               | `idgen_enabled=true`                                                      |                                                                                                                                                                                                                                                                                     |
| Credentials (Signature V2)   | `signature_enabled=true`, `did_enabled=true`, `certificate_enabled=true`  | Also set `signature_provider=dev.sunbirdrc.registry.service.impl.SignatureV2ServiceImpl`; the other `signature_v2_*`/`did_*` envs default correctly in `docker-compose.yml`. `certificate_enabled` is what generates PDFs. Use this when running Registry and Credentials together. |
| Legacy signer (Signature V1) | `signature_enabled=true`                                                  | Uses `signature_provider=dev.sunbirdrc.registry.service.impl.SignatureV1ServiceImpl`, which is the registry's default. Configure with `sign_url`, `verify_url`, `keys_url` and `sign_health_check_url`.                                                                             |
| Keycloak Service             | `authentication_enabled=true`                                             | Owner accounts are created for schemas with `ownershipAttributes` (`enableLogin` defaults to `true`); check envs starting with `sunbird_sso_`, `sunbird_keycloak`, `oauth2_resource_`                                                                                                                                                                   |
| ElasticSearch Service        | `search_providerName=dev.sunbirdrc.registry.service.ElasticSearchService` | Supports v6; configure with `elastic_search_*` envs                                                                                                                                                                                                                                 |
| Claims Service               | `claims_enabled=true`                                                     |                                                                                                                                                                                                                                                                                     |
| File Storage Service         | `filestorage_enabled=true`                                                | Configure with `filestorage_*` envs; backed by Minio (S3-compatible cloud storage or a local Minio instance)                                                                                                                                                                        |
| Kafka & Zookeeper            |                                                                           | Needed for `async_enabled`, `event_enabled` (with `KafkaEventService`), or `notification_async_enabled`                                                                                                                                                                                 |
| Metrics Service              | `event_enabled=true`                                                      | Configure with `event_*` envs                                                                                                                                                                                                                                                       |
| Notification Service         | `notification_enabled=true`                                               | Configure with `notification_*` envs                                                                                                                                                                                                                                                |
| Redis Service                | `manager_type=DistributedDefinitionsManager`                              | Configure with `redis_*` envs                                                                                                                                                                                                                                                       |
| OID4VC wallet offers (not usable in v2.1.0: the offer is only logged) | `oid4vc_enabled=true`                                                     | Optional, added in v2.1.0. Needs `oid4vc-service` (the `oid4vc` profile in `docker-compose.yml`, port `3400`); set `oid4vc_offer_url` to its `/oid4vc/offer` endpoint |

## Signature V1 or V2

The registry can sign credentials in two ways:

* **Signature V1 (legacy signer)**: the registry's built-in default. Use this if you run the Registry on its own with an existing V1 signer.
* **Signature V2 (Credentials)**: the registry hands signing and DIDs to the Credentials services. The project's `docker-compose.yml` selects the V2 provider by default but leaves signing and DIDs off (`SIGNATURE_ENABLED` and `DID_ENABLED` default to `false`); in the [Docker Compose setup](/registry/install/docker-compose#signed-credentials-signature-v2), set both to `true` in `.env` and start the `credentials` profile.

::: warning
**Existing adopters:** after switching from V1 to V2, the Registry signs with keys in Vault and no longer verifies credentials issued under V1. See [Upgrading](/use/upgrading#compatibility).
:::

::: danger
**Troubleshooting: Prisma migration issue.** Happens when Prisma migration tables aren't set and the database isn't empty.

* If you can wipe the database, do so and set up the identity service first.
* In production (or wherever cleanup isn't possible), [baseline the database](https://www.prisma.io/docs/orm/prisma-migrate/workflows/baselining) and restart the identity, credential-schema, and credential services.
:::

