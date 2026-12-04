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

:::: steps
::: step
### User registration and onboarding (Registry)

Users can join a registry in three ways:

* Self-registration
* Registration via invitation
* Integration with existing registries
:::

::: step
### Verifiable credential issuance (Credentials)

The issuer creates the credential from a trusted record (a Sunbird RC Registry entry or a record from another system) and digitally signs it using a cryptographic key that only the issuer can use. The format is chosen per credential: JSON-LD (`ldp_vc`), JWT (`jwt_vc_json`) or SD-JWT (`vc+sd-jwt`); mdoc (`mso_mdoc`) is experimental.

The signature is generated with the issuer's private key and attached to the credential, so verifiers can confirm the credential hasn't been altered since it was issued. Verifiers get the issuer's public key from its [DID](/help/terminology#did) document, which the credential's proof refers to, and use it to check the signature.
:::

::: step
### Verifiable credential storage (Holder)

Once issued, the credential is stored in an eLocker, digital wallet or other digital storage controlled by the credential holder. The wallet gives the holder a secure, convenient way to manage and share their credentials with others.
:::

::: step
### Verifiable credential verification (Verifier)

When the holder presents a credential to an accepting party or verifier (such as a potential employer) the verifier checks its authenticity using cryptographic techniques. Verifying the issuer's digital signature confirms that the credential hasn't been tampered with since it was issued, and checking its status confirms it hasn't been revoked (when the issuer has enabled the [status list](/help/terminology#status-list); otherwise status can only be checked by asking the issuer by credential id).
:::
::::

## Wallet-based flows

The Credentials component also supports standards-based flows that work with **standards-based wallets**, not just a Sunbird-built one. These are provided by the optional [OID4VC service](/help/terminology#oid4vc-service).

:::: tabs
== Issuance ([OpenID4VCI](/help/terminology#openid4vci))

The issuer publishes a credential offer; the wallet resolves it, exchanges a pre-authorized code for an access token, and fetches the signed credential directly into wallet storage: a standardized, wallet-interoperable alternative to manual download.

== Verification ([OpenID4VP](/help/terminology#openid4vp))

The verifier describes the claims it needs using [DCQL](/help/terminology#dcql); the wallet returns a presentation (with `vc+sd-jwt`, disclosing only the requested claims), which the verifier checks against the issuer's public key.
::::

**Next:** the [Registry architecture](/registry/architecture/high-level-architecture) and [Credentials architecture](/credentials/architecture/high-level-architecture), then [Standards and interoperability](/learn/standards-and-interoperability). Other reading paths: [Where to start](/learn/where-to-start).
