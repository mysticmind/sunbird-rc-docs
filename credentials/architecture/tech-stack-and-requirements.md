---
title: "Tech Stack and Requirements"
description: "Software versions needed to run Sunbird RC credentialling services."
---

# Tech Stack and Requirements

Software versions needed to run Sunbird RC credentialling services.

## Architecture diagram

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

## Tech stack

| Software / language | Recommended | Minimum version |
| --- | --- | --- |
| Node.js | 20.20.2 | 20.11.0 |
| Linux | 24.04 LTS | 22.04 LTS |
| Docker | 29.8.1 | 25.0.0 |
| PostgreSQL | 18.6 | 14 |
| nginx | 1.30.4 | 1.30.0 |
| Kubernetes | 1.36.4 | 1.35.0 |
| Helm | 4.2.3 | 4.0.0 |
| Docker Compose | 5.5.1 | 2.0.0 |
| HashiCorp Vault | 1.13.3 | 1.13.3 |
| Redis (optional, OID4VC session store) | `redis:latest` (as in core Compose) | n/a |

The published service images (v2.1.0) are built on `node:20.11.0-alpine3.18`, and the Docker Compose files pin Vault to `vault:1.13.3`. The devops credentialling Compose file ships `postgres:12.1-alpine`, which is below the PostgreSQL minimum above; use a supported PostgreSQL version in production.

