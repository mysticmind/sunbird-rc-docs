---
title: "Create An Entity"
description: "To create an entity, we need to make the following HTTP request"
---

# Create An Entity

<ApiVersion spec="registry-api" />

To create an entity, we need to make the following HTTP request

## Request

## Create a record for entity-type

<ApiOperation spec="registry-api" path="/api/v1/{entityName}" method="post" />

::: info Asynchronous mode
Whether entities are created synchronously or asynchronously is a server setting, not a request option: set `ASYNC_ENABLED=true` (the registry's `async_enabled` environment variable) to turn it on. The `mode` and `callbackUrl` query parameters are accepted but ignored. In asynchronous mode the response returns `result.{entity-type}.transactionId` instead of `osid`.
:::

Important Fields in Response Body

| Field | Type | Description |
| --- | --- | --- |
| `result.{entity-type}.osid` | `string` | The ID of the create entity in the registry, used for retrieval and modification of the entity |
