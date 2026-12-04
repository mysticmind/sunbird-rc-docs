---
title: "Create schema"
---

# Create schema

<ApiVersion spec="registry-api" />

## Create a Schema

<ApiOperation spec="registry-api" path="/api/v1/Schema" method="post" />

Important Fields in Response Body

| Field                  | Type     | Description                                                                                     |
| ---------------------- | -------- | ----------------------------------------------------------------------------------------------- |
| `result.Schema.osid`   | `string` | The ID of the created schema, used to get, update, publish and delete it                        |

A new schema is in `DRAFT` status unless the body sets `status` to `PUBLISHED`: [publish it](/registry/api-reference/schema/publish-a-schema) before creating records of its entity type.
