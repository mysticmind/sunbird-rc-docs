---
title: "Environment variables"
---

# Environment variables

The settings of the Registry and its supporting services. The Registry's are checked against its `application.yml` in {{version:registry}}; the config *files* (audit, notifications, view templates) are on [Configuration files](/registry/configure/configuration-files).

::: warning
The **Certificate Api service** and **Certificate signer service** sections below cover `certificate-api` and `certificate-signer`. Their source is no longer in the `services/` directory of `sunbird-rc-core`, but their published images are still used by the Signature V1 stack (`docker-compose-v1.yml`), and the registry reaches them through `sign_url`, `verify_url` and `pdf_url`. With Signature V2, signing is handled by the Credentials services instead.
:::

## Registry

| Property                                                                                                                                 | Description                                                                                                                   |
| ---------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------- |
| `notification_enabled`                                                                                                                   | boolean: whether notifications are sent                                                                                      |
| `notification_url` | URL used to send notifications (also used for the health check) |
| `notification_async_enabled`                                                                                                             | send notifications asynchronously                                                                                             |
| `notification_topic`                                                                                                                     | if async, the Kafka topic notification events are sent to                                                                     |
| `registry_perRequest_indexCreation_enabled`                                                                                              | boolean: whether an index needs to be created at the database level                                                          |
| `external_entities`                                                                                                                      | comma-separated list of external entities                                                                                     |
| `workflow.enable`                                                                                                                        | boolean: enable/disable the workflow (attestation policy)                                                                    |
| `async_enabled`                                                                                                                          | create entities asynchronously                                                                                                |
| `kafka_create_entity_topic`                                                                                                              | if async, the topic new async create requests are pushed to                                                                   |
| `kafka_post_create_entity_topic`                                                                                                         | if async, the topic the create-entity response is pushed to                                                                   |
| `search_offset`                                                                                                                          | default search offset                                                                                                         |
| `search_limit`                                                                                                                           | default search result limit (a request's `limit` overrides it, with no cap)                                                                                               |
| `search_expandInternal`                                                                                                                  | boolean: expand search results to include internal objects                                                                   |
| `database_provider`                                                                                                                      | which database to use: `SQLG` (PostgreSQL, the supported option); `NEO4J`, `CASSANDRA`, `ORIENTDB` and `TINKERGRAPH` (in memory) are [experimental](/help/faqs#what-databases-can-be-used-for-registry) |
| `connectionInfo_uri`                                                                                                                     | DB connection URL, e.g. `jdbc:postgresql://localhost:5432/yourdb`                                                             |
| `connectionInfo_username`                                                                                                                | DB username                                                                                                                   |
| `connectionInfo_password`                                                                                                                | DB password                                                                                                                   |
| `connectionInfo_maxPoolSize`                                                                                                             | DB connection pool size                                                                                                       |
| `verify_url`                                                                                                                             | URL to verify an issued VC; point at `{certificate_signer}/verify`                                                           |
| `certificate_health_check_url`                                                                                                           | certificate API service health-check URL                                                                                      |
| `audit_enabled`                                                                                                                          | enable audit logging                                                                                                          |
| `audit_frame_store`                                                                                                                      | `FILE` (store logs in files) or `DATABASE` (store in the primary DB, and ElasticSearch if enabled)                            |
| `audit_suffix`                                                                                                                           | suffix appended to the schema name to store audit info per entity type                                                        |
| `audit_suffixSeparator`                                                                                                                  | separator between entity name and `audit_suffix`                                                                              |
| `validation_enabled`                                                                                                                     | boolean: validate request body against a specific format                                                                     |
| `validation_type`                                                                                                                        | format to validate against, e.g. `JSON`                                                                                       |
| `service_connection_timeout`                                                                                                             | connection timeout (ms) for the underlying request config                                                                     |
| `service_connection_request_timeout`                                                                                                     | timeout (ms) when requesting a connection from the connection manager                                                         |
| `service_read_timeout`                                                                                                                   | socket read timeout (ms)                                                                                                      |
| `http_max_connections`                                                                                                                   | max HTTP connections                                                                                                          |
| `taskExecutor_index_threadPoolName`                                                                                                      | thread name prefix for the index task executor                                                                                |
| `taskExecutor_index_corePoolSize`                                                                                                        | core pool size                                                                                                                |
| `taskExecutor_index_maxPoolSize`                                                                                                         | max pool size                                                                                                                 |
| `taskExecutor_index_queueCapacity`                                                                                                       | `BlockingQueue` capacity                                                                                                      |
| `auditTaskExecutor_threadPoolName`                                                                                                       | thread name prefix for the audit task executor                                                                                |
| `auditTaskExecutor_corePoolSize`                                                                                                         | core pool size                                                                                                                |
| `auditTaskExecutor_maxPoolSize`                                                                                                          | max pool size                                                                                                                 |
| `auditTaskExecutor_queueCapacity`                                                                                                        | `BlockingQueue` capacity                                                                                                      |
| `elastic_search_connection_url`                                                                                                          | ElasticSearch connection URL (used when `search_providerName` enables it)                                                     |
| `search_providerName` | `dev.sunbirdrc.registry.service.NativeSearchService` (default: search runs on the main database) or `dev.sunbirdrc.registry.service.ElasticSearchService` |
| `sunbird_sso_realm`                                                                                                                      | identity-provider realm name                                                                                                  |
| `sunbird_sso_url`                                                                                                                        | identity-provider connection URL                                                                                              |
| `sunbird_sso_admin_client_id`                                                                                                            | admin client ID                                                                                                               |
| `sunbird_sso_admin_client_secret`                                                                                                        | secret for the above admin client                                                                                             |
| `sunbird_sso_publickey` | must be set, even to an empty value: the Registry's configuration reads it at startup. The setups set it empty |
| `sunbird_keycloak_user_set_password`                                                                                                     | boolean: set a default password for new entity owners                                                                        |
| `sunbird_keycloak_user_password`                                                                                                         | the default password, if the above is true                                                                                    |
| `identity_user_actions`                                                                                                                  | identity-provider actions to trigger, e.g. `VERIFY_EMAIL`, `UPDATE_PROFILE`, `UPDATE_PASSWORD`, `TERMS_AND_CONDITIONS`        |
| `identity_provider`                                                                                                                      | implementation class: `dev.sunbirdrc.auth.keycloak.KeycloakProviderImpl` (default), `dev.sunbirdrc.auth.genericiam.AuthProviderImpl` or `dev.sunbirdrc.auth.auth0.Auth0ProviderImpl` |
| `oauth2_resource_uri` | issuer URL of the first trusted token issuer, e.g. `http://keycloak:8080/auth/realms/sunbird-rc`. `OAUTH2_RESOURCES_0_URI` sets the same value (the Docker Compose and Helm setups use it); `OAUTH2_RESOURCES_1_URI` and so on (with `OAUTH2_RESOURCES_1_PROPERTIES_ROLES_PATH` etc.) add more issuers |
| `oauth2_resource_email_path`                                                                                                             | JWT path to email, e.g. `email`                                                                                               |
| `oauth2_resource_consent_path`                                                                                                           | JWT path to consent, e.g. `consent`                                                                                           |
| `oauth2_resource_roles_path`                                                                                                             | JWT path to roles, e.g. `realm_access.roles`                                                                                  |
| `oauth2_resource_entity_path`                                                                                                            | JWT path to entity, e.g. `entity`                                                                                             |
| `oauth2_resource_user_id_path`                                                                                                           | JWT path to user id, e.g. `sub`                                                                                               |
| `claims_enabled`                                                                                                                         | whether attestation is enabled; the registry defaults to `true`, the project's `docker-compose.yml` sets `false` unless `CLAIMS_ENABLED` is set |
| `claims_url`                                                                                                                             | claims service URL                                                                                                            |
| `did_enabled`                                                                                                                            | enable the DID service (required for signature v2)                                                                            |
| `did_health_check_url` / `did_generate_url` / `did_resolve_url`                                                                          | DID service endpoints                                                                                                         |
| `signature_enabled` | whether documents get signed; default `false` in both the registry and the project's `docker-compose.yml` |
| `signature_provider` | `dev.sunbirdrc.registry.service.impl.SignatureV1ServiceImpl` (Signature V1, legacy; the registry's default) or `...SignatureV2ServiceImpl` (Signature V2, the Credentials services; the project's `docker-compose.yml` default). V2 needs `did_enabled=true` |
| `signature_v2_credential_did_method`                                                                                                     | DID method for the credential's id                                                                                            |
| `signature_v2_issuer_did_method`                                                                                                         | DID method for the issuer DID                                                                                                 |
| `signature_v2_schema_author`                                                                                                             | credential schema author name                                                                                                 |
| `signature_v2_schema_author_did_method`                                                                                                  | DID method for the schema author                                                                                              |
| `signature_v2_health_check_url` / `_issue_url` / `_get_url` / `_delete_url` / `_verify_url` / `_verify_any_url` | SignatureV2 service endpoints (`_revocation_list_url` is also read, but unused in v2.2.0) |
| `signature_v2_schema_health_check_url` / `_create_url` / `_update_url` / `_search_by_tags_url` | SignatureV2 credential-schema endpoints (`_get_by_id_and_version_url` is also read, but unused in v2.2.0) |
| `sign_url` / `sign_health_check_url`                                                                                                     | certificate signer endpoints                                                                                                  |
| `certificate_enabled`                                                                                                                    | whether certificates are generated; the registry defaults to `true`, the project's `docker-compose.yml` sets `false` unless `CERTIFICATE_ENABLED` is set |
| `pdf_url`                                                                                                                                | URL to fetch the certificate from the certificate API service                                                                 |
| `template_base_url`                                                                                                                      | endpoint for default templates stored in Sunbird RC                                                                           |
| `filestorage_enabled` | default `false`: whether documents are stored. In the project's `docker-compose.yml` it is set from `FILESSTORAGE_ENABLED` (spelled with a double S), so `FILESTORAGE_ENABLED` has no effect there |
| `filestorage_connection_url` / `_access_key` / `_secret_key` / `_bucket_key`                                                             | Minio connection details                                                                                                      |
| `registry_base_apis_enable`                                                                                                              | enables the legacy `/add` `/update` APIs for backward compatibility                                                           |
| `logging.level.root`                                                                                                                     | log level: `INFO` (default), `DEBUG`, `WARN`, `ERROR`                                                                        |
| `enable_external_templates`                                                                                                              | boolean: allow certificate PDFs via external templates                                                                       |
| `authentication_enabled` | enable authentication system-wide; the registry defaults to `true`, the project's `docker-compose.yml` sets `false` unless `AUTHENTICATION_ENABLED` is set. With it off, every role and ownership check is skipped: anyone who can reach the registry can read and change any record, including schemas |
| `kafka_bootstrap_address`                                                                                                                | Kafka connection URL                                                                                                          |
| `webhook_enabled`                                                                                                                        | enable webhooks (requires `async_enabled`)                                                                                    |
| `webhook_url` | URL the registry POSTs the result of an asynchronous create to, when the request has no `callback` parameter |
| `redis_host` / `redis_port`                                                                                                              | Redis connection                                                                                                              |
| `manager_type`                                                                                                                           | `DefinitionsManager` (single instance) or `DistributedDefinitionsManager`                                                     |
| `service_retry_maxAttempts` / `service_retry_backoff_delay`                                                                              | retry attempts and backoff interval (ms) when reaching a dependent service                                                    |
| `event_enabled`                                                                                                                          | emit events on ADD/UPDATE/DELETE/READ                                                                                         |
| `event_topic`                                                                                                                            | Kafka topic events are emitted to                                                                                             |
| `encryption_enabled`                                                                                                                     | default `false`: encrypt private fields at storage (requires an external encryption service)                                 |
| `encryption_health_check_url` / `encryption_uri` / `encryption_batch_uri` / `decryption_uri` / `decryption_batch_uri`                    | encryption service endpoints                                                                                                  |
| `encryption_tenant_id`                                                                                                                   | tenant id for encryption                                                                                                      |
| `idgen_enabled`                                                                                                                          | enable/disable ID generation                                                                                                  |
| `idgen_tenant_id`                                                                                                                        | tenant id for ID generation                                                                                                   |
| `idgen_health_check_url` / `idgen_generate_url` / `idgen_id_format_url`                                                                  | ID-gen service endpoints                                                                                                      |
| `swagger_enabled`                                                                                                                        | default `true`: enable/disable Swagger                                                                                       |
| `swagger_title` / `swagger_description` / `swagger_version`                                                                              | custom Swagger metadata                                                                                                       |
| `oid4vc_enabled`                                                                                                                         | default `false`: after issuing a credential, ask `oid4vc-service` to create an OpenID4VCI wallet offer (asynchronous; a failure never blocks issuance). Added in v2.1.0; the offer is only logged, not returned or stored, so holders can't use it |
| `oid4vc_offer_url`                                                                                                                       | offer endpoint of `oid4vc-service`, default `http://localhost:3400/oid4vc/offer` (in Docker Compose use `http://oid4vc-service:3400/oid4vc/offer`) |

### More Registry settings

The registry also reads these settings (from `application.yml`). Defaults are the registry's own; `docker-compose.yml` may set different values.

#### Server and requests

| Variable | Default | Description |
| --- | --- | --- |
| `server_port` | `8081` | Port the registry listens on inside its container |
| `max_file_size` / `max_request_size` | `5MB` | Largest file, and largest multipart request, the registry accepts |
| `cors_allowedOrigin` | `*` | Origins allowed to call the registry. Set specific origins in production |
| `perf_monitoring_enabled` | `false` | Turns on performance instrumentation |

#### Records

| Variable | Default | Description |
| --- | --- | --- |
| `hard_delete_enabled` | `false` | `true` removes a record from the database on delete; `false` marks it deleted |
| `expand_reference` | `false` | Expands referenced records inline when a record is read |
| `remove_non_public_fields_for_native_search` | `true` | Native search returns only public fields |
| `invite_required_validation_enabled` | `true` | When `true`, an invite skips required-field validation (despite the name) |
| `invite_signature_enabled` | `true` | When `true`, an invited record is not signed (despite the name) |
| `create_attestation_access_entities` | `User` | Entity types allowed to create attestation policies |
| `frame_file` | `frame.json` | JSON-LD frame file, used with `registry_context_base` to shape records |
| `registry_context_base` / `registry_system_base` | `http://localhost:8081/` and `http://localhost:8081/sunbirdrc/` | Base URLs used for record context and audit records |
| `registry_schema_url` | `http://localhost:8081/_schemas/` | URL the schemas are served from |
| `template_folder_path` | `public/_schemas/templates/` | Folder of certificate templates |
| `event_providerName` | `dev.sunbirdrc.registry.service.impl.KafkaEventService` | Where events go: `KafkaEventService` or `FileEventService` (see [Metrics](/registry/configure/metrics)) |
| `audit_vc_enabled` | `false` | Signs audit records as credentials, when signing is on |
| `encryption_method` | `Normal` | Encryption type sent to the encryption service |

#### Database

| Variable | Default | Description |
| --- | --- | --- |
| `database_uuidPropertyName` | `osid` | Name of the record id property. Don't change it once records exist |
| `database_shardProperty` | `none` | Property used to pick a shard; `none` for no sharding |
| `cassandra_host` / `cassandra_keyspace` | `localhost` / `registry_db` | Cassandra connection, when `database_provider=CASSANDRA` (experimental) |

#### Elasticsearch

| Variable | Default | Description |
| --- | --- | --- |
| `elastic_search_enabled` | `false` | Has no effect; Elasticsearch is turned on by setting `search_providerName` to `dev.sunbirdrc.registry.service.ElasticSearchService` |
| `elastic_search_scheme` | `http` | Scheme for the Elasticsearch connection |
| `elastic_search_auth_enabled` / `elastic_search_username` / `elastic_search_password` | `false` / `elastic` / no default | Elasticsearch authentication |
| `elastic_search_add_shard_prefix` | `true` | Prefixes record ids in Elasticsearch with the shard label |

#### File storage

| Variable | Default | Description |
| --- | --- | --- |
| `filestorage_access_key` / `filestorage_secret_key` | `XXXXX` | MinIO or S3 credentials |
| `filestorage_bucket_key` | `dummy` | Bucket name |

#### Signing (V1 and V2)

| Variable | Default | Description |
| --- | --- | --- |
| `keys_url` / `domain_url` | `http://localhost:8013/keys/` / `https://w3id.org/security/v1/` | Signature V1 key and domain URLs |
| `signature_v2_issue_url` / `signature_v2_get_url` / `signature_v2_delete_url` / `signature_v2_verify_url` / `signature_v2_verify_any_url` / `signature_v2_revocation_list_url` | `http://localhost:3000/credentials/...` | Credentials service endpoints used by Signature V2 |
| `signature_v2_schema_create_url` / `signature_v2_schema_update_url` / `signature_v2_schema_get_by_id_and_version_url` / `signature_v2_schema_search_by_tags_url` | `http://localhost:3333/credential-schema...` | Credential schema service endpoints used by Signature V2 |

::: info
These settings are in `application.yml` but have no effect in v2.2.0:

* `registry_rootentity_type`: nothing in the registry code reads it.
* `elastic_search_enabled`: nothing reads it; `search_providerName` selects Elasticsearch.
* `search_attestation_db`: it is mapped to `registry.attestationPolicy.search_enabled`, but the code reads `attestationPolicy.search_enabled`.
* `view_template_decrypt_private_fields` in `application.yml`: it is mapped to a top-level key of that name, but the code reads `view_template.decrypt_private_fields`. As an environment variable, though, it works: Spring matches it to that property.
* `sunbird_sso_client_id` and `keycloack_user_email_actions` (spelled `keycloack`): they feed a `keycloak.*` block that nothing reads. Use `identity_user_actions` for email actions.
* `authentication_url`, `authentication_realm`, `authentication_publickey`: only commented-out code uses them. Tokens are checked against `oauth2_resource_uri`.
* `cassandra_db_cache_size`, `cassandra_db_cache_clean_wait`, `cassandr_index_storage`, `cassandra_index_hostname`: the Cassandra provider doesn't read them.
* `signature_v2_revocation_list_url`, `signature_v2_schema_get_by_id_and_version_url`: read, but the code that uses them is never called.
:::

## Claims Service

Listens on port 8082 and has no authentication of its own.

| Property | Description |
| --- | --- |
| `sunbirdrc_url` | URL (host + port) the claims service uses to reach the registry |
| `connectionInfo_uri` / `connectionInfo_username` / `connectionInfo_password` | PostgreSQL connection for the claims tables (same names as the registry's) |
| `uuid_property_name` | record id property, default `osid`; must match the registry's `database_uuidPropertyName`. Set it with the v2.2.0 image, which has no default and stops at startup (`Could not resolve placeholder 'uuid-property-name'`) |

## Certificate Api Service

_Its code isn't in `sunbird-rc-core` {{version:registry}} (the image is from an earlier release), so these settings couldn't be checked against the code._

| Property                 | Description                                                                               |
| ------------------------ | ----------------------------------------------------------------------------------------- |
| `QR_TYPE`                | `W3C-VC`, `URL-W3C-VC` (VC sent as a URL), or `URL` (QR contains only entity name + osid) |
| `CERTIFICATE_DOMAIN_URL` | base URL used when `QR_TYPE` is `URL`                                                     |

## Certificate Signer Service

_Its code isn't in `sunbird-rc-core` {{version:registry}} (the image is from an earlier release), so these settings couldn't be checked against the code._

| Property             | Description                                               |
| -------------------- | --------------------------------------------------------- |
| `CACHE_CONTEXT_URLS` | context URLs to pre-cache, avoiding runtime network calls |
| `CONFIG_BASE_PATH`   | path to the `config.json` holding the signing keys        |

## Notification Service

| Property                  | Description                                  |
| ------------------------- | -------------------------------------------- |
| `KAFKA_BOOTSTRAP_SERVERS` | Kafka bootstrap servers (`host:port`)        |
| `KAFKA_ENABLED`           | default `true`: consume the `notify` topic   |
| `SMS_URL`                 | SMS API URL, default `https://api.msg91.com/api/v2/sendsms` |
| `SMS_AUTH_KEY`            | authorization key for the SMS API            |
| `ENABLE_SMS`              | enable sending SMS                           |
| `ENABLE_EMAIL`            | enable sending email                         |
| `SENDER_EMAIL` / `SENDER_PASSWORD` | the account email is sent from      |
| `TRACK_NOTIFICATIONS`     | track sent notifications for later retrieval |

Email is sent through Gmail's SMTP server (`smtp.gmail.com:587`), which can't be changed by configuration. The SMS request body is the notification template's output, sent as JSON to `SMS_URL`, so write the template in your SMS provider's format.

## Metrics Service

| Property | Default | Description |
| --- | --- | --- |
| `CLICK_HOUSE_URL` | `clickhouse:9000` | ClickHouse host + port |
| `CLICKHOUSE_DATABASE` | `default` | database name events are stored in |
| `KAFKA_BOOTSTRAP_SERVERS` | `localhost:9094` | Kafka host + port |
| `KAFKA_METRICS_TOPIC` | `metrics` | topic to consume. The registry's `event_topic` defaults to `events`, so set one to match the other |
| `DATABASE_PROVIDER_NAME` | `clickhouse` | the only supported value |
| `REDIS_URL` | `redis:6379` | Redis host |
| `CRON_ENABLE` | `true` | run the aggregation cron job |
| `SCHEDULE_INTERVAL` | `7` | days between cron runs |
| `SCHEDULE_TIME` | `00:00` | time (GMT) to run the cron job |

## Bulk Issuance Service

_Its code isn't in `sunbird-rc-core` {{version:registry}} (the image is from an earlier release), so these settings couldn't be checked against the code._

| Property                                                                                    | Description         |
| ------------------------------------------------------------------------------------------- | ------------------- |
| `REGISTRY_BASE_URL`                                                                         | registry host       |
| `DATABASE_HOST` / `DATABASE_PORT` / `DATABASE_USER` / `DATABASE_PASSWORD` / `DATABASE_NAME` | database connection |
| `KEYCLOAK_PUBLIC_KEY` / `KEYCLOAK_URL` / `KEYCLOAK_REALM`                                   | Keycloak connection |

## DigiLocker Certificate API

_Its code isn't in `sunbird-rc-core` {{version:registry}} (the image is from an earlier release), so these settings couldn't be checked against the code._

| Property | Description |
| --- | --- |
| `DIGILOCKER_HMAC_AUTHKEY` | random string used to verify the request HMAC; this is DigiLocker's API key |
| `DIGILOCKER_AUTH_KEYNAME` | header name to read the HMAC from (default `x-digilocker-hmac`) |
| `DIGILOCKER_DOC_ID_PREFIX` | document prefix sent in the response, mapping to the correct DigiLocker document (varies per issuer) |
| `KEYCLOAK_TOKEN_URL` | Keycloak connection URL |
| `KEYCLOAK_CLIENT_SECRET` | secret for the admin client |
| `KEYCLOAK_CLIENT_ID` | admin client id |
| `REGISTRY_URL` | registry URL |

## Encryption Service

Enable on the registry with `encryption_enabled=true` (in sunbird-rc-core's `docker-compose.yml`, `ENCRYPTION_ENABLED=true` in `.env`). The docs' Docker Compose setup doesn't include this service.

| Property                                      | Description                                                     |
| --------------------------------------------- | --------------------------------------------------------------- |
| `server.port`                                 | port to run on                                                  |
| `server.servlet.context-path`                 | context path                                                    |
| `spring.datasource.url` / `spring.flyway.url` | DB connection, e.g. `jdbc:postgresql://localhost:5432/yourdb`   |
| `spring.flyway.baseline-on-migrate`           | boolean: handle migration versioning                           |
| `egov.mdms.provider`                          | default `org.egov.enc.masterdata.provider.DBMasterDataProvider` |

## ID Gen Service

Enable on the registry with `idgen_enabled=true` (in sunbird-rc-core's `docker-compose.yml`, `IDGEN_ENABLED=true` in `.env`); the docs' Docker Compose setup doesn't include this service. Also see `uniqueIdentifierFields` in [Schema Configuration](/registry/schemas/schema-configuration).

| Property                            | Description                                                    |
| ----------------------------------- | -------------------------------------------------------------- |
| `spring.datasource.url`             | DB connection                                                  |
| `spring.flyway.baseline-on-migrate` | boolean: migration versioning                                 |
| `idformat.from.mdms`                | boolean, default `true`: fetch id formats from eGov MDMS. Set `false` to keep formats in the database |
| `autocreate.new.seq`                | boolean: create a database sequence for a new format          |
| `egov.mdms.provider`                | default `org.egov.id.masterdata.provider.WebServiceMasterDataProvider`; sunbird-rc-core's Compose file sets `org.egov.id.masterdata.provider.DBMasterDataProvider` with `idformat.from.mdms=false` and `autocreate.new.seq=true` |
