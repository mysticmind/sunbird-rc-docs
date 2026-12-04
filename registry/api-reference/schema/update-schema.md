---
title: "Update schema"
---

# Update schema

<ApiVersion spec="registry-api" />

## Update a Schema

<ApiOperation spec="registry-api" path="/api/v1/Schema/{entityId}" method="put" variant="update-schema" />

The body is merged into the stored schema: send only the fields you change. Once a schema is `PUBLISHED`, its status cannot be set back to `DRAFT`, and changes inside its `definitions` are rejected. Other parts of the JSON schema, such as `_osConfig`, can still be updated and take effect.
