---
title: "Get started"
description: "Choose Registry, Credentials or both, and run it with Docker Compose."
---

# Get started

Sunbird RC has two components, **Registry** and **Credentials**, which you can use on their own or together. Both run with Docker Compose, on your machine and on a production server, or on Kubernetes with Helm, at the current releases: Registry {{version:registry}} and Credentials {{version:credentials}}.

**You need** Docker with Compose v2 (`docker compose version`), plus `curl` and `jq` for the commands, and Python 3.9 or later for the example scripts (nothing to install with it). About 8 GB of memory for the Registry, 2 GB for Credentials alone. The commands in these docs are for bash; in zsh (the macOS default), run `setopt interactivecomments` first, so the comments in pasted commands are ignored, or start `bash`.

## Choose your path

| You want to | Set up | Then |
| --- | --- | --- |
| **Keep a registry** of people, organisations or things, with sign-in, [attestation](/help/terminology#attestation) and [consent](/help/terminology#consent) | [Registry](/registry/install/docker-compose) | [Create your own schemas](/registry/schemas/creating-your-own-schemas), [Registry APIs](/registry/api-reference/registry/using-the-apis) |
| **Issue [verifiable credentials](/help/terminology#verifiable-credential)** from data you already hold in another system | [Credentials](/credentials/install/docker-compose) | [Issue credentials from your own system](/credentials/guides/issue-from-your-system), [Credentials APIs](/credentials/api-reference/credential-issuance-apis) |
| **Both**: a registry that issues credentials from its records | [Registry](/registry/install/docker-compose), then [signed credentials](/registry/install/docker-compose#signed-credentials-signature-v2) | [Create your own schemas](/registry/schemas/creating-your-own-schemas), [Signature V1 or V2](/registry/develop/source-code#signature-v1-or-v2) |

To issue to and verify from [wallets](/help/terminology#wallet) ([OpenID4VCI](/help/terminology#openid4vci) and [OpenID4VP](/help/terminology#openid4vp)), add the optional [OID4VC service](/help/terminology#oid4vc-service): see [Wallet integration](/credentials/wallets/wallet-integration).

Each setup page ends with its **production** section: HTTPS, [Vault](/help/terminology#vault) as a server, and nothing else exposed. For production across several nodes, or at national scale, use [Kubernetes (Helm)](/use/kubernetes). For sizing, see [Requirements](/use/requirements); if something doesn't start, see [Troubleshooting](/use/troubleshooting).

**Already running Sunbird RC?** See [Upgrading](/use/upgrading).
