---
title: "Delete an entity"
description: "Deletes a record and revokes its credential"
---

# Delete an entity

<ApiVersion spec="registry-api" />

Deletes a record. This is a soft delete (the record is marked deleted and no longer returned), unless the Registry runs with `hard_delete_enabled=true`.

## Deleting an Entity

<ApiOperation spec="registry-api" path="/api/v1/{entityName}/{entityId}" method="delete" />

If the entity has a signed credential, deleting it also revokes that credential.
