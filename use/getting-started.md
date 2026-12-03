---
title: "Getting started"
---

# Getting started

Sunbird RC is one open-source package with two components, **Registry** and **Credentials**. You can use either one on its own, or both together. Pick the path that matches what you need.

## New to Sunbird RC? Choose your path

| Path                       | Choose this if you want to…                                                                        |
| -------------------------- | -------------------------------------------------------------------------------------------------- |
| **Registry only**          | Build an authoritative registry of people, entities or things, with APIs, attestation and consent. |
| **Credentials only**       | Issue and verify W3C verifiable credentials from data you already hold in another system.          |
| **Registry + Credentials** | Build a registry and issue verifiable credentials from its records.                                |

Before you start, install the [Pre-requisites](/use/developer-setup) for your path.

:::: tabs
== Registry only

**Quick start**

* [Docker Compose Setup](/registry/install/docker-compose): the default settings leave credential signing off, so the Registry runs on its own.

**Next steps**

* [Creating Your Own Schemas](/registry/schemas/creating-your-own-schemas)
* [Registry API reference](/registry/api-reference/registry/using-the-apis)
* [Core Capabilities](/learn/core-capabilities)

== Credentials only

**Quick start**

* [Credentialling Services setup](/credentials/install/services-setup): use the **Docker Compose** tab.

**Next steps**

* [Issue credentials from your own system](/credentials/guides/issue-from-your-system): a hands-on walk-through, from a local stack to a revoked credential
* [Credentials API reference](/credentials/api-reference/credential-issuance-apis)
* [Wallet Integration](/credentials/wallets/wallet-integration): optional, to issue to and verify from standards-based wallets

== Registry + Credentials

**Quick start**

1. Follow [Docker Compose Setup](/registry/install/docker-compose).
2. Turn on [signed credentials](/registry/install/docker-compose#signed-credentials-signature-v2): set `DID_ENABLED=true` and `SIGNATURE_ENABLED=true` in `.env`, then run `docker compose --profile credentials up -d --wait`. This adds Vault and the Credentials services, and restarts the Registry with signing on.

**Next steps**

* [Signature V1 or V2](/registry/develop/source-code#signature-v1-or-v2): how the Registry signs credentials
* [Wallet Integration](/credentials/wallets/wallet-integration): optional
::::

## Going to production

For a Kubernetes deployment, see [Helm Setup](/registry/install/helm) and the **Helm** tab of [Credentialling Services setup](/credentials/install/services-setup).

::: warning
The production deployment guides are being reviewed for v2.1.0. Check with the community on [GitHub Discussions](https://github.com/orgs/Sunbird-RC/discussions) before deploying to production.
:::

## Already running Sunbird RC?

See [For existing adopters](/use/for-existing-adopters) for what's new, what changed, compatibility and upgrade steps.

## In this section

* [Pre-requisites](/use/developer-setup)
* [Installation](/use/installation)
* [For existing adopters](/use/for-existing-adopters)
