---
title: "Registry"
description: "The Registry component of Sunbird RC: authoritative, attested records of people, organisations and things, built from configuration."
---

# Registry

An authoritative source of record for people, organisations and things. Describe each entity type with a JSON
schema, and the Registry provides the APIs to create, invite, read, search and update records, with ownership and
sign-in, field-level privacy, [consent](/help/terminology#consent) and [attestation](/help/terminology#attestation).
Current release: **{{version:registry}}**.

## Alone or with Credentials

* **On its own**, the Registry needs Postgres and [Keycloak](/help/terminology#keycloak), plus the Claims service for attestation.
* **With [Credentials](/credentials/)**, it issues a signed [verifiable credential](/help/terminology#verifiable-credential) for each record whose schema
  has a credential template, through the Credentials services ([Signature V2](/help/terminology#signature-v1-and-v2)), and revokes it when the record changes or is deleted.

## Capabilities

{{capabilities:registry}}

Capabilities that need both components are on [Core capabilities](/learn/core-capabilities#capability-matrix).

## Set up

* [Registry with Docker Compose](/registry/install/docker-compose), for one server, and
  [Kubernetes (Helm)](/use/kubernetes) for several nodes. Both have production sections.
* [Requirements](/use/requirements#registry), then [Create your own schemas](/registry/schemas/creating-your-own-schemas)
  and [Schema configuration](/registry/schemas/schema-configuration).

## Integrate

* [Using the APIs](/registry/api-reference/registry/using-the-apis): from invite to attestation, and getting tokens.
* [Entity APIs](/registry/api-reference/registry) and the rest of the API reference.
* [Identity providers and SSO](/registry/identity/identity-providers).
* Your own portal: everything is APIs. The [sample UI](/registry/develop/frontend) is a reference only; to change the
  Registry itself, see [Work with the source code](/registry/develop/source-code).

## Operate

* [Environment variables](/registry/configure/environment-variables) and [Configuration files](/registry/configure/configuration-files).
* [Backup and restore](/registry/configure/backup-and-restore), [Upgrading](/use/upgrading) and
  [Troubleshooting](/use/troubleshooting).
* [Registry architecture](/registry/architecture/high-level-architecture) and [Registry releases](/registry/releases).
