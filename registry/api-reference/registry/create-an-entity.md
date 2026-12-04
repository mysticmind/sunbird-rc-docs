---
title: "Create an entity"
description: "Adds a record of an entity type"
---

# Create an entity

<ApiVersion spec="registry-api" />

Adds a record of an entity type. The body is validated against the entity's schema. Who may create records is set by the schema's `roles`. If the schema has a `credentialTemplate` and signing is on, the record is signed when it is created.

## Create a record for entity-type

<ApiOperation spec="registry-api" path="/api/v1/{entityName}" method="post" />

::: info Asynchronous mode
Whether entities are created synchronously or asynchronously is a server setting, not a request option: set `ASYNC_ENABLED=true` (the registry's `async_enabled` environment variable) to turn it on. The `mode` and `callbackUrl` query parameters are accepted but ignored. In asynchronous mode the response returns `result.{entity-type}.transactionId` instead of `osid`.
:::

Important Fields in Response Body

| Field | Type | Description |
| --- | --- | --- |
| `result.{entity-type}.osid` | `string` | The ID of the created record, used to read and change it |
