---
title: "Update a property of an entity"
description: "Changes one item of a property of an existing record"
---

# Update a property of an entity

<ApiVersion spec="registry-api" />

Changes one item of a property of an existing record, identified by the item's `osid`. If the record has a signed credential, the change revokes it, and attestations of the changed property are invalidated.

## Update a property which is already added to entity

<ApiOperation spec="registry-api" path="/api/v1/{entityName}/{entityId}/{property}/{propertyId}" method="put" />
