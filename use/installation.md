---
title: "Installation"
---

# Installation

Sunbird RC runs with Docker Compose, for development on your machine and for production on your servers. Each setup has a Compose file with the images of the current releases (Registry {{version:registry}}, Credentials {{version:credentials}}) and a production section. Not sure which component you need? See [Getting started](/use/getting-started).

| Component | Setup |
| --- | --- |
| **Registry only** | [Docker Compose Setup](/registry/install/docker-compose). The default settings run the Registry on its own. |
| **Credentials only** | [Credentialling Services setup](/credentials/install/services-setup): Identity, Credential Schema and Credential Issuance, with the optional OID4VC service. To run them from source instead, see its Development tab. |
| **Registry + Credentials** | [Docker Compose Setup](/registry/install/docker-compose), then turn on [signed credentials](/registry/install/docker-compose#signed-credentials-signature-v2). Add the optional OID4VC service if you need it. |

For production, follow the setup for your component, then its production section: [Registry](/registry/install/docker-compose#production) or [Credentials](/credentials/install/services-setup#production).
