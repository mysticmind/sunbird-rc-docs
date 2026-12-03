---
title: "Invite An Entity"
description: "To invite an entity, we need to make the following HTTP request"
---

# Invite An Entity

<ApiVersion spec="registry-api" />

To invite an entity, we need to make the following HTTP request

## Invite an Entity

<ApiOperation spec="registry-api" path="/api/v1/{entityName}/invite" method="post" />

Important Fields in Response Body

| Field                       | Type     | Description                                                                                    |
| --------------------------- | -------- | ---------------------------------------------------------------------------------------------- |
| `result.{entity-type}.osid` | `string` | The ID of the create entity in the registry, used for retrieval and modification of the entity |

#### Note: Invite API doesn't validate the required parameters. Invite API is designed to be used to invite another actor to the system with minimal information, hence required validations will not be applied. Instead, use [create an entity API](/registry/api-reference/registry/create-an-entity).
