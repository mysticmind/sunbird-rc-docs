---
title: "Setup Backend"
---

# Setup Backend

[Sunbird RC on GitHub](https://github.com/Sunbird-RC) · [Registry with Docker Compose](/registry/install/docker-compose)

| What                        | Where                                                                                                                                                                                              |
| --------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Backend repos               | [github.com/Sunbird-RC](https://github.com/Sunbird-RC)                                                                                                                                             |
| Deployment | [Registry with Docker Compose](/registry/install/docker-compose), for development and production |
| Schemas | Your own: in `schemas/` for the [Docker Compose setup](/registry/install/docker-compose); in `java/registry/src/main/resources/public/_schemas` when running from source (create the folder; see [Create your own schemas](/registry/schemas/creating-your-own-schemas)) |

::: info
sunbird-rc-core's own `docker-compose.yml` mounts `java/registry/src/main/resources/public/_schemas` by default (`SCHEMA_DIR`), but that folder isn't in the repository, so without `SCHEMA_DIR` it starts with no schemas.
:::

