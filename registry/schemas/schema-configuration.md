---
title: "Schema configuration"
---

# Schema configuration

Sunbird RC schemas are JSON Schema (draft-07) documents, extended with `_osConfig`. Example: a `Place` concept with `name`, `city`, `addressRegion`, `country`:

```json [place.json]
{
  "$schema": "http://json-schema.org/draft-07/schema",
  "type": "object",
  "properties": { "Place": { "$ref": "#/definitions/Place" } },
  "required": ["Place"],
  "title": "Place",
  "definitions": {
    "Place": {
      "$id": "#/properties/Place",
      "type": "object",
      "required": ["name", "city", "addressRegion", "country"],
      "properties": {
        "name": { "type": "string" },
        "city": { "type": "string" },
        "addressLocality": { "type": "string" },
        "addressRegion": { "type": "string" },
        "country": { "type": "string" },
        "postalCode": { "type": "string" },
        "contact": { "type": "string" },
        "email": { "type": "string" }
      }
    }
  }
}
```

## `_osConfig` extensions

Access, indexing, and primary-key behavior beyond plain JSON Schema.

| Key | What it does |
| --- | --- |
| `privateFields` | Visible to the owner and consenting third parties; encrypted at rest when `encryption_enabled=true` |
| `internalFields` | Never exposed to any actor |
| `systemFields` | `osCreatedAt`, `osUpdatedAt`, `osCreatedBy`, `osUpdatedBy`, `_osClaimId`, `_osCredentialId`, `_osSignedData`, `_osAttestedData` |
| `indexFields` | Index field set for faster lookups |
| `uniqueIndexFields` | Primary keys: enforces uniqueness |
| `roles` / `inviteRoles` | Gate create/manage and invite by Keycloak role; either can be `"anonymous"` for open access. (`deleteRoles` is accepted but has no effect in v2.1.0: delete uses the owner check.) Only enforced when `authentication_enabled=true` |
| `ownershipAttributes` | Email/mobile/userId/password JSON paths of the record's owner; the Registry creates a Keycloak account for them |
| `enableLogin` | Default `true`: create owner accounts from `ownershipAttributes` |
| `enableSearch` | Default `true`: `false` blocks the search API for this entity |
| `attestationPolicies` | List of attestation policies (see [Attestation policies](#attestation-policies)) |
| `credentialTemplate` | W3C VC template for signing records: inline object or a string |
| `certificateTemplates` | Visual-certificate templates by key, e.g. `svg` (`http`/`https` or `minio://` URLs) |
| `privateFieldConfig` / `internalFieldConfig` | How private/internal fields appear in emitted events: `NONE` (dropped, default), `MASK`, `HASH`, `HASH_MASK`, `FULL` |
| `uniqueIdentifierFields` | Auto-generated formatted IDs (see [Generated IDs](#generated-ids)) |
| `functionDefinitions` | Functions that an attestation policy's `onComplete` can call |
| `notificationTemplates` | Email and SMS templates per operation |

Property types are String, Enum, Number, Integer, Object, Array, Boolean; see [type-specific keywords](https://json-schema.org/understanding-json-schema/reference/type).

Notification templates are configured per-schema, per-operation (`create`/`invite`/`update`/`delete`); a `revoke` template is accepted but not sent in v2.1.0.

## Attestation policies

Each entry in `attestationPolicies` describes one attestation:

| Field | What it is |
| --- | --- |
| `name` | The policy name |
| `attestationProperties` | Map of names to JSON paths of the fields to attest |
| `type` | `MANUAL` (raised as a claim for an attestor) or `AUTOMATED` (raised automatically on create, update or invite) |
| `attestorPlugin` | Who attests: `did:internal:ClaimPluginActor?entity=<Entity>` for people of another entity |
| `conditions` | Expression that decides which attestors may act, e.g. `(ATTESTOR#$.school#.contains(REQUESTER#$.educationDetails#))`: `ATTESTOR` paths point into the attestor's record, `REQUESTER` paths into the attested data, by the names in `attestationProperties` |
| `credentialTemplate` | Optional: sign the attested data (needs `signature_enabled=true`) |
| `onComplete` | Optional: `attestation:<policy>` to chain the next policy, or `function:<name>(...)` to run a `functionDefinitions` entry |
| `additionalInput` | Extra fields the requester supplies with the claim |

Manual attestation needs the Claims service (`claims_enabled=true`). See [Creating your own schemas](/registry/schemas/creating-your-own-schemas) for an example.

## Generated IDs

Fields listed in `uniqueIdentifierFields` are filled from the ID Gen service when a record is created. Enable it with `idgen_enabled=true` and the `idgen_*` settings in the [Environment Variable Reference](/registry/configure/environment-variables#id-gen-service).
