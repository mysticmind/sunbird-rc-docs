---
title: "Search An Entity"
---

# Search An Entity

<ApiVersion spec="registry-api" />

<ApiOperation spec="registry-api" path="/api/v1/{entityName}/search" method="post" />

Or `GET` `/api/v1/{entity-name}/search?search=<base64 encoded payload>`

::: info
Search must be enabled for the entity in its schema (`_osConfig.enableSearch`, which is `true` by default). If it is not, the API returns HTTP 200 with `params.status` set to `UNSUCCESSFUL` and the message `Searching on entity {entity-name} not allowed`. Other errors are also returned as HTTP 200 with `UNSUCCESSFUL` status.
:::

> Important Fields in Request Body

| Field            | Type   | Description                                                                                                                                                             |
| ---------------- | ------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| limit            | Number | Number of responses to be retrieved out of total number of search results                                                                                               |
| offset           | Number | Starting point for responses to be returned                                                                                                                             |
| viewTemplateId   | String | Any operation to be carried on the response before it is returned via API, that can be provided here. For eg: Combining First Name and Last Name into Single Field Name |
| Filter Operators | String | eq, neq, gte, gt, lte, lt, contains, notContains, between, or, startsWith, notStartsWith, endsWith, notEndsWith, queryString are some of the operators provided         |
