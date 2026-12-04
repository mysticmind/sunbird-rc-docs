---
layout: home
title: Sunbird RC
titleTemplate: Registries and verifiable credentials

hero:
  name: Sunbird RC
  text: '<span class="rc-hero-label rc-hero-tilt">Digital Public Good for</span><span class="rc-hero-label">Registry and Verifiable Credentialing</span>'
  tagline: Open source Registry and Credentialing infrastructure for quickly deploying configurable Registries and for issuing, verifying and managing digital credentials.
  image:
    src: /logo-rc.svg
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
    details: Run Sunbird RC with Docker Compose, locally and in production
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

Sunbird RC is a best-in-class open-source framework for building electronic registries and issuing verifiable credentials. It enables governments and organisations to build trusted registries of people, institutions and assets, from teachers and health workers to schools, and keep that data accurate, verified and ready to use. Sunbird RC is part of Sunbird, a Digital Public Good, and gives every adopter a proven foundation for digital trust, so no one has to build it from scratch.

## Why Sunbird RC

- **Secure by Design:** Every credential is cryptographically signed, sensitive data is encrypted, and keys are managed in Vault.
- **Designed to Scale:** Independent microservices, each run and scaled on its own as a registry grows.
- **Resilient Under Load:** Entity creation can be processed asynchronously through Kafka to absorb spikes in demand.
- **Open by Default:** Built on W3C Verifiable Credentials and DIDs, with no vendor lock-in, so credentials can be verified anywhere.
- **Registries Without Code:** Define a schema, and Sunbird RC automatically generates the APIs, attestation workflows and credentials.
- **Instant Verification:** Anyone can verify a credential in seconds by scanning a QR code, even offline.

<NewsletterBox />
