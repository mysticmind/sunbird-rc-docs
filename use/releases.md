---
title: "What's new"
---

# What's new

Registry and Credentials are both released from `sunbird-rc-core`, with the same version. The latest release is
`{{version:registry}}`; for what comes next, see the [Roadmap](/learn/roadmap#next).

| Product | Latest release | Released |
| --- | --- | --- |
| Registry | [`{{version:registry}}`](/registry/releases/{{version:registry}}) | 22 December 2026 |
| Credentials | [`{{version:credentials}}`](/credentials/releases/{{version:credentials}}) | 22 December 2026 |

Use a Registry release with a Credentials release it is listed with:

{{version-compatibility}}

## v2.2.0: Status lists, key providers and OpenID4VCI 1.0

**Released 22 December 2026** · Tagged `v2.2.0` · Registry and Credentials

* **Status:** published status lists that work (opt-in), suspension, and reasons for each change.
* **Keys and proofs:** Vault Transit, Azure Key Vault or your own key provider; W3C Data Integrity proofs.
* **Wallets:** transaction codes, sign-in with your OpenID Connect provider, `dc+sd-jwt`, and Presentation Exchange.
* **Known problem:** wallets [can't collect credentials](/credentials/wallets/wallet-integration#known-problem) from pre-authorized offers. Stay on v2.1.0 if you use them.
* **Registry:** no code changes, but the Claims service [needs a new setting](/registry/releases/v2.2.0) to start.

::: card
[Registry v2.2.0](/registry/releases/v2.2.0)
:::

::: card
[Credentials v2.2.0](/credentials/releases/v2.2.0)
:::

## v2.1.0: Standards-based wallet interoperability

**Released 10 August 2026** · Tagged `v2.1.0` · Registry and Credentials

The first feature release since v2.0.2 (August 2024); every service was updated.

* **Wallets:** the new `oid4vc-service` speaks OpenID4VCI (pre-authorized code flow) and OpenID4VP (DCQL), so standards-based wallets work with no Sunbird-specific integration.
* **Formats and keys:** W3C VC Data Model 2.0; EC P-256 keys for ES256 on `jwt_vc_json`, `vc+sd-jwt` and `mso_mdoc` (experimental).
* **Status lists:** off by default, and they don't work in v2.1.0.
* **Security:** fixes for known CVEs.

::: card
[Credentials v2.1.0](/credentials/releases/v2.1.0)
:::

::: card
[Registry v2.1.0](/registry/releases/v2.1.0)
:::

::: info
Older releases these pages don't cover (`v1.0.1`, the `v2.0.0` release candidates, `v2.0.1` and `v2.0.2`) have their notes on [GitHub](https://github.com/Sunbird-RC/sunbird-rc-core/releases).
:::

