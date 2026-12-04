---
title: "Requirements"
description: "Software versions and infrastructure needed to run the Sunbird RC Registry, the Credentials services, or both."
---

# Requirements

Software versions and infrastructure needed to run Sunbird RC. Registry and Credentials can run on their own or together:
use the [Registry](#registry) table, the [Credentials](#credentials) table, or both.

## Registry

| Software / language | Recommended | Minimum version |
| --- | --- | --- |
| Java | 11 (Registry, Claims); the ID generation and encryption images run Java 8 | 11 |
| Go (building the notification and metrics services from source) | 1.25.0 | 1.25.0 |
| Node.js (Credentials services) | 20.11.0 | 20.11.0 |
| Linux | 24.04 LTS | 22.04 LTS |
| Docker | 29.8.1 | 25.0.0 |
| PostgreSQL | 16 | 14 |
| Redis (distributed schema cache, metrics) | Any current release | Any current release |
| Elasticsearch | 6.8.23 | 6.8.23 |
| HashiCorp Vault (Signature V2) | 1.13.3 | 1.13.3 |
| ClickHouse (metrics service) | 23.4.2.11 | 23.4.2.11 |
| Keycloak | 14.0.0 | 14.0.0 |
| MinIO (file storage) | Any current release | Any current release |
| Kafka (Confluent Platform images, with Zookeeper) | 7.6.1 (`sunbird-rc-core`'s main Compose file uses `latest`) | 7.6.1 |
| nginx | `sunbird-rc-nginx` image | `sunbird-rc-nginx` image |
| Docker Compose | 5.5.1 | 2.0.0 |
| Kubernetes (with Helm) | 1.33 | 1.30 |
| Helm | 4.x | 3.14 |

## Credentials

| Software / language | Recommended | Minimum version |
| --- | --- | --- |
| Node.js | 20.20.2 | 20.11.0 |
| Linux | 24.04 LTS | 22.04 LTS |
| Docker | 29.8.1 | 25.0.0 |
| PostgreSQL | 16 (as in the Docker Compose setup) | 14 |
| nginx | `sunbird-rc-nginx` image | `sunbird-rc-nginx` image |
| Docker Compose | 5.5.1 | 2.0.0 |
| Kubernetes (with Helm) | 1.33 | 1.30 |
| Helm | 4.x | 3.14 |
| HashiCorp Vault | 1.13.3 | 1.13.3 |
| Redis (optional: OID4VC sessions across several replicas) | any supported release | n/a |

The service images are built on `node:20.11.0-alpine3.18`. Redis is needed only to run more than one OID4VC service replica: set `SESSION_STORE=redis` and `REDIS_URL`, or `oid4vc.redisUrl` in the Helm chart; the Docker Compose setup keeps sessions in memory. The [Docker Compose setup](/credentials/install/docker-compose) runs `postgres:16` and `hashicorp/vault:1.13.3`; for production, see its [Production](/credentials/install/docker-compose#production) section and the [typical production requirements](#typical-production-requirements), which include the Credentials services.

## Typical production requirements

Sunbird RC runs with Docker Compose on one server ([Registry with Docker Compose](/registry/install/docker-compose#production)) or on Kubernetes with Helm across several nodes ([Kubernetes (Helm)](/use/kubernetes)).

| Component | Nodes | Specification |
| --- | --- | --- |
| UI (backed by CDN) | 1 (small) | 2 core, 4 GB RAM minimum |
| Docker host (Registry, Keycloak, Credentials services) | 1 | 4 core, 8 GB RAM, 200 GB storage |
| PostgreSQL | 2 | 4 core, 8 GB RAM, 500 GB storage |
| Elasticsearch (if needed) | 1 | 4 core, 8 GB RAM, 200 GB storage |
| Load balancer | n/a | Based on cloud provider |
