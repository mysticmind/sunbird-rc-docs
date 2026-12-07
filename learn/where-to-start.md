---
title: "Where to start"
description: "A short reading path for each audience: decision-makers and programme owners, architects and implementation teams, and developers and technology teams."
---

# Where to start

A short path through the docs for each audience, in the order to read it. Want to see it working first? Try the [presentation sandbox and demos](/learn/use-cases#demo-walkthroughs), or [run it yourself](/use/getting-started).

New to the terms (issuer, holder, DID, attestation, OpenID4VCI)? The [Glossary](/help/terminology) explains each, and pages link a term there the first time they use it.

## Decision-makers and programme owners

Decide whether Sunbird RC fits your programme.

1. [Overview](/learn/overview): what it enables, and how you can adopt it one step at a time. New to the ideas? [Registries explained](/learn/registries) and [Verifiable credentials explained](/learn/verifiable-credentials) cover the basics.
2. [Use cases](/learn/use-cases) and [Adopters](/learn/adopters): where it applies, demo walkthroughs, and who runs it today.
3. [Core capabilities](/learn/core-capabilities): what Registry and Credentials do, and the status of each capability.
4. [What you get and what you build](/learn/what-you-get-and-what-you-build): what Sunbird RC covers, and what your programme still needs.
5. [Security and privacy](/learn/security-and-privacy): how data and keys are protected, and what stays your responsibility.
6. [Roadmap](/learn/roadmap): what comes next.

## Architects and implementation teams

Design how Sunbird RC fits your systems, then run it.

1. [How it works](/learn/how-it-works), then the [Registry architecture](/registry/architecture/high-level-architecture) and [Credentials architecture](/credentials/architecture/high-level-architecture): the services, the flows between them, and what each needs.
2. [Standards and interoperability](/learn/standards-and-interoperability): the formats, proofs, DIDs and wallet protocols it implements, and what it doesn't.
3. [What you get and what you build](/learn/what-you-get-and-what-you-build) and [Security and privacy](/learn/security-and-privacy): where Sunbird RC stops and your work starts.
4. [Get started](/use/getting-started): which setup you need. Production: on one server, the Docker Compose [Registry](/registry/install/docker-compose#production) or [Credentials](/credentials/install/docker-compose#production) section; across several nodes or at national scale, [Kubernetes (Helm)](/use/kubernetes).
5. [Requirements](/use/requirements) and [Tested setups](/learn/tested-setups): sizing, and what was tested and what wasn't.
6. Operate: [Environment variables](/registry/configure/environment-variables), [Backup and restore](/registry/configure/backup-and-restore) and [Troubleshooting](/use/troubleshooting).

**Already running Sunbird RC?** See [What's new](/use/releases) for Registry {{version:registry}} and Credentials {{version:credentials}}, then [Upgrading](/use/upgrading).

## Developers and technology teams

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

**With wallets**: issue to wallets and verify what they present.

1. Run the OID4VC service: the `oid4vc` profile of the [Credentials](/credentials/install/docker-compose) or [Registry](/registry/install/docker-compose#wallets-openid4vci-and-openid4vp) setup.
2. [Wallet integration](/credentials/wallets/wallet-integration): the issuer and verifier flows, the compatibility flags, and the [wallets tested so far](/learn/standards-and-interoperability#wallets-tested).
3. The [OID4VC service API](/credentials/api-reference/oid4vc-service-api): every request, step by step.

For complete applications to learn from, see the [reference implementations](https://github.com/Sunbird-RC/sunbird-rc-reference-implementations).
