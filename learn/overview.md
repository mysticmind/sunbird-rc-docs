---
title: "Overview"
description: "Build live, reusable and trustworthy registries and verifiable credentials, with configuration, not code."
---

# Overview

Build live, reusable and trustworthy registries and verifiable credentials, with configuration, not code.

Every digital platform runs on **master data**: structured, validated records about people, entities and things. Increasingly, this data lives in electronic registries with open APIs, so other systems can use attested, authenticated data instead of relying on paper-based checks. That lowers the cost of trust, especially when claims about people and entities need to be verified.

## The challenge

As registries scale, most of them run into the same three problems:

| Goal | What goes wrong today |
| --- | --- |
| **Live** | Data goes stale fast. Contact details, credentials and records change constantly, and re-collecting them is slow and expensive. |
| **Reusable** | Data trapped in one system can't be reused by another, so every department repeats the same collection and maintenance work. |
| **Trustworthy** | Data without a digital signature or attestation can't be trusted elsewhere. A CSV exported from a portal offers no guarantee it's authentic or unedited. |

What's needed is an interoperable, unified registry infrastructure that makes registries live, reusable and trustworthy at once: a single source of truth that other systems can rely on without re-verifying it.

## What is Sunbird RC?

**Sunbird RC (Registry and Credentials)** is a low-code, open-source package for building electronic registries and issuing verifiable credentials. It has two components, which can be used on their own or together:

* **Registry**: builds an authoritative source of record for people, entities and things.
* **Credentials**: issues, manages and revokes W3C verifiable credentials from a trusted data source.

Instead of writing custom code, you describe your registry and credentials through configuration. Sunbird RC then generates the APIs, attestation and consent flows, and credential issuance and verification needed around them.

::: tip
**Open source and free to use.** Sunbird RC is [MIT-licensed](https://opensource.org/license/MIT) and listed as a global Digital Public Good in the [Digital Public Goods Alliance (DPGA) registry](https://digitalpublicgoods.net/registry/). It is the core engine behind DIVOC (vaccination and health credentialing). See [Adopters](/learn/adopters) for other implementations and their status.
:::

## A registry is an authoritative source, not just a database

A Sunbird RC registry is more than a store with CRUD and search APIs. It is the place other systems go to for the **authoritative version** of a record:

* **Owned by an authority.** The body responsible for the data (a ministry, a council, an institution) defines the schema and the rules for who can create, change and see each record.
* **Attested.** Claims can be checked by attesters before they are accepted, through configurable single- or multi-level attestation workflows.
* **Signed.** Records can be digitally signed, so anyone relying on them can confirm where they came from and that they haven't been altered.
* **Access-controlled.** Field-level privacy and consent decide who can see what.
* **Reused, not re-collected.** Other systems read from the registry through its APIs instead of collecting and maintaining their own copies.

The APIs are how systems use the registry; the trust in the data is what makes it authoritative. For more on the difference, see [Registry vs Database](/help/electronic-registries/registry-vs-database).

## From data source to verifier

A verifiable credential carries trusted data from where it is held to wherever it needs to be checked:

1. **Data source**: the authoritative record. This can be a Sunbird RC Registry, or any existing system of record you already run.
2. **Credential**: the Credentials component issues and signs a verifiable credential from that record.
3. **Holder**: the person or organisation the credential is about keeps it in a wallet or other digital storage they control.
4. **Verifier**: an employer, agency or service checks the credential's signature and, through the issuer's deployment, whether it has been revoked.

Because the Credentials component does not depend on where the data lives, you can issue credentials from an existing database or registry without moving it into Sunbird RC. If you also use the Registry component, the two connect directly. See [Workflows](/learn/workflows) for each step in detail.

## Watch: What is Sunbird RC?

Hear Dr Pramod Varma (then CTO of EkStep Foundation) explain the thinking behind Sunbird RC.

<YouTube id="HsQK5uSUnDk" title="What is Sunbird RC? by Dr Pramod Varma" />

*What is Sunbird RC? by Dr Pramod Varma*

## What Sunbird RC provides

| Feature | What it does |
| --- | --- |
| **Master data store** | Model entities with flexible schemas (JSON/JSON-LD); attach validation, lifecycle and relationship rules |
| **Data operations** | Secure, API-driven CRUD; open APIs for publishing, access, and key-value or attribute search |
| **Data protection** | Encryption, masking, pluggable custom encryption services, audit trails and logging |
| **Single source of truth** | Optional digital signatures: records whose schema defines a credential template can be issued as signed verifiable credentials |
| **Database** | Runs on PostgreSQL; adapters for other databases exist in the code but are [experimental](/help/faqs#what-databases-can-be-used-for-registry) |
| **Modular and configurable** | Tailor the platform to your needs; runs anywhere Docker or Kubernetes runs |
| **Observability** | Audit logs, plus optional events and a Metrics service for basic analytics |

## Explore further

* [Why do we need Sunbird RC?](/learn/why-do-we-need-sunbird-rc)
* [Core capabilities](/learn/core-capabilities)
* [Workflows](/learn/workflows)
* [What you get and what you build](/learn/what-you-get-and-what-you-build)
* [Possibilities](/learn/possibilities)
