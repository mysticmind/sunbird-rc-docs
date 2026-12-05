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


## Registry (core)

Always needed. It generates REST APIs from your schemas, applies the schema's authentication and authorization rules, manages entities and workflows (synchronously, or asynchronously through Kafka), and serves discovery search over public data. It stores data in PostgreSQL; providers for other databases are experimental (see [What databases can be used for Registry?](/help/faqs#what-databases-can-be-used-for-registry)).

## Supporting services

| Service | What it does | When you need it |
| --- | --- | --- |
| **Claim ms** | Handles the claims of an [attestation](/help/terminology#attestation) | Attestation or workflows |
| **Notification ms** | Sends SMS and email: the Registry's invites, Keycloak's OTPs; extensible with plugins | Invites or OTPs |
| **Metrics service** | Reads the Registry's events from Kafka into ClickHouse; serves counts per entity type and operation, and weekly aggregates (see [Metrics](/registry/configure/metrics)) | Registry analytics |
| **Encryption** | Encrypts a schema's private fields in the database; only it can decrypt them | Encrypted private fields |
| **ID Gen** | Generates formatted ids for schema fields, from the schema's configuration | Formatted ids |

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
