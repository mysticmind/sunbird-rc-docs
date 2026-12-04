---
title: "What's new"
---

# What's new

Registry and Credentials each have their own release line, both released from `sunbird-rc-core`. A full release
covers both products; a patch release covers only the one it changes, so the latest versions can differ.

| Product | Latest release | Released |
| --- | --- | --- |
| Registry | [`{{version:registry}}`](/registry/releases/{{version:registry}}) | 10 August 2026 |
| Credentials | [`{{version:credentials}}`](/credentials/releases/{{version:credentials}}) | 27 November 2026 |

Use a Registry release with a Credentials release it is listed with:

{{version-compatibility}}

## v2.1.0.1: Credentials patch

**Released 27 November 2026** · Tagged `v2.1.0.1` · Credentials only

The Identity service creates keys only for DIDs that sign, and credential, status list and schema ids are created
without DID documents by default. This is a behaviour change: `RESOLVABLE_CREDENTIAL_IDS` and `RESOLVABLE_SCHEMA_IDS`
bring the DID documents back. It runs with Registry `v2.1.0`, and there is no GitHub release for this tag.

::: card
[Credentials v2.1.0.1](/credentials/releases/v2.1.0.1)
:::

## v2.1.0: Standards-based wallet interoperability

**Released 10 August 2026** · Tagged `v2.1.0` · Registry and Credentials

v2.1.0 is the first feature-bearing release of Sunbird RC in roughly two years (the last was v2.0.2 in August 2024), with v2.0.3 a maintenance release in between. It is both a major feature release and a platform-wide upgrade: every service in the repository has been touched, either to add the new capability or to bring its runtime and dependency tree up to date.

The headline is **OpenID Connect for Verifiable Credentials**. A new `oid4vc-service` makes the platform speak OpenID4VCI for issuance (pre-authorized code flow) and OpenID4VP for presentation (DCQL queries), so a wallet that supports them can receive a credential from a Sunbird RC deployment and present it back to a Sunbird RC verifier, with no Sunbird-specific integration on the wallet side.

The release also adds support for the W3C Verifiable Credentials Data Model 2.0, status list support in the credentials service (off by default; it doesn't work in v2.1.0.1), EC P-256 keys for ES256 signatures on `jwt_vc_json`, `vc+sd-jwt` and `mso_mdoc` credentials, and fixes for known CVEs.

::: card
[Credentials v2.1.0](/credentials/releases/v2.1.0)
:::

::: card
[Registry v2.1.0: latest Registry release](/registry/releases/v2.1.0)
:::

::: info
Older releases these pages don't cover (`v1.0.1`, the `v2.0.0` release candidates, `v2.0.1` and `v2.0.2`) have their notes on [GitHub](https://github.com/Sunbird-RC/sunbird-rc-core/releases).
:::

