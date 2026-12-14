---
layout: home
title: Sunbird RC
titleTemplate: Trusted registries and verifiable credentials

hero:
  name: Sunbird RC
  text: '<span class="rc-hero-label rc-hero-tilt">Digital Public Good for</span><span class="rc-hero-label">Trusted Registries and Verifiable Credentials</span>'
  tagline: An open-source Digital Public Good that enables governments, institutions and ecosystems to build trusted digital registries, issue and verify digital credentials, and establish interoperable digital trust infrastructure using open standards.
  image:
    src: /sunbird-logo.svg
    alt: Sunbird
  actions:
    - theme: brand
      text: Overview →
      link: /learn/overview
    - theme: alt
      text: Try the sandbox →
      link: /learn/use-cases#try-it-yourself
    - theme: alt
      text: Get started →
      link: /use/getting-started

# Choose your path: one card per audience, each linking to its reading path on learn/where-to-start.md
features:
  - icon: 🧭
    title: Decision-makers and programme owners
    details: What Sunbird RC enables, who runs it today, and whether it fits your programme
    link: /learn/where-to-start#decision-makers-and-programme-owners
    linkText: Your path
  - icon: 🏗️
    title: Architects and implementation teams
    details: How it fits your systems and standards, and how to run it in production
    link: /learn/where-to-start#architects-and-implementation-teams
    linkText: Your path
  - icon: 👩‍💻
    title: Developers and technology teams
    details: Build a registry from a schema, issue credentials from your own system, connect wallets
    link: /learn/where-to-start#developers-and-technology-teams
    linkText: Your path
---

Sunbird RC is a [Digital Public Good](https://digitalpublicgoods.net/registry/), part of the [Sunbird](https://sunbird.org/) family of building blocks, and maintained by the [Centre for Open Societal Systems (COSS)](https://www.coss.org.in/). Its two components, **Registry** and **Credentials**, each work on their own, or together.

## What it enables

- **Trusted registries:** authoritative, attested and access-controlled records of people, institutions and assets, which other systems reuse instead of collecting the data again.
- **Credentials anyone can verify:** signed W3C verifiable credentials, delivered to wallets over OpenID4VCI and checked in seconds from a QR code or over OpenID4VP.
- **Interoperable digital trust:** open standards (W3C Verifiable Credentials, DIDs, OpenID4VC) let registries, issuers and verifiers in different departments and sectors trust each other's data, with no vendor lock-in.
- **Sectoral digital public infrastructure:** the building blocks for skilling, health, education or agriculture platforms. NSDC's skilling registry holds a reported 200 million entries; see [Adopters](/learn/adopters).

## Adopt at your own pace

- **Start with one component.** Run the Registry or Credentials alone, and add the other when you need it.
- **Keep the systems you have.** Issue credentials from data in your [own system](/credentials/guides/issue-from-your-system), or build a registry on [data you already hold](/registry/schemas/existing-data-stores).
- **Grow step by step.** Start with one schema; add attestation, signed credentials and wallets as the programme grows; move from one server to [Kubernetes](/use/kubernetes) as volumes rise.
- **Configure, don't code.** Define a schema and Sunbird RC generates the APIs.

## See it in action

| Explore | What it is |
| --- | --- |
| **[Presentation sandbox](/learn/use-cases#try-it-yourself)** | Request credentials from a demo wallet and verify them, in your browser |
| **[Demo walkthroughs](/learn/use-cases#demo-walkthroughs)** | Education and agriculture, from wallet setup to verification, step by step |
| **[Reference implementations](https://github.com/Sunbird-RC/sunbird-rc-reference-implementations)** | Three complete showcases you can run locally: age verification, agriculture and rural credit, education and employment |
| **[Adopters](/learn/adopters)** | Implementations in production and pilot today, and the status of each |
| **[Run it yourself](/use/getting-started)** | Registry or Credentials on your machine with Docker Compose, and an example script for a first flow |

<NewsletterBox />
