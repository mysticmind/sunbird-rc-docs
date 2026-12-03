---
title: "Setup Backend"
---

# Setup Backend

[Sunbird RC on GitHub](https://github.com/Sunbird-RC) [Deployment files](https://github.com/Sunbird-RC/devops/tree/main/deploy-as-code/helm)

| What                        | Where                                                                                                                                                                                              |
| --------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Backend repos               | [github.com/Sunbird-RC](https://github.com/Sunbird-RC)                                                                                                                                             |
| Kubernetes deployment files | [`Sunbird-RC/devops`](https://github.com/Sunbird-RC/devops/tree/main/deploy-as-code/helm), with the [README here](https://github.com/Sunbird-RC/devops/blob/main/deploy-as-code/helm/v1/README.md) |
| Schemas | Your own, in `java/registry/src/main/resources/public/_schemas` (the repository doesn't include the folder; see [Create your own schemas](/registry/schemas/creating-your-own-schemas)) |

::: info
The `_schemas` directory doesn't show up in a GitHub file browse (git doesn't track empty directories) but it's the live default `SCHEMA_DIR` mount point in `docker-compose.yml`. You're expected to populate it yourself.
:::

