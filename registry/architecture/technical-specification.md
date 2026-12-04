---
title: "Technical specification"
description: "Terminology, schemas, configuration, attestation, enrolment, discovery and consent for the Sunbird RC registry."
---

# Technical specification

Terminology, schemas, configuration, [attestation](/help/terminology#attestation), enrolment, discovery and [consent](/help/terminology#consent) for the Sunbird RC registry.

Feedback on the specification is welcome in the [Sunbird RC Technical Specification Feedback](https://github.com/Sunbird-RC/community/discussions/categories/sunbird-rc-technical-specification-feedback) category of GitHub Discussions.

## Terminology

The terms as this specification uses them; the [Glossary](/help/terminology) covers the rest of the docs.

| Term | Definition |
| --- | --- |
| **Data** | Electronic data of any type. It could be simple data or composite data. |
| **Database** | A software system that stores and manages data. |
| **Schema** | Machine-readable definition of data. |
| **Actor (Subject)** | A person, entity or thing that has been identified. |
| **Transaction / Interaction Data** | Data representing details of an interaction or transaction done among one or more actors within a system. |
| **SoR ([System of Record](/help/terminology#system-of-record))** | A software system that is the primary system enabling a specific set of transactions/interactions through a set of workflows and user interfaces. Identities of actors participating in these transactions/interactions may be linked to a registry. |
| **Registration** | The act of registering or enrolling an actor into a system. |
| **Claim** | A statement made by an actor which can be verified. |
| **Attestation** | The act of verifying and authorizing specific data in a digitally signed fashion by an authorized individual/entity (whose identities are typically linked to some other registries). |
| **Discovery** | The act of finding specific entries in a registry through a search/find mechanism. |
| **Assertion** | The act of verifying a claim. |
| **Consent** | Approval given by an actor to another person/system to access the actor's data for purposes of a transaction/interaction. |
| **Credential** | A digitally represented, verifiable artifact containing a qualification, achievement, milestone, fact, etc., issued to an actor so they can make claims. |
| **Registry** | An electronic registry is a system acting as a single source of truth. It houses a set of common attributes of the actor in a trustable (attested) and non-repudiable (audited) fashion, under the actor's control, enabling actors to authenticate themselves and make claims about themselves, with their consent, which can be electronically verified by third-party systems. |
| **Information Provider** | An authorized entity or person who manages a SoR to enable specific transactions/interactions among various actors. Using their systems of record, this entity provides digitally [verifiable credentials](/help/terminology#verifiable-credential), documents, certificates, transaction/interaction data, etc. back to actors. |
| **Information Users** | An entity accessing credentials/data of an actor, with the actor's consent, to make assertions and provide various services/products. |

## Workflow

```mermaid
flowchart LR
    Register(Register) --> Draft(Draft)
    Draft --> Claim(Claim)
    Claim --> Attest(Attest)
    Attest --> Attest2(Attest)
    Attest2 --> Draft
    Attest --> Artefact(Digitally<br/>Verifiable<br/>Artefact)
    Artefact --> Retired(Retired /<br/>expired)

    classDef step fill:#dbe8f6,stroke:#4a7bab,color:#1d1d1f
    class Register,Draft,Claim,Attest,Attest2,Artefact,Retired step
```

## Schema

All registries have attributes pertaining to the entity or fact in question, whether a person or a thing. A schema defines the structure and constraints of the entity. Sunbird RC schemas are JSON Schema (draft-07) documents.

In the example below, `Place` is the concept the registry stores, supporting `name`, `city`, `addressRegion` (state) and `country`.

### Example

```json
{
 "$schema": "http://json-schema.org/draft-07/schema",
 "type": "object",
 "properties": {
   "Place": {
     "$ref": "#/definitions/Place"
   }
 },
 "required": [
   "Place"
 ],
 "title": "Place",
 "definitions": {
   "Place": {
     "$id": "#/properties/Place",
     "type": "object",
     "title": "The Place Schema",
     "required": [
       "name",
       "city",
       "addressRegion",
       "country"
     ],
     "properties": {
       "name": {
         "type": "string"
       },
       "city": {
         "type": "string"
       },
       "addressLocality": {
         "type": "string"
       },
       "addressRegion": {
         "type": "string"
       },
       "country": {
         "type": "string"
       },
       "postalCode": {
         "type": "string"
       },
       "contact": {
         "type": "string"
       }
     }
   }
 }}
```

## Configuration

In addition to standard JSON Schema types, Sunbird RC supports various extension configurations under `_osConfig`. Access, indexing, primary keys, etc. are configurable using schema configuration.

### Property data types and restrictions

Supported types are the JSON Schema types: String (with optional regular-expression restrictions), Enum, Number, Integer, Object, Array and Boolean. See [Schema configuration](/registry/schemas/schema-configuration).

### List of attributes

Collections of data values are also supported, as multiple values might represent an entity property; for example, subjects taught: `["english", "science", "mathematics"]`

### Visibility scope

There are three types of visibility on attributes:

| Visibility | Who can access it |
| --- | --- |
| **Public** | Available in discovery by default: no permission or authorization is needed. |
| **Private** (`privateFields`) | Accessible by the owner by default; third parties can access the field with consent. |
| **Internal** | System fields that only serve internal functionality. These can never be accessed by any actor in the system. |

### Primary keys for entities

Primary keys from the domain space help enforce uniqueness of information and make it easily accessible. Use `uniqueIndexFields` to configure them.

```json
"uniqueIndexFields": [ "identityValue", ... ]
```

### Index field set

Indexes help with faster access to information. Index fields can be configured based on the usage context:

```json
"indexFields": ["phoneNumber", ... ],
```

### Validation extensions

JSON Schema allows defining basic type constraints such as numeric type, text or a list of items. It also allows a list of possible values for given attributes (enum), and regular-expression based constraints for the value.

### Schema access API

Sunbird RC supports the following API for accessing schemas:

```http
GET /api/docs/{entityName}.json
```

The Swagger document is accessible at:

```http
GET /api/docs/swagger.json
```

## Attestation

### Configuration

Attestation on a given set of fields is configurable with schema configuration. Below is an example of an attestation requirement using DSL:

```json
 "attestationPolicies": [
 {
     "name": "experienceAttest",
     "attestationProperties": { "experience": "$.experience" },
     "type": "MANUAL",
     "attestorPlugin": "did:internal:ClaimPluginActor?entity=Institute",
     "conditions": "(ATTESTOR#$.instituteName#.contains(REQUESTER#$.institute#))"
 },
  ...
 ]
```

### Attestation types

Attestation requirements will be mixed: some need human verification, while others can be completely digital. To begin with, registries can allow both manual and automatic attestation. For example, a teacher rewarding and attesting grades can be a manual activity, while an identity claim can be attested digitally by an identity provider like Aadhaar.

:::: tabs
== Manual attestation

Manual attestation may need a workflow. By default, the registry supports raising a claim against a pre-configured attestation requirement. The claim is routed to the appropriate authority/role based on the configuration. Once the claim is approved or rejected, the respective fields in the claim show as verified or invalid.

The attestor is controlled with the `attestorPlugin` configuration (for example `did:internal:ClaimPluginActor?entity=Institute`).

== Automated attestation

Digital registries can interoperate, sharing trusted claims and information among themselves. To do so, a claim can be routed to an automated registry [verifier](/help/terminology#verifier), which proxies for another registry and takes care of verification and attestation. Such attestation can be time-bound or one-time.

**Example:** An identity registry can be used to prove the identity of a subject without manual verification. A mobile OTP-based consent flow can verify the identity and mark the subject's name as verified. Eventually, certificates issued by educational institutions can also be verified digitally.
::::

### Attestation API

```http
POST /api/v1/{entityName}/claims/{claimId}/attest
{
  "action":"GRANT_CLAIM"
  ...
}
```

### Custom extensions

The attestation workflow might need custom stages and transition rules based on the use case. Attestation is extensible, so you can add or customize these workflows and add custom rules as needed.

## Enrolment / signup

### Sign up

The enrolment/signup API supports self-signup and bulk invites to register in the registry.

::: info
One of the principles of the registry is to avoid loading stale data from databases, and instead give subjects control: letting them participate in registration and manage their own data, rather than someone else managing it for them.
:::

```http
POST /api/v1/{entityName}/invite
{
"name":"Suresh",
"email":"suresh@example.com"
}
```

### Update information

```http
PUT /api/v1/{entityName}/{entityId}
{
  "name":"Suresh Kumar",
  "email":"suresh@example.com"
}
```

## Discovery

### Search API

```http
POST /api/v1/{entityName}/search
{
  "filters": { "email": { "eq": "suresh@example.com" } }
}
```

### Directory

Example: pincode lookup

```http
POST /api/v1/{entityName}/search { "filters": { "state": { "eq": "Karnataka" } } }
```

## Consent API

### Authentication flow

```mermaid
%%{init: {"sequence": {"messageAlign": "left"}}}%%
sequenceDiagram
    autonumber
    actor User
    participant App as Application
    participant IdP as Keycloak (or another OIDC provider)
    participant Registry

    User->>App: Open the application
    App-->>IdP: Redirect the user to sign in<br/>with the requested scopes
    User->>IdP: Sign in and approve the<br/>attributes to share
    IdP-->>App: Redirect back with a token<br/>carrying the consented scopes
    App->>Registry: GET /partner/api/v1/{entityName}<br/>with the token
    Registry-->>App: Only the attributes<br/>the user consented to
```

The registry returns the fields listed in the token's `consent` claim (the path is set by `oauth2_resource_consent_path`), from the caller's own record.

### Request scopes and sharing attributes

```http
GET /partner/api/v1/{entityName}
```

## Use cases

* Building a blood donor registry
* Building a simple pincode directory service
* Education registry
* Immunization
* Authentication and consent usage in a learning application
