---
title: "How it works"
description: "How users, issuers, holders and verifiers move through Sunbird RC, from onboarding to verification."
---

# How it works

How users, [issuers](/help/terminology#issuer), [holders](/help/terminology#holder) and [verifiers](/help/terminology#verifier) move through Sunbird RC, from onboarding to verification.

<WorkflowDiagram />

The full flow runs from a trusted record to a verified credential. Each step is handled by one of Sunbird RC's two components:

| Step                        | Component                                                            |
| --------------------------- | -------------------------------------------------------------------- |
| Registration and onboarding | Registry                                                             |
| Credential issuance         | Credentials                                                          |
| Credential storage          | Holder's [wallet](/help/terminology#wallet) (not part of Sunbird RC)                             |
| Credential verification     | Verifier, using Credentials APIs or any standards-compliant verifier |

You can start at either component. If you use the Registry, records flow from it into issuance. If you only use Credentials, issuance starts from your existing [system of record](/help/terminology#system-of-record) instead.

The diagram's four steps, in more detail:

:::: steps
::: step
### Registration and onboarding (Registry, optional)

Users join a registry in one of three ways:

* Self-registration
* Registration by invitation
* Integration with an existing registry or system, such as an HRMS

A record can then be [attested](/help/terminology#attestation): someone the schema names reviews a claim about it and approves or rejects it (see [Attestation policies](/registry/schemas/attestation-policies)). Skip this step if your records already live in another system.
:::

::: step
### Credential issuance (Credentials)

The [issuer](/help/terminology#issuer) creates the credential from a trusted record and has it digitally signed with a key that only the issuer can use. The record comes from the Registry, which has the credential issued when an entity is created (with [Signature V2](/help/terminology#signature-v1-and-v2)), or from your own [system of record](/help/terminology#system-of-record), which calls the Credentials APIs (see [Issue from your own system](/credentials/guides/issue-from-your-system)). The format is chosen per credential: JSON-LD (`ldp_vc`), JWT (`jwt_vc_json`) or SD-JWT (`vc+sd-jwt`); mdoc (`mso_mdoc`) is experimental.

The signature is made with the issuer's private key, held in [Vault](/help/terminology#vault) by the Identity service, so verifiers can confirm the credential hasn't been altered since it was issued. Verifiers get the issuer's public key from its [DID](/help/terminology#did) document, which the credential's proof refers to.
:::

::: step
### Credential storage (Holder)

The [holder](/help/terminology#holder) keeps the credential in a [wallet](/help/terminology#wallet), an eLocker or other storage they control. A standards-based wallet receives it directly from an offer, over OpenID4VCI (see below); otherwise the holder downloads it, as JSON, or as a PDF or HTML document rendered from the schema's template (which can carry a QR code). The wallet isn't part of Sunbird RC.
:::

::: step
### Credential verification (Verifier)

The holder presents the credential to a [verifier](/help/terminology#verifier), such as a potential employer: as a QR code to scan, a file, or from a wallet over OpenID4VP (see below). The verifier checks it with the Credentials verify API, the OID4VC service, or any standards-compliant verifier. Checking the issuer's signature confirms the credential hasn't been tampered with. Checking its status confirms it hasn't been revoked: the Credentials verify API looks it up by credential id. A [status list](/help/terminology#status-list) would let anyone check without asking the issuer, but status lists don't work in v2.1.0.1 (see [Revocation](/credentials/architecture/technical-specification#revocation)).
:::
::::

## Wallet-based flows

The optional [OID4VC service](/help/terminology#oid4vc-service) lets standards-based [wallets](/help/terminology#wallet) receive and present credentials without a Sunbird-specific SDK. It implements the [OpenID4VCI](/help/terminology#openid4vci) pre-authorized code flow and [OpenID4VP](/help/terminology#openid4vp) with [DCQL](/help/terminology#dcql), at mixed draft levels, and only some wallets have been tried (see [Standards and interoperability](/learn/standards-and-interoperability#wallet-protocols)).

:::: tabs
== Issuance (OpenID4VCI)

The issuer's system creates an offer, shown to the holder as a QR code or link. The wallet fetches the offer, exchanges its single-use pre-authorized code for an access token and a nonce, proves it holds a key by signing that nonce, and receives the signed credential straight into its storage. Any of the formats can be offered: JSON-LD, JWT, SD-JWT, or mdoc (experimental).

== Verification (OpenID4VP)

The verifier's system creates a presentation request with a DCQL query for the claims it needs, shown as a QR code. The wallet returns a presentation signed with the holder's key: SD-JWT and mdoc credentials disclose only the requested claims, and the other formats are presented whole. The OID4VC service checks the holder's signature and nonce, each credential's issuer signature, that it's bound to the holder, and that the disclosed claims satisfy the query; the verifier's system then reads the result.

In v2.1.0.1 the revocation check can't see revocations, because no credential gets a status list entry, so a revoked credential still passes (see [What the checks cover](/credentials/wallets/wallet-integration#verifier-flow)).
::::

**Next:** the [Registry architecture](/registry/architecture/high-level-architecture) and [Credentials architecture](/credentials/architecture/high-level-architecture), then [Standards and interoperability](/learn/standards-and-interoperability). Other reading paths: [Where to start](/learn/where-to-start).
