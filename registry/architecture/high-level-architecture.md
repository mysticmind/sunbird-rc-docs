---
title: "Registry architecture"
description: "The microservices that make up the Sunbird RC registry, and what each one does."
---

# Registry architecture

The microservices that make up the Sunbird RC registry, and what each one does.

```mermaid
flowchart LR
    Keycloak["OIDC auth / OAuth2 authz<br/>(Keycloak)"]
    subgraph Core["Core services"]
        Registry[Core registry]
    end
    subgraph Aux["Auxiliary services"]
        Claims[Claims service]
        IDGen[ID Gen service]
        Encryption[Encryption service]
        Notification[Notification service]
        Metrics[Metrics service]
    end
    subgraph Scale["Scalability"]
        Elastic[Elasticsearch]
        Kafka[Kafka]
    end
    subgraph Stores["Data stores"]
        Database[(Database)]
        Datastore[("Events datastore<br/>(ClickHouse)")]
        Files[("File storage<br/>(MinIO or S3)")]
        Redis[(Redis)]
    end

    Keycloak <--> Registry
    Registry <--> Claims
    Registry <--> IDGen
    Registry <--> Encryption
    Registry --> Notification
    Registry <--> Elastic
    Registry <--> Kafka
    Registry -.->|events, through Kafka| Metrics
    Registry <--> Redis
    Registry <--> Database
    Registry <--> Files
    Metrics --> Datastore

    classDef core fill:#dbe8f6,stroke:#4a7bab,color:#1d1d1f
    classDef aux fill:#ebe0f5,stroke:#8a63b0,color:#1d1d1f
    classDef scale fill:#d9f2d9,stroke:#3f8f3f,color:#1d1d1f
    classDef db fill:#fbeaa5,stroke:#b8962e,color:#1d1d1f
    class Registry core
    class Keycloak,Claims,IDGen,Encryption,Notification,Metrics aux
    class Elastic,Kafka scale
    class Database,Datastore,Files,Redis db
```

<DiagramKey keys="core: Core services, aux: Auxiliary services, scale: Scalability, db: Data stores" />

The microservices built as part of Sunbird RC, and their purpose, are explained below.

## At a glance

| Service | When you need it |
| --- | --- |
| **Registry (core)** | Always (the core service) |
| **Claim ms** | If [attestation](/help/terminology#attestation) or workflows are required |
| **Notification ms** | To send SMS or email (invites, OTPs) |
| **Metrics service + ClickHouse** | To capture and query registry events |
| **DB** | Always (the main data store) |
| **Elasticsearch** | To enable discovery of public data |
| **[Keycloak](/help/terminology#keycloak)** | For authentication and authorization (replaceable) |
| **Kafka** | For asynchronous entity creation under high load |
| **Redis** | To run more than one Registry replica (`manager_type=DistributedDefinitionsManager`), and for the Metrics service |
| **File storage** | To store files attached to records (MinIO or S3, `filestorage_enabled`) |
| **Encryption** | To store private fields encrypted |
| **ID Gen** | To generate formatted IDs for schema fields |

::: info
When the registry signs credentials with [Signature V2](/help/terminology#signature-v1-and-v2), it also relies on the Credentials services (identity, [credential schema](/help/terminology#credential-schema) and credentials, backed by [Vault](/help/terminology#vault)). From v2.1.0 it can optionally call `oid4vc-service` to create [wallet](/help/terminology#wallet) offers (`oid4vc_enabled`). See the [Credentials high-level architecture](/credentials/architecture/high-level-architecture).
:::

## Core service

### Registry (core)

The core service that enables the major functionality of Sunbird RC. It exposes APIs to configure schemas and manage entities and workflows, and can create entities synchronously or asynchronously. The registry stores its data in PostgreSQL. Providers for other databases (SQL Server, Neo4j, OrientDB, Cassandra) exist in the code but are experimental; see [What databases can be used for Registry?](/help/faqs#what-databases-can-be-used-for-registry)

The registry dynamically generates REST APIs for the schemas you create, and applies authentication and authorization to those APIs based on the schema configuration. It also provides a discovery API for searching the public data of a particular schema.

::: info
By default the registry searches its own database (`NativeSearchService`). Configure Elasticsearch (`search_providerName=dev.sunbirdrc.registry.service.ElasticSearchService`) to serve discovery from a separate search index.
:::

## Supporting services

### Claim ms

Needs to be enabled if attestation or workflows are required. This service handles all the claims of an attestation.

### Notification ms

Sends SMS or emails to users. The registry uses it to send invite notifications, and Keycloak uses it to send OTP messages. It can be configured with third-party plugins to send notifications.

### Metrics service

Handles all the events emitted by the registry through Kafka and stores them in ClickHouse. It exposes an API with the counts per entity type and operation, and weekly aggregates (see [Metrics](/registry/configure/metrics)).

### Encryption

Stores private fields configured in a schema in encrypted form in the database; they can only be decrypted by the encryption service. Enable it through the appropriate environment variables.

### ID Gen

Generates IDs in a given format for any fields in the schema. Provide the format configuration in the schema configuration, and enable the service through environment variables.

## Infrastructure

### DB

The registry requires PostgreSQL to store all data. Other providers exist in the code but are experimental; see [Registry (core)](#registry-core).

### ClickHouse

An open-source database used to store all the events emitted by the registry.

### Elasticsearch

Stores all public data and enables its discovery.

### Keycloak

Enables authentication and authorization of users on the APIs. Any OpenID Connect provider can issue the tokens the registry checks. Creating record owners' accounts is supported with Keycloak; the other identity providers are experimental (see [Generic IAM](/registry/identity/identity-providers)).

### Kafka

Required to create entities asynchronously. If the system needs to handle high load and high availability, entity creation (with credential generation) can be processed asynchronously using Kafka. The Metrics service reads the registry's events from it.

### Redis

Shares schema definitions between Registry replicas when `manager_type` is `DistributedDefinitionsManager`, so a schema added on one is seen by the others (see [Environment variables](/registry/configure/environment-variables)). The Metrics service also uses it to run its scheduled aggregation on one instance only.

### File storage

Stores files attached to records, in MinIO or any S3-compatible store, when `filestorage_enabled` is `true` (see the [File storage API](/registry/api-reference/file-storage-api)).

## Clients and user interface

Applications reach the Registry through its REST APIs: a mobile app, or your own web portal with a Keycloak sign-in theme and custom pages. The Angular sample UI, [sunbird-rc-ui](/registry/develop/frontend), is not maintained but can serve as a reference.

```mermaid
block-beta
    columns 5
    Mobile["Mobile app"]
    block:Web:4
        columns 4
        WebTitle["Web portal"]:4
        CoreUI["Sample UI (reference)"] Overrides["UI overrides"] Keycloak["Keycloak theme"] CustomUI["Custom UI"]
    end
    API["REST APIs"]:5
    RC["Sunbird RC"]:5
    classDef title fill:none,stroke:none,font-weight:bold
    classDef box fill:#dbe8f6,stroke:#4a7bab,color:#1d1d1f
    classDef api fill:#fcd9d9,stroke:#c0504d,color:#1d1d1f,font-weight:bold
    classDef rc fill:#d9f2d9,stroke:#3f8f3f,color:#1d1d1f,font-weight:bold
    class WebTitle title
    class Mobile,CoreUI,Overrides,Keycloak,CustomUI box
    class API api
    class RC rc
```
