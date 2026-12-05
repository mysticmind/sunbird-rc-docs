---
title: "Registries explained"
description: "What an electronic registry is, how registries evolved, and the principles behind them."
---

# Registries explained

What an electronic registry is, how registries evolved, and the principles Sunbird RC's Registry is built on. For
where registries are used, see [Use cases](/learn/use-cases#registries).

An **electronic registry** is a live, structured system of record about entities (people, organisations, facilities,
things), kept up to date so other systems can rely on it as the verifiable single source of truth. Anyone it allows,
government or private, reads it through APIs, with the subject's [consent](/help/terminology#consent) where needed.
India's Aadhaar, the national identity registry for residents, is one example.

<YouTube id="r86n8RPemaM" title="Electronic registries" />

## Evolution

<RegistryEvolution />

Portals put registry data online, but only people can use them: other systems can't reach the data in an automated,
trustworthy way. A fourth-generation registry fixes that with open APIs that serve signed data:

* **Live:** the people the data is about can view and update it, with verification, so it stays current.
* **Reusable:** other systems read and search it through open APIs instead of collecting the same data again.
* **Trustworthy:** signed data is tamper-evident and verifiable; issued as
  [verifiable credentials](/help/terminology#verifiable-credential), it can be carried to wherever it's checked.

## Registry vs database

| | Registry | Database |
| --- | --- | --- |
| **Purpose** | The authoritative, verifiable record of an entity | Stores and manages data |
| **Structure** | Schema-defined records, each with a unique id, reached through APIs | Structured, but not necessarily to a shared schema or with stable ids |
| **Source of truth** | One record, kept current, that other systems read | Each application may keep its own copy, which drifts |
| **Trust** | Attested and signed, with an audit trail of who read or changed each record | Whatever the application enforces |

## Design principles

| Principle | What it means |
| --- | --- |
| **Minimal and federated** | Built for one purpose, with just enough attributes; reuses other registries instead of duplicating them, and lets linked registries build on it |
| **Non-repudiable** | Authentication and digital signatures show who wrote what, so it can't be denied |
| **Owned by the data subject** | Owners can view their data, start corrections, and give or withdraw consent per attribute |
| **Consented access** | Data is shared securely, under clear privacy rules, only as the owner and [issuer](/help/terminology#issuer) allow |
| **Open APIs** | Any authorised system can integrate through open APIs |
