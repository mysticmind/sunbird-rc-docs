---
title: "Core capabilities"
description: "What Sunbird RC can do out of the box, with Registry and Credentials, used on their own or together."
---

# Core capabilities

What Sunbird RC can do out of the box, with Registry and Credentials, used on their own or together.

<CoreCapabilities />

Sunbird RC is one open-source package with two components, **Registry** and **Credentials**. You can use either one on its own, or both together. This page lists what each component can do and the status of each capability.

## Status labels

Every capability on this site carries one of these labels.

{{capability-statuses}}

## Capability matrix

Each capability's status, and the release it arrived in where that is recent. The labels are explained under [Status labels](#status-labels).

For the standards behind these capabilities, and what Sunbird RC doesn't implement, see [Standards and interoperability](/learn/standards-and-interoperability).

{{capabilities}}

## Registry

A governing body or authority can build a registry that acts as a **single source of truth**.

1. **Define schema as per policy**
   * **Fields and field types:** Create new fields in the registry to store specific types of information, and specify the type of data each field accepts. For example, a student registry might define fields for student name, father's name, mother's name, school name and age, with the age field accepting only numbers.
   * **Field-level privacy:** Set different levels of privacy for different fields based on how sensitive their data is. For example, in a patient registry, fields containing health information can be restricted to authorized healthcare professionals, while less sensitive fields such as demographics are available to a wider range of users.
   * **[Consent](/help/terminology#consent) framework** at schema level
2. **Create entities**
   * Bulk invite or onboard users via CSV
   * Link to external systems
   * Let users self-register
   * Decide, at field level, who can view the content
3. **Define ownership**
   * Define which entities can log in and how authorization is handled
4. **Discovery**
   * Control the visibility of discovery attributes through access control mechanisms such as consent-based sharing. Users can mark each discovery attribute as **public** (visible to all users), **private** (visible only to the user) or **consent-based** (visible to selected users or groups based on their consent).
5. **[Attestation](/help/terminology#attestation) and claim workflows**
   * Tenants (users) can define an add-on workflow, customizing its steps to suit their needs, and configure whether claims are approved automatically or manually.
   * Attestation can run on an internal system like Sunbird RC, or on an external system the tenant connects to.
   * Claims can go through multi-level attestation: reviewed by multiple parties or levels of approval.
   * Define validity
6. **Consent**
   * **Grant or revoke consent:** Receive consent requests and grant or revoke access.
   * Consent auditing
7. **Analytics**
   * Basic analytics for registries

## Credentials

1. **Issuance services**
   * W3C [verifiable credentials](/help/terminology#verifiable-credential), using the VC Data Model 1.1 or 2.0 context
   * Formats: `ldp_vc` (JSON-LD with an Ed25519Signature2020, Ed25519Signature2018 or RsaSignature2018 proof, the default), `jwt_vc_json` and `vc+sd-jwt`, chosen per credential at issuance; `mso_mdoc` is experimental
   * Revoke credentials (there is no update or suspend)
   * Credential ids generated as [DIDs](/help/terminology#did) (`did:rcw:<uuid>` by default)
2. **Verification**
   * Anyone can verify a credential's signature. Whether it was revoked can be checked only through the issuing deployment, by verifying it by id (see [Revocation](/help/terminology#revocation) status below).
   * [Holders](/help/terminology#holder) share credentials with a [verifier](/help/terminology#verifier) by consent, from their own [wallet](/help/terminology#wallet).
3. **Revocation status**
   * By default, revoking marks the credential revoked in the service's database. Verifying by id (`GET /credentials/{id}/verify`) reports it; verifying a presented credential (`POST /credentials/verify`) does not, so a verifier holding only the credential can't tell it was revoked.
   * A RevocationList2020 [status list](/help/terminology#status-list) (`STATUS_LIST_ENABLED=true`) is meant to let verifiers holding only the credential check it, but it doesn't work in v2.1.0.1: no credential gets a status entry. See [Revocation and status](/learn/standards-and-interoperability#revocation-and-status).
4. **Digital wallet interoperability (opt-in)**
   * Credentials implements [OpenID4VCI](/help/terminology#openid4vci) and [OpenID4VP](/help/terminology#openid4vp) through the [OID4VC service](/help/terminology#oid4vc-service), so holders can use standards-compliant wallets to hold and present their credentials. The OID4VC service is optional and is enabled separately.

:::: tabs
== Fetch and store credentials

* **Issuance via OpenID4VCI**: the [issuer](/help/terminology#issuer) publishes a credential offer, the wallet resolves it, exchanges a pre-authorized code for a token, then proves key possession (nonce + PoP) to fetch the credential.
* Only the **pre-authorized code** flow is supported: no authorization code flow, and no transaction code (PIN).
* Metadata and offers follow the newer drafts (`credential_configurations_supported`, a nonce endpoint), while credential requests and responses use the earlier single `proof` and `credential` shapes rather than the `proofs` and `credentials` of OpenID4VCI 1.0. A draft-13 compatibility mode (`DRAFT13_COMPAT_MODE=true`) serves wallets on the older draft.
* The deferred issuance and notification endpoints are placeholders: credentials are always issued immediately, and notifications are only logged.
* **Formats:** `ldp_vc`, `jwt_vc_json`, `vc+sd-jwt`; `mso_mdoc` is experimental
* Standard `.well-known` discovery endpoints: no custom wallet integration needed.

== Share with consent

* **Presentation via OpenID4VP**: the verifier describes the claims it needs via [DCQL](/help/terminology#dcql) (Presentation Exchange is not supported), and the wallet fetches the request object and returns a `vp_token` by `direct_post`.
* Request objects are signed by default, with the verifier's DID (`VERIFIER_DID`, or a `did:web` issuer DID); the docs' setups send them unsigned (`OID4VP_SIGN_REQUEST=false`).
* **Consent is enforced at the wallet**: the holder decides what to disclose against the query; there is no blanket handover.
* The verifier polls the presentation status to confirm what was shared.
::::

## Using Registry and Credentials together

When both components are deployed, a registry can issue verifiable credentials from its own records. Registry's signing and DID features ([Signature V2](/help/terminology#signature-v1-and-v2)) are provided by the Credentials services, and the registry can also hand credentials to wallets through the OID4VC service.

## In development

### Authority Service {{status:authority-service}}

::: warning
**In Development.** The Authority Service is not part of any Sunbird RC release yet. Its design, APIs and behaviour may change. Don't use it in production.
:::

**What it is.** The Authority Service is a small, reusable, **domain-neutral** administrative layer that sits in front of Sunbird RC. It provides multi-tenant access control, configuration, and a lightweight record-review workflow for any registry entity, without encoding business logic specific to a particular sector (agriculture, education, etc.).

**Why it exists.** Sunbird RC already supports per-record ownership, login, field-level privacy, consent and attestation workflows. What it doesn't provide is **multi-tenancy**: a way for each organisation's administrators to manage only their own registries and records. The Authority Service adds that layer, so multiple organisations can share one instance safely, with a basic review step before a record is treated as trustworthy.

**Core model.**

```
Authority → Registry → Credential Profile → Credential
```

Definitions of each level, and how they map to existing Sunbird RC concepts such as registry schemas and [credential schemas](/help/terminology#credential-schema), will be added here.

**Where it fits.** The Authority Service sits in front of Sunbird RC and works across both components. Whether it is optional, and how it is used alongside direct calls to the Registry and Credentials APIs, is being confirmed.

**Status and scope.** Not included in any release. The target release and first-release scope are being confirmed; see the [Roadmap](/learn/roadmap). Follow progress on [GitHub Discussions](https://github.com/orgs/Sunbird-RC/discussions).

## Core Registry Verbs

<CoreVerbs />
