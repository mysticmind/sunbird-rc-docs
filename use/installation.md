---
title: "Installation"
---

# Installation

Choose a **development** setup to run Sunbird RC on your machine, or a **production** setup to deploy on Kubernetes. Not sure which component you need? See [Getting started](/use/getting-started).

## Development

| Component | Setup |
| --- | --- |
| **Registry only** | [Docker Compose Setup](/registry/install/docker-compose). The default settings run the Registry on its own. |
| **Credentials only** | [Credentialling Services setup](/credentials/install/services-setup), Development or Docker Compose tab. Covers Identity, Credential Schema and Credentials, with the optional OID4VC service. |
| **Registry + Credentials** | [Docker Compose Setup](/registry/install/docker-compose), then turn on [signing, DIDs and claims](/registry/install/docker-compose#signing-dids-and-claims-signature-v2). Add the optional OID4VC service if you need it. |

## Production

| Component | Setup |
| --- | --- |
| **Registry only** | [Helm Setup](/registry/install/helm), with the charts in the `devops` repo. |
| **Credentials only** | [Credentialling Services setup](/credentials/install/services-setup), Helm tab. The Helm charts don't include the OID4VC service yet. |
| **Registry + Credentials** | [Helm Setup](/registry/install/helm), using the `helm/v2/registryAndCredentialling` chart in the `devops` repo. |

::: warning
The production deployment guides are being reviewed for v2.1.0. Check with the community on [GitHub Discussions](https://github.com/orgs/Sunbird-RC/discussions) before deploying to production.
:::

