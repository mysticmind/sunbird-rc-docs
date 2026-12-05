---
layout: home
title: Sunbird RC
titleTemplate: Registries and verifiable credentials

hero:
  name: Sunbird RC
  text: '<span class="rc-hero-label rc-hero-tilt">Digital Public Good for</span><span class="rc-hero-label">Registry and Verifiable Credentialing</span>'
  tagline: Open source Registry and Credentialing infrastructure for quickly deploying configurable Registries and for issuing, verifying and managing digital credentials.
  image:
    src: /logo.svg
    alt: Sunbird RC
  actions:
    - theme: brand
      text: Overview →
      link: /learn/overview
    - theme: alt
      text: Get Started →
      link: /use/getting-started
    - theme: alt
      text: View on GitHub →
      link: https://github.com/Sunbird-RC

# Choose your path: one card per role, each linking to its reading path on learn/where-to-start.md
features:
  - icon: 👩‍💼
    title: Product / programme manager
    details: See what Sunbird RC does and why it fits your programme
    link: /learn/where-to-start#programme-manager
    linkText: Your path
  - icon: 🏗️
    title: Technical architect
    details: How Registry and Credentials work, and the standards they implement
    link: /learn/where-to-start#technical-architect
    linkText: Your path
  - icon: 👨‍💻
    title: Developer
    details: Build a registry from a schema, or issue credentials from your own system
    link: /learn/where-to-start#developer
    linkText: Your path
  - icon: ⚙️
    title: DevOps engineer
    details: Run Sunbird RC with Docker Compose or Kubernetes (Helm), locally and in production
    link: /learn/where-to-start#devops-engineer
    linkText: Your path
  - icon: 🪪
    title: Wallet and verifier integrator
    details: Issue credentials to wallets and verify them, with OpenID4VCI and OpenID4VP
    link: /learn/where-to-start#wallet-and-verifier-integrator
    linkText: Your path
  - icon: ⬆️
    title: Already running Sunbird RC
    details: What's new in Registry {{version:registry}} and Credentials {{version:credentials}}, and how to upgrade
    link: /learn/where-to-start#already-running-sunbird-rc
    linkText: Your path
---

Sunbird RC is an open-source package for building electronic registries and issuing verifiable credentials. Governments and organisations use it to build trusted registries of people, institutions and assets, from teachers and health workers to schools, and to keep that data accurate, verified and ready to use. Its two components, Registry and Credentials, each work on their own, or together.

Sunbird RC is a [Digital Public Good](https://digitalpublicgoods.net/registry/), part of the [Sunbird](https://sunbird.org/) family of building blocks, and maintained by the [Centre for Open Societal Systems (COSS)](https://www.coss.org.in/).

## Why Sunbird RC

- **Secure by design:** Credentials are cryptographically signed with issuer keys held in HashiCorp Vault, and private fields can be encrypted at rest.
- **Designed to scale:** Independent microservices, each run and scaled on its own as a registry grows.
- **Resilient under load:** Entity creation can be processed asynchronously through Kafka to absorb spikes in demand.
- **Open by default:** Built on W3C Verifiable Credentials, DIDs and OpenID4VC, with no vendor lock-in.
- **Registries without code:** Define a schema, and Sunbird RC generates the APIs; add attestation policies for attestation workflows, and a credential template (with signing on) for credentials.
- **Instant verification:** Verify a credential in seconds by scanning its QR code.

<NewsletterBox />
