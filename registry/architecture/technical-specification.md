---
title: "Technical specification"
description: "Terminology, schemas, configuration, attestation, enrolment, discovery and consent for the Sunbird RC registry."
---

# Technical specification

Terminology, schemas, configuration, [attestation](/help/terminology#attestation), enrolment, discovery and [consent](/help/terminology#consent) for the Sunbird RC registry.

Feedback on the specification is welcome in the [Sunbird RC Technical Specification Feedback](https://github.com/Sunbird-RC/community/discussions/categories/sunbird-rc-technical-specification-feedback) category of GitHub Discussions.

## Terminology

Terms as this specification uses them; the [Glossary](/help/terminology) covers the rest.

| Term | Definition |
| --- | --- |
| **Actor (Subject)** | A person, entity or thing that has been identified. |
| **Transaction / Interaction Data** | Data representing details of an interaction or transaction done among one or more actors within a system. |
| **SoR ([System of Record](/help/terminology#system-of-record))** | A software system that is the primary system enabling a specific set of transactions/interactions through a set of workflows and user interfaces. Identities of actors participating in these transactions/interactions may be linked to a registry. |
| **Claim** | A statement made by an actor which can be verified. |
| **Attestation** | The act of verifying and authorizing specific data in a digitally signed fashion by an authorized individual/entity (whose identities are typically linked to some other registries). |
| **Assertion** | The act of verifying a claim. |
| **Consent** | Approval given by an actor to another person/system to access the actor's data for purposes of a transaction/interaction. |
| **Credential** | A digitally represented, verifiable artifact containing a qualification, achievement, milestone, fact, etc., issued to an actor so they can make claims. |
| **Registry** | An electronic registry is a system acting as a single source of truth. It houses a set of common attributes of the actor in a trustable (attested) and non-repudiable (audited) fashion, under the actor's control, enabling actors to authenticate themselves and make claims about themselves, with their consent, which can be electronically verified by third-party systems. |
| **Information Provider** | An authorized entity or person who manages a SoR to enable specific transactions/interactions among various actors. Using their systems of record, this entity provides digitally [verifiable credentials](/help/terminology#verifiable-credential), documents, certificates, transaction/interaction data, etc. back to actors. |
| **Information Users** | An entity accessing credentials/data of an actor, with the actor's consent, to make assertions and provide various services/products. |

## Workflow

```mermaid
flowchart LR
    Enrol["Invite or<br/>self-register"] --> Claim["Owner raises<br/>a claim"]
    Claim --> Attest{"Attestor<br/>decides"}
    Attest -- reject --> Claim
    Attest -- grant --> Attested["Attested; signed<br/>credential if the policy<br/>has a template"]
    Attested -. "onComplete:<br/>next policy" .-> Attest

    classDef step fill:#dbe8f6,stroke:#4a7bab,color:#1d1d1f
    class Enrol,Claim,Attest,Attested step
```

A rejected claim closes; the owner can correct the record and claim again. A policy's `onComplete` can start the next
attestation (multi-level) or run a function.

## Schema

A schema defines an entity's structure and constraints, as a JSON Schema (draft-07) document. In this example, the registry stores `Place`:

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

Fields use the JSON Schema types (string, with optional patterns; enum; number; integer; object; array, such as subjects taught `["english", "science"]`; boolean). Access, indexes and keys go in Sunbird RC's `_osConfig` extensions: see [Schema configuration](/registry/schemas/schema-configuration).

### Visibility scope

There are three types of visibility on attributes:

| Visibility | Who can access it |
| --- | --- |
| **Public** | Available in discovery by default: no permission or authorization is needed. |
| **Private** (`privateFields`) | Accessible by the owner by default; third parties can access the field with consent. |
| **Internal** (`internalFields`) | System fields, never returned to any actor. |

### Primary keys for entities

Fields that must be unique (`uniqueIndexFields`):

```json
"uniqueIndexFields": [ "identityValue", ... ]
```

### Index field set

Fields to index for faster lookups (`indexFields`):

```json
"indexFields": ["phoneNumber", ... ],
```

### Schema access API

Each entity's schema, and the Swagger document:

```http
GET /api/docs/{entityName}.json
GET /api/docs/swagger.json
```

## Attestation

### Configuration

Each schema lists its attestation policies: which fields, who attests (`conditions`), and how. See [Attestation policies](/registry/schemas/attestation-policies).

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

* **`MANUAL`:** the claim goes to the attestor the policy names (`attestorPlugin`, for example `did:internal:ClaimPluginActor?entity=Institute`), who grants or rejects it.
* **`AUTOMATED`:** a plugin attests without a person, for example by checking another registry.

### Attestation API

```http
POST /api/v1/{entityName}/claims/{claimId}/attest
{
  "action":"GRANT_CLAIM"
  ...
}
```

## Enrolment / signup

### Sign up

Owners join by self-registration or by invitation, and keep their own record up to date, so the registry doesn't load stale data from other databases.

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
