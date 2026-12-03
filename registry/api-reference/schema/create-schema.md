---
title: "Create Schema"
---

# Create Schema

<ApiVersion spec="registry-api" />

## Request

## Create a Schema

<ApiOperation spec="registry-api" path="/api/v1/Schema" method="post" />

Important Fields in Response Body

| Field                  | Type     | Description                                                                                     |
| ---------------------- | -------- | ----------------------------------------------------------------------------------------------- |
| `result.{Schema}.osid` | `string` | The ID of the created schema in the registry, used for retrieval and modification of the entity |
