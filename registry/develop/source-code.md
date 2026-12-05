---
title: "Work with the source code"
---

# Work with the source code

Build and run the **Registry** from [`sunbird-rc-core`](https://github.com/Sunbird-RC/sunbird-rc-core), to contribute code or debug locally: its `java` folder has the Registry modules and the Claims service. To run Sunbird RC without building it, use [Registry with Docker Compose](/registry/install/docker-compose) or [Credentials with Docker Compose](/credentials/install/docker-compose).

**You need** JDK 11 ([Adoptium](https://adoptium.net/); the build uses the Maven wrapper), `curl`, and Docker with Compose v2. Run every step in the same shell, from the same starting folder.

::::: steps
::: step
### Get the source

At the release you want, here {{version:registry}}:

```bash
git clone --depth 1 --branch {{version:registry}} https://github.com/Sunbird-RC/sunbird-rc-core.git
CORE=$PWD/sunbird-rc-core
```
:::

::: step
### Add your schemas

The Registry loads the schemas in `java/registry/src/main/resources/public/_schemas`, which isn't in the repository: create it and put your schema files there (see [Create your own schemas](/registry/schemas/creating-your-own-schemas)). They're built into the jar, so rebuild after changing one.

```bash
mkdir -p $CORE/java/registry/src/main/resources/public/_schemas
```
:::

::: step
### Compile the Registry

```bash
(cd $CORE && sh configure-dependencies.sh && cd java && ./mvnw clean install -DskipTests)
```

This produces `java/registry/target/registry.jar`.
:::

::: step
### Start Postgres and Keycloak

From the [Docker Compose setup](/registry/install/docker-compose)'s files:

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/mysticmind/sunbird-rc-docs.git
cd sunbird-rc-docs && git sparse-checkout set deploy
cd deploy/compose/registry
cp .env.example .env
docker compose up -d --wait db keycloak keycloak-init
```

Keycloak imports the `sunbird-rc` realm, and `keycloak-init` sets the `admin-api` client's secret to `KEYCLOAK_SECRET` from `.env`.
:::

::: step
### Set the environment

Give the Registry the same values (more in the [Environment Variable Reference](/registry/configure/environment-variables) and the setup's [`docker-compose.yml`]({{repo-url}}/deploy/compose/registry/docker-compose.yml)):

```bash
source .env
export connectionInfo_uri=jdbc:postgresql://localhost:5432/registry connectionInfo_username=postgres \
  connectionInfo_password=$POSTGRES_PASSWORD sunbird_sso_admin_client_secret=$KEYCLOAK_SECRET \
  sunbird_keycloak_user_set_password=true sunbird_keycloak_user_password=$KEYCLOAK_DEFAULT_USER_PASSWORD \
  elastic_search_password= claims_enabled=false
```

`elastic_search_password` is required even with Elasticsearch off. The Registry's defaults point at Keycloak on `http://localhost:8080`, so request tokens there too. To work on attestation, leave out `claims_enabled=false` and run the Claims service from source as well (`java/claim`).
:::

::: step
### Run the Registry

```bash
java -jar $CORE/java/registry/target/registry.jar
```

It listens on `http://localhost:8081` (`curl http://localhost:8081/health`). Or, from `$CORE/java/registry`, run `../mvnw spring-boot:run`.
:::
:::::

## Feature services

`sunbird-rc-core`'s own `docker-compose.yml` runs most of them for local development. Each has its own switch:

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
