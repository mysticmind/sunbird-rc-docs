---
title: "Delete Schema"
---

# Delete Schema

<ApiVersion spec="registry-api" />

## Request

## Delete a Schema

Only a schema in `DRAFT` status can be deleted. Deleting a `PUBLISHED` schema fails.

<ApiOperation spec="registry-api" path="/api/v1/Schema/{entityId}" method="delete" />
