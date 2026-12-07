---
title: "Overview"
description: "An open-source Digital Public Good for trusted registries, verifiable credentials and interoperable digital trust infrastructure."
---

# Overview

Sunbird RC is an open-source Digital Public Good that enables governments, institutions and ecosystems to build trusted digital registries, issue and verify digital credentials, and establish interoperable digital trust infrastructure using open standards.

Every digital platform runs on **master data**: records about people, entities and things. When that data lives in registries with open APIs and digital signatures, other systems can use it without paper-based checks, which lowers the cost of trust.

## The challenge

As registries scale, most run into the same three problems:

| Goal | What goes wrong today |
| --- | --- |
| **Live** | Data goes stale fast, and re-collecting it is slow and expensive. |
| **Reusable** | Data trapped in one system can't be reused by another, so every department collects it again. |
| **Trustworthy** | Data without a digital signature or [attestation](/help/terminology#attestation) can't be trusted elsewhere: an exported CSV proves nothing about where it came from. |

## What is Sunbird RC?

**Sunbird RC (Registry and Credentials)** is a low-code, open-source package for building electronic registries and issuing [verifiable credentials](/help/terminology#verifiable-credential). Its two components each work on their own, or together:

* **Registry**: an authoritative source of record for people, entities and things.
* **Credentials**: issues, manages and revokes verifiable credentials from any trusted data source, a Sunbird RC Registry or your own system, and delivers them to standards-based wallets.

You describe your registry and credentials in configuration; Sunbird RC generates the APIs, with attestation workflows, [consent](/help/terminology#consent)-based access to private fields, and credential issuance and verification.

<div class="tip custom-block">

<a href="https://digitalpublicgoods.net/registry/"><img src="/images/dpg-badge.png" alt="Digital Public Good badge" width="120"></a>

**Open source and free to use.** Sunbird RC is [MIT-licensed](https://opensource.org/license/MIT), listed as a global Digital Public Good in the [Digital Public Goods Alliance (DPGA) registry](https://digitalpublicgoods.net/registry/), and maintained by the [Centre for Open Societal Systems (COSS)](https://www.coss.org.in/). It is the core engine behind DIVOC (vaccination and health credentialing). See [Adopters](/learn/adopters) for other implementations and their status.

</div>

## Adopt at your own pace

| | |
| --- | --- |
| **Independently** | Run the Registry or Credentials alone; add the other when you need it. |
| **Incrementally** | Start with one schema; add attestation, signed credentials and wallets as the programme grows; move from one server to [Kubernetes](/use/kubernetes) as volumes rise. |
| **Alongside existing systems** | Issue credentials from data in your [own system](/credentials/guides/issue-from-your-system), or build a registry on [data you already hold](/registry/schemas/existing-data-stores). Everything is APIs, so your portals and apps stay yours. |
| **On open standards** | W3C Verifiable Credentials, DIDs and OpenID4VC: credentials work with standards-based wallets and verifiers, not only with Sunbird RC. See [Standards and interoperability](/learn/standards-and-interoperability). |
| **As sectoral DPI** | Registries and credentials become shared infrastructure for a sector, such as skilling, health or education, that other programmes build on. See [Adopters](/learn/adopters). |

## Why Sunbird RC

<YouTube id="zWDyQWuB_lw" title="Why do we need Sunbird RC?" />

**Registries through configuration.** Define schemas and workflows; Sunbird RC creates the APIs and workflows each stakeholder needs.

**Credentials people can carry and verify.** Schema-based credentials that follow the [W3C Verifiable Credentials](https://www.w3.org/TR/vc-data-model/) data model:

* **Formats:** JSON-LD, JWT or SD-JWT (with selective disclosure); mdoc is experimental
* **Wallets:** sent to and presented from a [wallet](/help/terminology#wallet) over OpenID4VCI and OpenID4VP (from v2.1.0)
* **Print and display:** QR codes, and rendering in any language from your templates
* **Verification:** with the [issuer](/help/terminology#issuer)'s public key; by anyone when the issuer uses a `did:web` DID, through your deployment with the default `did:rcw`

**Built to scale and integrate.**

| Quality | What it means |
| --- | --- |
| **Scalable** | Independently deployable microservices, scaled horizontally as volumes grow |
| **Always up to date** | Records are updated through the APIs, or asynchronously through Kafka for high volumes |
| **Interoperable** | Open standards and protocols, so it integrates with other systems |

## A registry is an authoritative source, not just a database

Other systems go to a Sunbird RC registry for the **authoritative version** of a record:

* **Owned by an authority.** The body responsible for the data (a ministry, a council, an institution) defines the schema and the rules for who can create, change and see each record.
* **Attested.** Claims can be checked by attesters before they are accepted, through configurable single- or multi-level attestation workflows.
* **Signed.** Records can be issued as signed credentials, so those relying on them can confirm where they came from and that they haven't been altered.
* **Access-controlled.** Field-level privacy and consent decide who can see what.
* **Reused, not re-collected.** Other systems read from the registry through its APIs instead of collecting and maintaining their own copies.

See [Registry vs database](/learn/registries#registry-vs-database), and [How it works](/learn/how-it-works) for the flow from a record to a verified credential.

## Watch: What is Sunbird RC?

Dr Pramod Varma (then CTO of EkStep Foundation) explains the thinking behind Sunbird RC.

<YouTube id="HsQK5uSUnDk" title="What is Sunbird RC? by Dr Pramod Varma" />

## What Sunbird RC provides

| Feature | What it does |
| --- | --- |
| **Master data store** | Model entities with JSON Schema, with settings for validation, privacy, ownership and attestation |
| **Data operations** | Secure, API-driven CRUD; open APIs for publishing, access, and key-value or attribute search |
| **Data protection** | Encryption, masking, pluggable custom encryption services, audit trails and logging |
| **Single source of truth** | Optional digital signatures: records whose schema defines a credential template can be issued as signed verifiable credentials |
| **Database** | Runs on PostgreSQL; adapters for other databases exist in the code but are [experimental](/help/faqs#what-databases-can-be-used-for-registry) |
| **Modular and configurable** | Tailor the platform to your needs; runs anywhere Docker or Kubernetes runs |
| **Observability** | Audit logs, plus optional events and a Metrics service for basic analytics |

## Explore further

* [How it works](/learn/how-it-works)
* [Core capabilities](/learn/core-capabilities)
* [What you get and what you build](/learn/what-you-get-and-what-you-build)
* [Use cases](/learn/use-cases)
