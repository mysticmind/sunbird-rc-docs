---
title: "Verifiable credentials explained"
description: "What verifiable credentials are, the problems they solve, the roles and components involved, and how they differ from other digital credentials and QR codes."
---

# Verifiable credentials explained

What [verifiable credentials](/help/terminology#verifiable-credential) are, the problems they solve, and how they work. For where they are used, see
[Use cases](/learn/use-cases#verifiable-credentials).

Verifiable Credentials are the future of identity documents, academic achievements, licenses, employment, associations and more. They are digital and cryptographically secured versions of both paper based and digital credentials that can be presented across the ecosystem as a proof.

Verifiable credentials enable the organizations to instantly verify the authenticity of any credential presented to them. This eliminates the need for manual verification processes which can be time consuming and prone to errors. Verifiable credentials also make it easier for the individuals to prove their identity or qualifications etc. in a secure manner without having to provide physical documents or sensitive personal data.

Verifiable Credentials serve as a robust “instrument of trust”, & are independently verifiable, along with supplemental capabilities like multi-lingual extensions & multimodal outputs i.e., both, paper & digital forms - thus cutting through the digital divide.

One widely used example is the COVID-19 vaccination certificate, issued with DIVOC, which runs on Sunbird RC.

## The problem

There are multiple issues with our traditional verification process. The traditional verification process is becoming increasingly difficult to manage due to its complexity and time-consuming nature. It requires the [holder](/help/terminology#holder) to show the entire credential resulting in exposing the personal information which is not even required to be shared. It can be a lengthy process to manually verify the authenticity of the document, especially in cases where multiple documents are needed for authentication.

With the advancement of technology, it is now easier than ever to create fake documents that appear authentic. This makes it difficult for individuals and organizations to trust the authenticity of any physical certificate or document they receive.

The consequences of forging physical certificates and documents can be dire, as they can lead to misuse of data, manipulation of records, frauds, scams, identity thefts and other criminal activities.

To resolve the aforementioned challenges, Verifiable Credentials play a crucial role and offer several benefits:

* Verifiable Credentials help in automation, reducing time, effort, and cost. The information that a physical credential contains can also be represented by a verifiable credential.
* Verifiable credentials are more tamper-evident and reliable than physical credentials.
* They can be issued quickly and can be instantly presented to the organizations for the verification.
* Verifiable Credentials support privacy: with selective-disclosure formats such as SD-JWT, users can choose which attributes to disclose.
* They can be verified instantly by anyone who supports the same standards.

These benefits contribute to a more efficient and secure verification process, alleviating the issues associated with traditional methods.

## Roles

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 300}}}%%
flowchart LR
    Issuer["<b>Issuer</b><br/>digitally signs<br/>attestations; packages<br/>and gives credentials<br/>to the Holder"]
    Holder["<b>Holder</b><br/>manages credentials;<br/>uses them to create<br/>presentations of proof<br/>for Verifiers"]
    Verifier["<b>Verifier</b><br/>requests proof;<br/>verifies that issuer<br/>attestations satisfy<br/>requirements"]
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

The Key roles involved in the Verifiable Credentials ecosystem are:

**Holder:** Someone who owns the credentials as a proof and is responsible for generating presentations from them. Examples include students, employees, citizens, customers, parents of a children etc.

