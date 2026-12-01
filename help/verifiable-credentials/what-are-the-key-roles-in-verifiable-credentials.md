---
title: "What are the key roles in Verifiable Credentials?"
---

# What are the key roles in Verifiable Credentials?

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

<p class="rc-legend"><span class="rc-credit">Adapted from a diagram by Daniel H Hardman, <a href="https://creativecommons.org/licenses/by-sa/4.0">CC BY-SA 4.0</a>, via Wikimedia Commons</span></p>

The Key roles involved in the Verifiable Credentials ecosystem are:

**Holder:** Someone who owns the credentials as a proof and is responsible for generating presentations from them. Examples include students, employees, citizens, customers, parents of a children etc.

**Issuer:** A legal entity responsible for asserting claims about the holder or the subject about a verifiable event by issuing a verifiable credential to a holder. Few examples of issuers include government issuing national ID to the citizens, Universities issuing degrees to the students and employers issuing experience certificate to the employees.

**Subject:** An entity about which the verifiable claim is being made. For example: children, student, a pet etc.

**Verifier:** An entity who is responsible for verifying an issued credentials. Few examples include employers, event organizers, universities etc.

**Verifiable Data Registry:** This refers to a role that a system may perform by mediating the creation and verification of identifiers, keys, and other relevant data, such as verifiable credential schemas, revocation registries, issuer public keys, and so on, which may be required to use verifiable credentials.
