---
title: "Working with Source Code"
---

# Working with Source Code

Use the `sunbird-rc-core` project: the `java` folder contains all the registry modules plus the claims service.

## Is this the right page for you?

This page is for building and running the **Registry** from source, for example to contribute code or to debug locally. Sunbird RC has two components, Registry and Credentials, which can be used on their own or together. Pick the path that matches what you need:

| You want to…                                      | Start here                                                                                                                                                      |
| ------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Try Sunbird RC quickly, without building anything | [Docker Compose Setup](/registry/install/docker-compose)                                                         |
| Deploy to a cluster                               | [Helm Setup](/registry/install/helm)                                                                             |
| Run only the Credentials services                 | [Credentialling Services setup (Dev / Docker / Helm)](/credentials/install/services-setup) |
| Build and run the Registry from source            | This page                                                                                                                                                       |
| Use Registry and Credentials together from source | This page, then enable **Credentials (Signature V2)** under [Feature services](#feature-services)                                                               |

::: info
**Already running Sunbird RC?** Read the release notes for the version you're moving to before rebuilding: [Registry v2.1.0](/registry/releases/v2.1.0) and [Credentials v2.1.0](/credentials/releases/v2.1.0). If your registry signs with the legacy signer, see **Signature V1 or V2** below before changing any signature settings.
:::

::: info
**Java version**: JDK 11
:::

::::: steps
::: step
### Compile the registry

```bash
$ sh configure-dependencies.sh
$ cd java
$ ./mvnw clean install -DskipTests
$ cd ..
```

This produces a JAR in `java/registry/target`.
:::

::: step
### Configure schemas

Create a `_schemas/` folder at `java/registry/src/main/resources/public/` and place your schema files there. See [Creating Your Own Schemas](/registry/schemas/creating-your-own-schemas) to write your own.
:::

::: step
### Install dependencies and run

1. `cd java`
2. `./mvnw clean install`
3. Set up the database and any feature-dependent services (see **Feature services** below)
4. Set the minimum required env vars: `connectionInfo_uri`, `connectionInfo_username`, `connectionInfo_password`, `authentication_enabled`. Variables starting with `connectionInfo_` configure the database (see [Environment Variable Reference](/registry/configure/environment-variables)); see the `registry` service in the [Docker Compose setup's file]({{repo-url}}/public/examples/registry/docker-compose.yml) for examples.
5. `cd` to the `registry` package, export the env vars, run `../mvnw spring-boot:run`
:::

::: step
### Start the dependent services

Use the files of the [Docker Compose setup](/registry/install/docker-compose) to run Postgres and Keycloak:

```bash
for f in docker-compose.yml .env.example realm-export.json; do
  curl -fsS -o $f {{repo-raw}}/public/examples/registry/$f
done
cp .env.example .env
docker compose up -d --wait db keycloak keycloak-init
```

Keycloak imports the `sunbird-rc` realm, and `keycloak-init` sets the `admin-api` client's secret to `KEYCLOAK_SECRET` from `.env`. Give the registry the same values:

```bash
source .env
export connectionInfo_uri=jdbc:postgresql://localhost:5432/registry connectionInfo_username=postgres \
  connectionInfo_password=$POSTGRES_PASSWORD sunbird_sso_admin_client_secret=$KEYCLOAK_SECRET \
  sunbird_keycloak_user_password=$KEYCLOAK_DEFAULT_USER_PASSWORD
```

The registry's defaults already point at Keycloak on `http://localhost:8080`, so request tokens from that address too. To work on attestation, run the Claims service from source as well (`java/claim`); the Compose file's `claim-ms` waits for a registry inside Compose.
:::

::: step
### Run the registry

```bash
$ java -jar java/registry/target/registry.jar
```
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
| Keycloak Service             | `authentication_enabled=true`                                             | Plus `enableLogin` in the schema; check envs starting with `sunbird_sso_`, `sunbird_keycloak`, `oauth2_resource_`                                                                                                                                                                   |
| ElasticSearch Service        | `search_providerName=dev.sunbirdrc.registry.service.ElasticSearchService` | Supports v6; configure with `elastic_search_*` envs                                                                                                                                                                                                                                 |
| Claims Service               | `claims_enabled=true`                                                     |                                                                                                                                                                                                                                                                                     |
| File Storage Service         | `filestorage_enabled=true`                                                | Configure with `filestorage_*` envs; backed by Minio (S3-compatible cloud storage or a local Minio instance)                                                                                                                                                                        |
| Kafka & Zookeeper            |                                                                           | Needed for `async_enabled`, `event_enabled`, or `notification_enabled`/`notification_async_enabled`                                                                                                                                                                                 |
| Metrics Service              | `event_enabled=true`                                                      | Configure with `event_*` envs                                                                                                                                                                                                                                                       |
| Notification Service         | `notification_enabled=true`                                               | Configure with `notification_*` envs                                                                                                                                                                                                                                                |
| Redis Service                | `manager_type=DistributedDefinitionsManager`                              | Configure with `redis_*` envs                                                                                                                                                                                                                                                       |
| OID4VC wallet offers         | `oid4vc_enabled=true`                                                     | Optional, added in v2.1.0. Needs `oid4vc-service` (the `oid4vc` profile in `docker-compose.yml`, port `3400`); set `oid4vc_offer_url` to its `/oid4vc/offer` endpoint |

## Signature V1 or V2

The registry can sign credentials in two ways:

* **Signature V1 (legacy signer)**: the registry's built-in default. Use this if you run the Registry on its own with an existing V1 signer.
* **Signature V2 (Credentials)**: the registry hands signing and DIDs to the Credentials services. The project's `docker-compose.yml` selects the V2 provider by default but leaves signing and DIDs off (`SIGNATURE_ENABLED` and `DID_ENABLED` default to `false`); in the [Docker Compose setup](/registry/install/docker-compose#signed-credentials-signature-v2), set both to `true` in `.env` and start the `credentials` profile.

::: warning
**Existing adopters:** switching from V1 to V2 changes how new credentials are signed and which DIDs they use. Check the impact on credentials you have already issued before switching.
:::

::: danger
**Troubleshooting: Prisma migration issue.** Happens when Prisma migration tables aren't set and the database isn't empty.

* If you can wipe the database, do so and set up the identity service first.
* In production (or wherever cleanup isn't possible), [baseline the database](https://www.prisma.io/docs/orm/prisma-migrate/workflows/baselining) and restart the identity, credential-schema, and credential services.
:::

