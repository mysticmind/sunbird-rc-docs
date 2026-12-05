---
title: "Registry architecture"
description: "The microservices that make up the Sunbird RC registry, and what each one does."
---

# Registry architecture

The services that make up the Registry, and what each one does.

```mermaid
flowchart LR
    subgraph Core["Core"]
        Registry[Registry]
    end
    subgraph Support["Supporting services"]
        Claims[Claims service]
        Notification[Notification service]
        Metrics[Metrics service]
        Encryption[Encryption service]
        IDGen[ID Gen service]
    end
    subgraph Infra["Infrastructure"]
        Keycloak[Keycloak]
        Elastic[Elasticsearch]
        Kafka[Kafka]
    end
    subgraph Stores["Data stores"]
        Database[(PostgreSQL)]
        Datastore[(ClickHouse)]
        Redis[(Redis)]
        Files[("File storage<br/>(MinIO or S3)")]
    end

    Keycloak <--> Registry
    Keycloak -.->|OTPs| Notification
    Registry <--> Claims
    Registry --> Notification
    Registry <--> Encryption
    Registry <--> IDGen
    Registry <--> Elastic
    Registry <--> Kafka
    Kafka -.->|events| Metrics
    Registry <--> Database
    Registry <--> Redis
    Registry <--> Files
    Metrics --> Datastore

    classDef core fill:#dbe8f6,stroke:#4a7bab,color:#1d1d1f
    classDef aux fill:#ebe0f5,stroke:#8a63b0,color:#1d1d1f
    classDef scale fill:#d9f2d9,stroke:#3f8f3f,color:#1d1d1f
    classDef db fill:#fbeaa5,stroke:#b8962e,color:#1d1d1f
    class Registry core
    class Claims,Notification,Metrics,Encryption,IDGen aux
    class Keycloak,Elastic,Kafka scale
    class Database,Datastore,Redis,Files db
```

<DiagramKey keys="core: Core, aux: Supporting services, scale: Infrastructure, db: Data stores" />

## Registry (core)

Always needed. It generates REST APIs from your schemas, applies the schema's authentication and authorization rules, manages entities and workflows (synchronously, or asynchronously through Kafka), and serves discovery search over public data. It stores data in PostgreSQL; providers for other databases are experimental (see [What databases can be used for Registry?](/help/faqs#what-databases-can-be-used-for-registry)).

## Supporting services

| Service | What it does | When you need it |
| --- | --- | --- |
| **Claims service** | Handles the claims of an [attestation](/help/terminology#attestation) | Attestation or workflows |
| **Notification service** | Sends SMS and email: the Registry's invites, Keycloak's OTPs; extensible with plugins | Invites or OTPs |
| **Metrics service** | Reads the Registry's events from Kafka into ClickHouse; serves counts per entity type and operation, and weekly aggregates (see [Metrics](/registry/configure/metrics)) | Registry analytics |
| **Encryption service** | Encrypts a schema's private fields in the database; only it can decrypt them | Encrypted private fields |
| **ID Gen service** | Generates formatted ids for schema fields, from the schema's configuration | Formatted ids |

## Infrastructure

| Component | What it does | When you need it |
| --- | --- | --- |
| **PostgreSQL** | Stores all Registry data | Always |
| **[Keycloak](/help/terminology#keycloak)** | Authenticates users. Any OpenID Connect provider can issue the tokens; creating owners' accounts is supported with Keycloak only (see [Generic IAM](/registry/identity/identity-providers)) | Always (replaceable) |
| **Elasticsearch** | Serves discovery from a separate search index (`search_providerName=dev.sunbirdrc.registry.service.ElasticSearchService`); by default the Registry searches its own database | Large-scale discovery |
| **Kafka** | Queues entity creation (with credential generation), and carries events to the Metrics service | High load, or metrics |
| **ClickHouse** | Stores the Registry's events | With the Metrics service |
| **Redis** | Shares schemas between Registry replicas (`manager_type=DistributedDefinitionsManager`), and locks the Metrics service's scheduled jobs | More than one replica, or metrics |
| **File storage** | Stores files attached to records, in MinIO or any S3-compatible store (`filestorage_enabled`; see the [File storage API](/registry/api-reference/file-storage-api)) | File attachments |

::: info Signed credentials and wallets
With [Signature V2](/help/terminology#signature-v1-and-v2), the Registry signs credentials through the Credentials services (identity, [credential schema](/help/terminology#credential-schema) and credentials, with keys in [Vault](/help/terminology#vault)). From v2.1.0 it has a hook to have `oid4vc-service` create [wallet](/help/terminology#wallet) offers (`oid4vc_enabled`), but the offer is only logged, so holders can't use it. See the [Credentials architecture](/credentials/architecture/high-level-architecture).
:::

## Clients and user interface

Applications reach the Registry only through its REST APIs: a mobile app, your own web portal (with a Keycloak
sign-in theme), or other systems. The Angular [sample UI](/registry/develop/frontend) isn't maintained, but can serve
as a reference.

```mermaid
block-beta
    columns 3
    Mobile["Mobile app"] Web["Your web portal"] Systems["Other systems"]
    API["REST APIs"]:3
    RC["Registry"]:3
    classDef box fill:#dbe8f6,stroke:#4a7bab,color:#1d1d1f
    classDef api fill:#fcd9d9,stroke:#c0504d,color:#1d1d1f,font-weight:bold
    classDef rc fill:#d9f2d9,stroke:#3f8f3f,color:#1d1d1f,font-weight:bold
    class Mobile,Web,Systems box
    class API api
    class RC rc
```
