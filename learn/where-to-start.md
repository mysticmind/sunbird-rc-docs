---
title: "Where to start"
description: "A short reading path for each role: programme managers, architects, developers, DevOps engineers, wallet integrators and existing adopters."
---

# Where to start

A short path through the docs for each role, in the order to read it. Each one goes from understanding Sunbird RC to running it; follow yours, or start with [Get started](/use/getting-started) if you want it running first.

New to the terms (issuer, holder, DID, attestation, OpenID4VCI)? The [Glossary](/help/terminology) explains each, and pages link a term there the first time they use it.

## Programme manager

Decide whether Sunbird RC fits your programme.

1. [Why Sunbird RC](/learn/overview#why-sunbird-rc): the problems it solves. New to the ideas? [Registries explained](/learn/registries) and [Verifiable credentials explained](/learn/verifiable-credentials) cover the basics.
2. [Core capabilities](/learn/core-capabilities): what Registry and Credentials do, and the status of each capability.
3. [Use cases](/learn/use-cases): where it applies, with demo walkthroughs.
4. [Security and privacy](/learn/security-and-privacy): how data and keys are protected, and what stays your responsibility.
5. [Tested setups](/learn/tested-setups): which setups were tested, and what wasn't.
6. [Adopters](/learn/adopters): who runs it today.
7. [Roadmap](/learn/roadmap): what comes next.

## Technical architect

Evaluate how Sunbird RC fits your systems and standards.

1. [Overview](/learn/overview) and [How it works](/learn/how-it-works): the components and the flows between them.
2. [Registry architecture](/registry/architecture/high-level-architecture) and [Credentials architecture](/credentials/architecture/high-level-architecture): the services, and what each needs.
3. [Standards and interoperability](/learn/standards-and-interoperability): the formats, proofs, DIDs and wallet protocols it implements, and what it doesn't.
4. [What you get and what you build](/learn/what-you-get-and-what-you-build): where Sunbird RC stops and your work starts.
5. [Security and privacy](/learn/security-and-privacy): authentication, keys, consent and their limits.
6. [Requirements](/use/requirements): software versions and sizing.

## Developer

Build on the APIs.

**With the Registry**: a registry of people, organisations or things.

1. [Run the Registry](/registry/install/docker-compose) on your machine; its `try.py` runs a first flow.
2. [Create your own schemas](/registry/schemas/creating-your-own-schemas), then [configure them](/registry/schemas/schema-configuration): privacy, ownership, attestation.
3. [Using the APIs](/registry/api-reference/registry/using-the-apis): create, read, search and invite.
4. [Attestation policies](/registry/schemas/attestation-policies): who approves what.
5. [Signed credentials](/registry/install/docker-compose#signed-credentials-signature-v2): issue a verifiable credential from each record.

**With Credentials only**: credentials from data you already hold.

1. [Issue credentials from your own system](/credentials/guides/issue-from-your-system): a local stack, then issue, verify and revoke.
2. [Credentials APIs](/credentials/api-reference/credential-issuance-apis): issuing, and the [schema](/credentials/api-reference/credential-schema-apis) and [identity](/credentials/api-reference/identity-service-apis) APIs.
3. [Standards and interoperability](/learn/standards-and-interoperability): choosing a credential format.

## DevOps engineer

Run Sunbird RC, locally and in production.

1. [Get started](/use/getting-started): which setup you need.
2. The Docker Compose setup for the [Registry](/registry/install/docker-compose) or [Credentials](/credentials/install/docker-compose).
3. Production: on one server, the Docker Compose [Registry](/registry/install/docker-compose#production) or [Credentials](/credentials/install/docker-compose#production) section; across several nodes or at national scale, [Kubernetes (Helm)](/use/kubernetes).
4. [Requirements](/use/requirements#typical-production-requirements): sizing, and [Tested setups](/learn/tested-setups) for what was tested and what wasn't.
5. [Backup and restore](/registry/configure/backup-and-restore) and [Environment variables](/registry/configure/environment-variables).
6. [Troubleshooting](/use/troubleshooting): health checks and the common fixes.

## Wallet and verifier integrator

Issue credentials to wallets, and verify what they present.

1. [Standards and interoperability](/learn/standards-and-interoperability#wallet-protocols): the OpenID4VCI and OpenID4VP profile Sunbird RC implements, and the [wallets tested so far](/learn/standards-and-interoperability#wallets-tested).
2. Run the OID4VC service: the `oid4vc` profile of the [Credentials](/credentials/install/docker-compose) or [Registry](/registry/install/docker-compose#wallets-openid4vci-and-openid4vp) setup.
3. [Wallet integration](/credentials/wallets/wallet-integration): the issuer and verifier flows, how the OID4VC service works, and the compatibility flags.
4. The [OID4VC service API](/credentials/api-reference/oid4vc-service-api): every request, step by step.

## Already running Sunbird RC

Move to the current releases: Registry {{version:registry}} and Credentials {{version:credentials}}.

1. [What's new](/use/releases): the latest releases, and which work together.
2. [Upgrading](/use/upgrading): what changed, compatibility and the upgrade steps.
3. The release notes: [Registry](/registry/releases) and [Credentials](/credentials/releases).
