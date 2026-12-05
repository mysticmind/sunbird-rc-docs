---
title: "What's new"
---

# What's new

Registry and Credentials each have their own release line, both from `sunbird-rc-core`. A full release covers both;
a patch covers only the one it changes, so the latest versions can differ.

| Product | Latest release | Released |
| --- | --- | --- |
| Registry | [`{{version:registry}}`](/registry/releases/{{version:registry}}) | 10 August 2026 |
| Credentials | [`{{version:credentials}}`](/credentials/releases/{{version:credentials}}) | 27 November 2026 |

Use a Registry release with a Credentials release it is listed with:

{{version-compatibility}}

## v2.1.0.1: Credentials patch

**Released 27 November 2026** · Tagged `v2.1.0.1` · Credentials only

**Behaviour change:** the Identity service creates keys only for DIDs that sign, and credential, status list and
schema ids get no DID documents unless `RESOLVABLE_CREDENTIAL_IDS` / `RESOLVABLE_SCHEMA_IDS` is `true`. Runs with
Registry `v2.1.0`; there is no GitHub release for this tag.

::: card
[Credentials v2.1.0.1](/credentials/releases/v2.1.0.1)
:::

## v2.1.0: Standards-based wallet interoperability

**Released 10 August 2026** · Tagged `v2.1.0` · Registry and Credentials

The first feature release since v2.0.2 (August 2024); every service was updated.

* **Wallets:** the new `oid4vc-service` speaks OpenID4VCI (pre-authorized code flow) and OpenID4VP (DCQL), so standards-based wallets work with no Sunbird-specific integration.
* **Formats and keys:** W3C VC Data Model 2.0; EC P-256 keys for ES256 on `jwt_vc_json`, `vc+sd-jwt` and `mso_mdoc` (experimental).
* **Status lists:** off by default, and they don't work in v2.1.0 or v2.1.0.1.
* **Security:** fixes for known CVEs.

::: card
[Credentials v2.1.0](/credentials/releases/v2.1.0)
:::

::: card
[Registry v2.1.0: latest Registry release](/registry/releases/v2.1.0)
:::

::: info
Older releases these pages don't cover (`v1.0.1`, the `v2.0.0` release candidates, `v2.0.1` and `v2.0.2`) have their notes on [GitHub](https://github.com/Sunbird-RC/sunbird-rc-core/releases).
:::

