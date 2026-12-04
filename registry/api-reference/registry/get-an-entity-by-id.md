---
title: "Get an entity by ID"
description: "Reads one record by its ID; with the right Accept header, returns its signed credential"
---

# Get an entity by ID

<ApiVersion spec="registry-api" />

Reads one record by its `osid`. The caller must own the record, have one of the schema's `roles`, or be an attestor for the entity type, unless the schema's `roles` include `anonymous`.

<ApiOperation spec="registry-api" path="/api/v1/{entityName}/{entityId}" method="get" />

Important variables in the response body:

| Field              | Type   | Description                                                                                                                                                                                                                            |
| ------------------ | ------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `_osState/{field}` | String | State of an attestable field. Can be `DRAFT` (when it has not been sent for attestation), `ATTESTATION_REQUESTED` (when sent for attestation), `PUBLISHED` (when successfully attested), `REJECTED` (when rejected by the attestor) and `INVALID` (when the value changed after it was attested) |
| `osOwner`          | Array  | Keycloak user IDs of the record's owners.                                                                                                                                                                                              |

## Get the signed credential

When the Registry signs records (Signature V2, `signature_enabled=true`), send `Accept: application/vc+ld+json` to get the record's verifiable credential instead of its data:

```shell
curl --location 'http://localhost:8081/api/v1/{entityName}/{entityId}' \
  --header 'Authorization: Bearer {access-token}' \
  --header 'Accept: application/vc+ld+json'
```

Invited records are not signed, so they have no credential: see [Invite An Entity](/registry/api-reference/registry/invite-an-entity).