**[Issuer](/help/terminology#issuer):** A legal entity responsible for asserting claims about the holder or the subject about a verifiable event by issuing a verifiable credential to a holder. Few examples of issuers include government issuing national ID to the citizens, Universities issuing degrees to the students and employers issuing experience certificate to the employees.

**Subject:** An entity about which the verifiable claim is being made. For example: children, student, a pet etc.

**[Verifier](/help/terminology#verifier):** An entity who is responsible for verifying an issued credentials. Few examples include employers, event organizers, universities etc.

**Verifiable Data Registry:** This refers to a role that a system may perform by mediating the creation and verification of identifiers, keys, and other relevant data, such as verifiable [credential schemas](/help/terminology#credential-schema), [revocation](/help/terminology#revocation) registries, issuer public keys, and so on, which may be required to use verifiable credentials.

## Components

There are 3 main components of Verifiable Credentials:

1. **Credential Metadata:** A credential metadata consists of credential identifier and information to describe the properties of the credentials, such as certificate ID. It is cryptographically signed by an issuer.
2. **Claim:** A claim is an assertion made about a subject. It describes a quality or qualities, property or properties of a subject which establish its existence and uniqueness, such as vaccination details, government IDs etc.
3. **Proof:** A proof provides the information about the issuer of verifiable credentials,proving the authenticity of the issued credentials, such as issuer details, date of issue, time stamp, signature, etc

## Benefits

<VcBenefits />

Verifiable credentials offer several benefits over traditional forms of identity and credential verification:

1. **Shareable:** Verifiable credentials can be easily shared across different platforms and systems, making them highly interoperable. This means that they can be used across different organizations and contexts and can be integrated with other digital systems and services.
2. **Privacy preserving:** With selective-disclosure formats such as SD-JWT, individuals can share only the specific information needed for a particular transaction, rather than sharing their entire identity or personal information. This reduces the risk of identity theft and enhances privacy.
3. **Improved security**: Verifiable credentials are tamper-evident and cryptographically secure, making them much harder to forge or falsify. This reduces the risk of fraud and ensures that the information being verified is accurate.
4. **Instantly Verifiable**: Verifiable credentials can be easily verified by third parties, reducing the need for manual verification processes that are time-consuming and expensive. This can lead to increased efficiency and cost savings.
5. **Greater control & data ownership:** Individuals have greater control over their own data with verifiable credentials. They can choose which information to share, with whom, and for how long. This puts individuals in control of their own data and reduces the risk of data breaches or misuse.
6. **Interoperability:** Verifiable credentials are designed to be interoperable across different systems and platforms. This means that credentials issued by one organization can be verified by another that supports the same standards. This increases the usefulness and adoption of verifiable credentials.

## Digital vs verifiable credentials

| Digital Credentials                                                                                                                                                                                                  | Verifiable Credentials                                                                                                                                                                                                                             |
| -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| A digital credential is a digital representation of a qualification, achievement, or other form of evidence of learning or experience. It can be used to demonstrate a person's skills, knowledge, and achievements. | A verifiable credential is a type of digital credential that is designed to be shared and verified in a secure and decentralized manner. These are issued by trusted entities & include cryptographic proof that they have not been tampered with. |
| Digital credentials are not always verifiable. They may be issued in a format that is difficult to verify, such as a PDF or image file.                                                                              | Verifiable credential includes a digital signature that enables anyone to verify its authenticity and integrity.                                                                                                                                   |
| Digital credentials may be shareable, but they are often tied to a specific platform or system thus make it difficult to share across the platforms.                                                                 | Verifiable credentials can be easily shared and verified across different platforms and systems, making them highly interoperable.                                                                                                                 |
| Digital credentials may be vulnerable to fraud or tampering. Thus, there are high chances of forgery and documentation fraud.                                                                                        | Verifiable credentials, on the other hand, are designed to be secure and tamper-proof, using cryptographic methods to ensure their authenticity.                                                                                                   |

## QR code vs verifiable QR code

A QR code, short for Quick Response code, is a two-dimensional barcode that can be scanned by a QR code reader or smartphone camera to retrieve information.

QR codes can contain various types of data, such as website URLs, text, email addresses, phone numbers, and more.

QR codes are widely used in marketing, advertising, and other industries as a way to quickly provide information to customers or users. They are also used for contactless payment systems, where customers can scan a QR code to make a payment without physically swiping or inserting a credit or debit card.

QR codes are easy to create and can be printed on a paper, plastic, and metal. They can also be displayed on electronic screens, such as smartphones, tablets, and computer monitors.

| Normal QR Code                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         | Verifiable QR code                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| A normal QR Code is a two-dimensional barcode that contains information that can be read using a QR code scanner or a smartphone camera. This information is usually a website URL.                                                                                                                                                                                                                                                                                                                                                                                                                                                                    | A signed QR code encodes the verifiable data set or information within the QR itself, rather than on any website.                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| QR codes are susceptible to tampering and alteration, making the verification process untrustworthy and vulnerable to hacking.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         | Verifiable QR codes use digital signatures to ensure the authenticity and integrity of the data/information contained within them. When a verifiable QR code is scanned, the digital signature is verified to ensure that the data/information has not been altered or tampered with. This makes them more secure and trustworthy than normal QR code.                                                                                                                                                                                                                                  |
| QR codes are a quick and convenient way to share information such as website details, contact details etc.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             | Verifiable QR codes are used when the security and integrity of the data are of utmost importance. They are typically used for sensitive data, such as personal identification details, financial information, and medical records.                                                                                                                                                                                                                                                                                                                                                     |
| Normal QR codes can be read by most QR code scanners or smartphone cameras, ensuring broad compatibility across different devices and platforms                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        | Verifiable QR codes can still be read by most QR code scanners or smartphone cameras, maintaining compatibility across different devices and platforms. However, the verification process may require specific software or systems capable of validating the digital signatures.                                                                                                                                                                                                                                                                                                        |
| Normal QR codes may contain digital credentials, which are digital representations of qualifications, achievements, or evidence of learning or experience. These credentials can be embedded within the QR code to provide information about the individual's skills, knowledge, or accomplishments. However, it's important to note that digital credentials in normal QR codes lack the built-in mechanisms for verification and cryptographic proof found in verifiable QR codes. As a result, the authenticity and integrity of the digital credentials within normal QR codes may be more difficult to ascertain compared to verifiable QR codes. | Verifiable QR codes contain verifiable credentials, which are digital representations of qualifications, achievements, or evidence of learning or experience. These credentials are securely embedded within the QR code and include cryptographic proof of their authenticity. Verifiable credentials are issued by trusted entities and can be easily shared and verified across different platforms and systems. The presence of verifiable credentials in verifiable QR codes enhances their trustworthiness and ensures that the information contained within them can be reliably verified. |

In Sunbird RC, the QR code on a rendered credential holds a link to the credential's verify endpoint by default; set `QR_TYPE=W3C_VC` to embed the whole signed credential instead. See [QR codes and rendering](/learn/standards-and-interoperability#qr-codes-and-rendering).
