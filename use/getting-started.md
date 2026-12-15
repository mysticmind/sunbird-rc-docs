---
title: "Get started"
description: "Choose Registry, Credentials or both, and run it with Docker Compose or on Kubernetes."
---

# Get started

Two components, **Registry** {{version:registry}} and **Credentials** {{version:credentials}}, used on their own or together. Both run with Docker Compose (on your machine or one production server) or on Kubernetes with Helm.

**You need**, with Docker Compose: Docker with Compose v2 (`docker compose version`), `curl` and `jq`, and Python 3.9 or later for the example scripts (standard library only). About 8 GB of memory for the Registry, with or without Credentials, or 2 GB for Credentials alone. The commands work in bash and zsh.

**On Kubernetes** instead: a cluster, `kubectl` and Helm, and Python 3.9 or later; one command installs and tests it. See [Kubernetes (Helm)](/use/kubernetes), and [Requirements](/use/requirements) for the CPU and memory it needs.

## Choose your path

| You want to | Set up | Then |
| --- | --- | --- |
| **Keep a registry** of people, organisations or things, with sign-in, [attestation](/help/terminology#attestation) and [consent](/help/terminology#consent) | [Registry](/registry/install/docker-compose) | [Create your own schemas](/registry/schemas/creating-your-own-schemas), [Registry APIs](/registry/api-reference/registry/using-the-apis) |
| **Issue [verifiable credentials](/help/terminology#verifiable-credential)** from data you already hold in another system | [Credentials](/credentials/install/docker-compose) | [Issue credentials from your own system](/credentials/guides/issue-from-your-system), [Credentials APIs](/credentials/api-reference/credential-issuance-apis) |
| **Both**: a registry that issues credentials from its records | [Registry](/registry/install/docker-compose), then [signed credentials](/registry/install/docker-compose#signed-credentials-signature-v2) | [Create your own schemas](/registry/schemas/creating-your-own-schemas), [Signature V1 or V2](/registry/develop/source-code#signature-v1-or-v2) |

To issue to and verify from [wallets](/help/terminology#wallet) ([OpenID4VCI](/help/terminology#openid4vci) and [OpenID4VP](/help/terminology#openid4vp)), add the optional [OID4VC service](/help/terminology#oid4vc-service): see [Wallet integration](/credentials/wallets/wallet-integration).

Each setup page ends with a **production** section: HTTPS, [Vault](/help/terminology#vault) as a server, nothing else exposed. Across several nodes or at national scale, use [Kubernetes (Helm)](/use/kubernetes). Sizing: [Requirements](/use/requirements). Problems: [Troubleshooting](/use/troubleshooting).

**Already running Sunbird RC?** See [Upgrading](/use/upgrading).
