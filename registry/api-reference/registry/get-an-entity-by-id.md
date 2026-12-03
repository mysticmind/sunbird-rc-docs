---
title: "Get An Entity By Id"
description: "To get an entity, we need to make the following HTTP request"
---

# Get An Entity By Id

<ApiVersion spec="registry-api" />

To get an entity, we need to make the following HTTP request

<ApiOperation spec="registry-api" path="/api/v1/{entityName}/{entityId}" method="get" />

Important variables in the response body:

| Field              | Type   | Description                                                                                                                                                                                                                            |
| ------------------ | ------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `_osState/{field}` | String | State of an attestable field. Can be `DRAFT` (when it has not been sent for attestation), `ATTESTATION_REQUESTED` (when sent for attestation), `PUBLISHED` (when successfully attested) and `REJECTED` (when rejected by the attestor) |
| \_osOwner          | String | User ID of the entity in Keycloak.                                                                                                                                                                                                     |
