---
title: "Installation"
---

# Installation

Choose a **quick start** to try Sunbird RC on your machine, or a **production** path to deploy on Kubernetes. Not sure which component you need? See [Getting started](/use/getting-started).

## Quick start

|  |  |  |
| --- | --- | --- |
| **Registry CLI** | Registry · Guided local setup, no YAML to edit. | [Registry CLI](/registry/install/registry-cli) |
| **Docker Compose setup** | Registry, or Registry + Credentials · Full control over services and environment. | [Docker Compose Setup](/registry/install/docker-compose) |
| **Credentialling Services** | Credentials · Identity, Credential Schema and Credentials, with the optional OID4VC service (Development and Docker variants). | [Credentialling Services setup (Dev / Docker / Helm)](/credentials/install/services-setup) |

## Production

|  |  |  |
| --- | --- | --- |
| **Helm setup** | Registry · Deployment on Kubernetes, from the `devops` repo. | [Helm Setup](/registry/install/helm) |
| **Credentialling Services: Helm** | Credentials · See the Helm tab of the Credentialling Services setup. The Helm charts don't include the OID4VC service yet. | [Credentialling Services setup (Dev / Docker / Helm)](/credentials/install/services-setup) |

::: warning
The production deployment guides are being reviewed for v2.1.0. Check with the community on [GitHub Discussions](https://github.com/orgs/Sunbird-RC/discussions) before deploying to production.
:::

