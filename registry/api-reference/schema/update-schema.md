---
title: "Update Schema"
---

# Update Schema

<ApiVersion spec="registry-api" />

## Request

## Update a Schema

<ApiOperation spec="registry-api" path="/api/v1/Schema/{entityId}" method="put" variant="update-schema" />

Once a schema is `PUBLISHED`, its definition (`schema`) can no longer be changed and its status cannot be set back to `DRAFT`.
