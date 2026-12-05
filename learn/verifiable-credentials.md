---
title: "Verifiable credentials explained"
description: "What verifiable credentials are, the problems they solve, the roles and parts involved, and how they differ from other digital credentials and QR codes."
---

# Verifiable credentials explained

What [verifiable credentials](/help/terminology#verifiable-credential) are, the problems they solve, and how they work. For where they are used, see
[Use cases](/learn/use-cases#verifiable-credentials).

A verifiable credential (VC) is a digitally signed set of claims about someone or something: a degree, a licence, an ID, a vaccination. A verifier can check who issued it and that it hasn't changed, without contacting the issuer's office. One widely used example is the COVID-19 vaccination certificate issued with DIVOC, which runs on Sunbird RC.

## The problem

Paper and PDF credentials are:

* **Slow to check:** each one is verified by hand, which takes longer when several are needed.
* **Easy to forge:** today's tools make fakes that look authentic.
* **Over-shared:** the holder shows the whole document, even what the verifier doesn't need.

Verifiable credentials address all three: checks are automatic, any change breaks the signature, and selective-disclosure formats such as SD-JWT let the holder share only the claims asked for.

## Roles

```mermaid
flowchart LR
    Issuer["<b>Issuer</b><br/>signs and issues"]
    Holder["<b>Holder</b><br/>keeps and presents"]
    Verifier["<b>Verifier</b><br/>requests and checks"]
    VDR[("Verifiable<br/>Data Registry")]

    Issuer -- issue --> Holder
    Holder -- present --> Verifier
    Issuer -. write .-> VDR
    VDR -. read .-> Verifier

    classDef role fill:#dbe8f6,stroke:#4a7bab,color:#1d1d1f
    classDef registry fill:#fbeaa5,stroke:#b8962e,color:#1d1d1f
    class Issuer,Holder,Verifier role
    class VDR registry
```

*Adapted from a diagram by Daniel H Hardman, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0), via Wikimedia Commons*

| Role | What it does | Examples |
| --- | --- | --- |
| **[Issuer](/help/terminology#issuer)** | Signs claims and issues credentials | A government issuing national IDs, a university issuing degrees, an employer issuing experience letters |
| **[Holder](/help/terminology#holder)** | Keeps credentials and presents them | Students, employees, citizens |
| **Subject** | The entity the claims are about; often the holder | A child whose parent holds the credential, a pet |
| **[Verifier](/help/terminology#verifier)** | Requests credentials and checks them | Employers, event organisers, universities |
| **Verifiable data registry** | Publishes what verification needs: identifiers and keys, [credential schemas](/help/terminology#credential-schema), [revocation](/help/terminology#revocation) status | In Sunbird RC, the Identity, Credential Schema and Credentials services |

## Components

1. **Metadata:** the credential's id, type, issuer, and issue and expiry dates.
2. **Claims:** statements about the subject, such as vaccination details or a degree.
3. **Proof:** the issuer's digital signature over the rest, showing who issued it and that nothing has changed.

## Benefits

<VcBenefits />

With Sunbird RC, some of these depend on how you set it up:

* **Shareable:** verifiers outside your deployment can check a credential only when the issuer uses a `did:web` DID; the default `did:rcw` is checked through your deployment (see [How it works](/learn/how-it-works)).
* **Offline:** the default QR code holds a link to the verify endpoint, so checking it needs a connection; set `QR_TYPE=W3C_VC` to put the signed credential in the QR code itself.
* **Privacy preserving:** only SD-JWT and mdoc disclose just the claims asked for; other formats are shared whole.

## Digital vs verifiable credentials

| | Digital credential (PDF, image) | Verifiable credential |
| --- | --- | --- |
| **Authenticity** | Hard to check | Signed: the issuer's key proves who issued it and that it's unchanged |
| **Portability** | Often tied to one platform | Standard formats, checked across systems |
| **Fraud** | Easy to forge or alter | Tampering breaks the signature |

## QR code vs verifiable QR code

| | Ordinary QR code | Verifiable QR code |
| --- | --- | --- |
| **Holds** | Usually a link | The signed credential itself |
| **Trust** | Only as good as the link, which can be swapped | The signature is checked on scan |
| **Reading** | Any scanner | Any scanner reads it; checking it needs software that verifies signatures |

In Sunbird RC, the QR code on a rendered credential holds a link to the credential's verify endpoint by default; set `QR_TYPE=W3C_VC` to embed the whole signed credential instead. See [QR codes and rendering](/learn/standards-and-interoperability#qr-codes-and-rendering).
