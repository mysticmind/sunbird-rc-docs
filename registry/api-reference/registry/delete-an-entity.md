---
title: "Delete An Entity"
description: "To soft delete an entity, we need to make the following HTTP request"
---

# Delete An Entity

<ApiVersion spec="registry-api" />

To soft delete an entity, we need to make the following HTTP request

## Deleting an Entity

<ApiOperation spec="registry-api" path="/api/v1/{entityName}/{entityId}" method="delete" />

If the entity has a signed credential, deleting it also revokes that credential.
