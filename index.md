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

# Choose your path: one card per role, with where to start. Icons: Lucide (lucide.dev, ISC licence)
features:
  - icon: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M16 20V4a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/><rect width="20" height="14" x="2" y="6" rx="2"/></svg>'
    title: Product / programme manager
    details: See what Sunbird RC does and why it fits your programme
    link: /learn/why-do-we-need-sunbird-rc
    linkText: Why Sunbird RC
  - icon: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/><path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/><path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/></svg>'
    title: Technical architect
    details: Understand how Registry and Credentials work together
    link: /learn/workflows
    linkText: How it works
  - icon: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/></svg>'
    title: Developer
    details: Define a schema and get a registry with its APIs
    link: /registry/schemas/creating-your-own-schemas
    linkText: Create your own schemas
  - icon: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><rect width="20" height="8" x="2" y="2" rx="2" ry="2"/><rect width="20" height="8" x="2" y="14" rx="2" ry="2"/><line x1="6" x2="6.01" y1="6" y2="6"/><line x1="6" x2="6.01" y1="18" y2="18"/></svg>'
    title: DevOps engineer
    details: Install and run Sunbird RC on your infrastructure
    link: /use/installation
    linkText: Installation options
  - icon: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M19 7V4a1 1 0 0 0-1-1H5a2 2 0 0 0 0 4h15a1 1 0 0 1 1 1v4h-3a2 2 0 0 0 0 4h3a1 1 0 0 0 1-1v-2a1 1 0 0 0-1-1"/><path d="M3 5v14a2 2 0 0 0 2 2h15a1 1 0 0 0 1-1v-4"/></svg>'
    title: Wallet and verifier integrator
    details: Issue credentials to, and verify them from, any OpenID4VC wallet
    link: /credentials/wallets/wallet-integration
    linkText: Wallet integration
  - icon: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/><path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16"/><path d="M8 16H3v5"/></svg>'
    title: Already running Sunbird RC
    details: What changed in v2.1.0, and how to upgrade
    link: /use/for-existing-adopters
    linkText: Upgrading
---

Sunbird RC is a best-in-class open-source framework for building electronic registries and issuing verifiable credentials. It enables governments and organisations to build trusted registries of people, institutions and assets, from teachers and health workers to schools, and keep that data accurate, verified and ready to use. Sunbird RC is part of Sunbird, a Digital Public Good, and gives every adopter a proven foundation for digital trust, so no one has to build it from scratch.

## Why Sunbird RC

- **Secure by Design:** Every credential is cryptographically signed, sensitive data is encrypted, and keys are managed in Vault.
- **Designed to Scale:** Independent microservices on Kubernetes can be scaled horizontally as a registry grows.
- **Resilient Under Load:** Entity creation can be processed asynchronously through Kafka to absorb spikes in demand.
- **Open by Default:** Built on W3C Verifiable Credentials and DIDs, with no vendor lock-in, so credentials can be verified anywhere.
- **Registries Without Code:** Define a schema, and Sunbird RC automatically generates the APIs, attestation workflows and credentials.
- **Instant Verification:** Anyone can verify a credential in seconds by scanning a QR code, even offline.

<NewsletterBox />
