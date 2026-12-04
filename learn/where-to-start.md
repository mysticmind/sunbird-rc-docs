---
title: "Where to start"
description: "A short reading path for each role: programme managers, architects, developers, DevOps engineers, wallet integrators and existing adopters."
---

# Where to start

A short path through the docs for each role, in the order to read it. Each one goes from understanding Sunbird RC to running it; follow yours, or start with [Get started](/use/getting-started) if you want it running first.

## Programme manager

Decide whether Sunbird RC fits your programme.

1. [Why Sunbird RC](/learn/why-do-we-need-sunbird-rc): the problems it solves.
2. [Core capabilities](/learn/core-capabilities): what Registry and Credentials do, and the status of each capability.
3. [Use case walkthroughs](/learn/use-case-walkthroughs): how others have applied it.
4. [Adopters](/learn/adopters): who runs it today.
5. [Roadmap](/help/roadmap): what comes next.

## Technical architect

Evaluate how Sunbird RC fits your systems and standards.

1. [Overview](/learn/overview) and [How it works](/learn/workflows): the components and the flows between them.
2. [Registry architecture](/registry/architecture/high-level-architecture) and [Credentials architecture](/credentials/architecture/high-level-architecture): the services, and what each needs.
3. [Standards and interoperability](/learn/standards-and-interoperability): the formats, proofs, DIDs and wallet protocols it implements, and what it doesn't.
4. [What you get and what you build](/learn/what-you-get-and-what-you-build): where Sunbird RC stops and your work starts.
5. [Requirements](/registry/architecture/infrastructure-requirements): software versions and sizing.

## Developer

Build on the APIs.

**With the Registry**: a registry of people, organisations or things.

1. [Run the Registry](/registry/install/docker-compose) on your machine; its `try.sh` runs a first flow.
2. [Create your own schemas](/registry/schemas/creating-your-own-schemas), then [configure them](/registry/schemas/schema-configuration): privacy, ownership, attestation.
3. [Using the APIs](/registry/api-reference/registry/using-the-apis): create, read, search and invite.
4. [Attestation policies](/registry/api-reference/attestation-api/attestation-policies): who approves what.
5. [Signed credentials](/registry/install/docker-compose#signed-credentials-signature-v2): issue a verifiable credential from each record.

**With Credentials only**: credentials from data you already hold.

1. [Issue credentials from your own system](/credentials/guides/issue-from-your-system): a local stack, then issue, verify and revoke.
2. [Credentials APIs](/credentials/api-reference/credential-issuance-apis): issuing, and the [schema](/credentials/api-reference/credential-schema-apis) and [identity](/credentials/api-reference/identity-service-apis) APIs.
3. [Standards and interoperability](/learn/standards-and-interoperability): choosing a credential format.

## DevOps engineer

Run Sunbird RC, locally and in production.

1. [Get started](/use/getting-started): which setup you need.
2. The Docker Compose setup for the [Registry](/registry/install/docker-compose) or [Credentials](/credentials/install/services-setup).
3. Production: on one server, the Docker Compose [Registry](/registry/install/docker-compose#production) or [Credentials](/credentials/install/services-setup#production) section; across several nodes or at national scale, [Kubernetes (Helm)](/registry/install/helm).
4. [Requirements](/registry/architecture/infrastructure-requirements): sizing.
5. [Backup and restore](/registry/configure/backup-and-restore) and [Environment variables](/registry/configure/environment-variables).

## Wallet and verifier integrator

Issue credentials to wallets, and verify what they present.

1. [Standards and interoperability](/learn/standards-and-interoperability#wallet-protocols): the OpenID4VCI and OpenID4VP profile Sunbird RC implements, and the wallets tested so far.
2. Run the OID4VC service: the `oid4vc` profile of the [Credentials](/credentials/install/services-setup) or [Registry](/registry/install/docker-compose#wallets-openid4vci-and-openid4vp) setup.
3. [Wallet integration](/credentials/wallets/wallet-integration): the issuer and verifier flows, and the compatibility flags.
4. [OpenID for Verifiable Credentials](/credentials/wallets/openid4vci) and the [OID4VC service API](/credentials/api-reference/oid4vc-service-api).

## Already running Sunbird RC

Move to the current releases: Registry {{version:registry}} and Credentials {{version:credentials}}.

1. [What's new](/use/releases): the latest releases, and which work together.
2. [Upgrading](/use/for-existing-adopters): what changed, compatibility and the upgrade steps.
3. The release notes: [Registry](/registry/releases) and [Credentials](/credentials/releases).
