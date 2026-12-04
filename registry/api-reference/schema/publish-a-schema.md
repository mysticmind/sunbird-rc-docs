---
title: "Publish a schema"
---

# Publish a schema

<ApiVersion spec="registry-api" />

## Publish a Schema

<ApiOperation spec="registry-api" path="/api/v1/Schema/{entityId}" method="put" />

Publishing makes the entity type available: records can be created only once its schema is `PUBLISHED`. The body is merged into the stored schema, so `{"status": "PUBLISHED"}` is enough.

Publishing is one-way: a `PUBLISHED` schema cannot be set back to `DRAFT`, and changes inside its `definitions` are rejected. Other parts, such as `_osConfig`, can still be updated.
