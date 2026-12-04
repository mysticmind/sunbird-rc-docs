---
title: "Discovery API"
description: "Search the records of an entity type."
---

# Discovery API

<ApiVersion spec="registry-api" />

The Discovery API searches the records of an entity type.

## Search entities

<ApiOperation spec="registry-api" path="/api/v1/{entityName}/search" method="post" />

Or `GET` `/api/v1/{entity-name}/search?search=<base64 encoded payload>`

::: info
Search must be enabled for the entity in its schema (`_osConfig.enableSearch`, which is `true` by default). If it is not, the API returns HTTP 200 with `params.status` set to `UNSUCCESSFUL` and the message `Searching on entity {entity-name} not allowed`. Other errors are also returned as HTTP 200 with `UNSUCCESSFUL` status, except an unknown entity type (404).

Search does not need a token, whatever the schema's `roles`. With the default native search, private and internal fields are left out of the results (`remove_non_public_fields_for_native_search`, default `true`).
:::

Important fields in the request body:

| Field          | Type   | Description |
| -------------- | ------ | ----------- |
| filters        | Object | Map of field name to a condition, for example `{"school": {"eq": "UP Public School"}}`. Operators: `eq`, `neq`, `gt`, `gte`, `lt`, `lte`, `between`, `or`, `contains`, `notContains`, `startsWith`, `notStartsWith`, `endsWith`, `notEndsWith`, `queryString` |
| limit          | Number | Number of results to return. Default `2000` (registry setting `search_limit`) |
| offset         | Number | Number of results to skip. Default `0` (`search_offset`) |
| viewTemplateId | String | A view template to apply to each result before it is returned, for example to combine first and last name into one field |
