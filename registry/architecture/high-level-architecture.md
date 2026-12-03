---
title: "High-Level architecture"
description: "The microservices that make up the Sunbird RC registry, and what each one does."
---

# High-Level architecture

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
    end

    Keycloak <--> Registry
    Registry <--> Claims
    Registry <--> IDGen
    Registry <--> Encryption
    Registry --> Notification
    Registry --> Metrics
    Registry <--> Elastic
    Registry <--> Kafka
    Registry <--> Database
    Metrics --> Datastore

    classDef core fill:#dbe8f6,stroke:#4a7bab,color:#1d1d1f
    classDef aux fill:#ebe0f5,stroke:#8a63b0,color:#1d1d1f
    classDef scale fill:#d9f2d9,stroke:#3f8f3f,color:#1d1d1f
    classDef db fill:#fbeaa5,stroke:#b8962e,color:#1d1d1f
    class Registry core
    class Keycloak,Claims,IDGen,Encryption,Notification,Metrics aux
    class Elastic,Kafka scale
    class Database,Datastore db
```

<DiagramKey keys="core: Core services, aux: Auxiliary services, scale: Scalability, db: Data stores" />

The microservices built as part of Sunbird RC, and their purpose, are explained below.

## At a glance

| Service | When you need it |
| --- | --- |
| **Registry (core)** | Always (the core service) |
| **Claim ms** | If attestation or workflows are required |
| **Notification ms** | To send SMS or email (invites, OTPs) |
| **Metrics service + ClickHouse** | To capture and query registry events |
| **DB** | Always (the main data store) |
| **Elasticsearch** | To enable discovery of public data |
| **Keycloak** | For authentication and authorization (replaceable) |
| **Kafka** | For asynchronous entity creation under high load |
| **Encryption** | To store private fields encrypted |
| **ID Gen** | To generate formatted IDs for schema fields |

::: info
When the registry signs credentials with Signature V2, it also relies on the Credentials services (identity, credential schema and credentials, backed by Vault). From v2.1.0 it can optionally call `oid4vc-service` to create wallet offers (`oid4vc_enabled`). See the [Credentials high-level architecture](/credentials/architecture/high-level-architecture).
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

Handles all the events emitted by the registry through Kafka and stores them in ClickHouse, though the service can also connect to other databases. It exposes an API that returns all the emitted events.

### Encryption

Stores private fields configured in a schema in encrypted form in the database; they can only be decrypted by the encryption service. Enable it through the appropriate environment variables.

### ID Gen

Generates IDs in a given format for any fields in the schema. Provide the format configuration in the schema configuration, and enable the service through environment variables.

## Infrastructure

### DB

The registry requires a main database to store all data. Any of the database providers listed under [Registry (core)](#registry-core) can be used.

### ClickHouse

An open-source database used to store all the events emitted by the registry.

### Elasticsearch

Stores all public data and enables its discovery.

### Keycloak

Enables authentication and authorization of users on the APIs. It can be replaced by any OpenID Connect identity provider and OAuth2-compliant resource server.

### Kafka

Required to create entities asynchronously. If the system needs to handle high load and high availability, entity creation (with credential generation) can be processed asynchronously using Kafka.

## Clients and user interface

Applications reach the Registry through its REST APIs: a mobile app, or a web portal built from the Sunbird RC Core UI (Angular), with your own overrides, a Keycloak sign-in theme and custom pages.

```mermaid
block-beta
    columns 5
    Mobile["Mobile app"]
    block:Web:4
        columns 4
        WebTitle["Web portal"]:4
        CoreUI["Sunbird RC Core UI"] Overrides["UI overrides"] Keycloak["Keycloak theme"] CustomUI["Custom UI"]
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

## Video walkthrough

::: warning
This video was recorded on Dec 22 for **v0.0.13**, so some details may differ from the current release.
:::

<YouTube id="mZjYgdxu0gU" title="Video recorded on Dec 22. The video is recorded for v0.0.13" />

*Video recorded on Dec 22. The video is recorded for v0.0.13*

