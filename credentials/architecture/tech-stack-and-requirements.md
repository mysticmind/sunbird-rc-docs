---
title: "Requirements"
description: "Software versions needed to run Sunbird RC credentialling services."
---

# Requirements

Software versions needed to run Sunbird RC credentialling services.

## Tech stack

| Software / language | Recommended | Minimum version |
| --- | --- | --- |
| Node.js | 20.20.2 | 20.11.0 |
| Linux | 24.04 LTS | 22.04 LTS |
| Docker | 29.8.1 | 25.0.0 |
| PostgreSQL | 18.6 | 14 |
| nginx | 1.30.4 | 1.30.0 |
| Docker Compose | 5.5.1 | 2.0.0 |
| Kubernetes (with Helm) | 1.33 | 1.30 |
| Helm | 4.x | 3.14 |
| HashiCorp Vault | 1.13.3 | 1.13.3 |
| Redis (optional, OID4VC session store) | `redis:latest` (as in core Compose) | n/a |

The service images are built on `node:20.11.0-alpine3.18`. The [Docker Compose setup](/credentials/install/services-setup) runs `postgres:16` and `hashicorp/vault:1.13.3`; for production, see its [Production](/credentials/install/services-setup#production) section and the [typical production requirements](/registry/architecture/infrastructure-requirements#typical-production-requirements), which include the Credentials services.

