---
title: "What you get and what you build"
description: "Where Sunbird RC fits, and what you'll still need to build or bring yourself."
---

# What you get and what you build

Where Sunbird RC fits, and what you'll still need to build or bring yourself.

Sunbird RC is a set of open-source building blocks for registries and [verifiable credentials](/help/terminology#verifiable-credential). This page draws the line clearly, so adopters know what they're getting and what they still need to build or bring themselves.

::: info
Sunbird RC is one open-source package with two components, **Registry** and **Credentials**. You can use either one on its own, or both together. Each component has its own release line and version number.
:::

## What you get

One open-source package with two components. You can use either one on its own, or both together. Each is made up of independently deployable microservices:

* **Registry**, a configurable, low-code registry, made up of Registry (core), Claims / [Attestation](/help/terminology#attestation), Notification, Metrics, Encryption and ID Gen.
* **Credentials**, a W3C-compliant credentialing service, made up of Identity, [Credential Schema](/help/terminology#credential-schema), Credential Issuance and OID4VC.

When both are used together, Registry's signing and [DID](/help/terminology#did) features ([Signature V2](/help/terminology#signature-v1-and-v2)) are provided by the Credentials services.

For the full picture, see the [Overview](/learn/overview) (including [Why Sunbird RC](/learn/overview#why-sunbird-rc)) and [Core capabilities](/learn/core-capabilities).

::: tip
**Works with standards-based wallets.** Through the OID4VC microservice, Sunbird RC speaks [OpenID4VCI](/help/terminology#openid4vci) (issuance, pre-authorized code flow) and [OpenID4VP](/help/terminology#openid4vp) (presentation, [DCQL](/help/terminology#dcql) queries), so third-party wallets that support this profile can fetch, hold and present credentials issued by the platform. See [Standards and interoperability](/learn/standards-and-interoperability#wallets-tested) for the [wallets](/help/terminology#wallet) tested so far.
:::

## What you build or bring

| Sunbird RC is not… | What that means for you |
| --- | --- |
| **A wallet app** | Sunbird RC does not ship a holder-facing wallet with its own credential storage or UI; earlier wallet and verifier-app prototypes were removed from the codebase in favor of standards compliance. [Holders](/help/terminology#holder) use a third-party wallet that supports the OpenID4VCI and OpenID4VP profile Sunbird RC implements. |
| **An identity provider** | Authentication and authorization run through [Keycloak](/help/terminology#keycloak) by default. Other OpenID Connect providers can be plugged in through the identity provider interface (the bundled generic and Auth0 providers are experimental). Sunbird RC doesn't replace an identity provider. |
| **A general [consent](/help/terminology#consent) management platform** | The Registry has built-in consent for access to registry records (grant, revoke, audit). For credentials, the disclosure decision happens in the holder's own wallet: the [verifier](/help/terminology#verifier) states what it needs via DCQL, and the wallet decides what to share. Sunbird RC is not a consent manager for other systems. |
| **A blockchain or DID network** | DIDs are generated and resolved as part of identity management, but Sunbird RC doesn't operate a distributed ledger or implement DIDComm; it's a centrally operated registry whose DIDs are `did:rcw` (resolved by the deployment that made them) or `did:web` (resolvable by anyone over HTTPS). |
| **A turnkey vertical solution** | There's no built-in student registry, national ID system or health registry out of the box; every deployment defines its own schemas, workflows and attestation policy to fit its use case. |

