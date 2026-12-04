---
title: "Update an entity"
description: "Changes a record; fields you leave out keep their values"
---

# Update an entity

<ApiVersion spec="registry-api" />

Changes a record. The Registry merges the body into the stored record: fields you leave out keep their values. For an array property, send the whole array: items keep their `osid`, items without one are added, and items you leave out are removed.

## Updating an Entity

<ApiOperation spec="registry-api" path="/api/v1/{entityName}/{entityId}" method="put" />

If the record has a signed credential, the update revokes it and issues a new one. Attestations of the fields that changed are invalidated, and policies of type `AUTOMATED` raise their claims again.
