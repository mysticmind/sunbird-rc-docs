---
title: "Get An Entity"
description: "To get an entity created by the owner, we need to make the following HTTP request"
---

# Get An Entity

To get an entity created by the owner, we need to make the following HTTP request

`GET` `/api/v1/{entity-type}`

#### Path Parameters

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| entity-type | String | Yes | The type of entity to retrieve |

#### Query Parameters

Use search query parameter for pagination and filters

| Name   | Type                       | Description                                                                                                                                                                                                                            |
| ------ | -------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| search | base64 encoded data string | 

Sets the query for searching and pagination of the data.\
example: \
`eyJvZmZzZXQiOjIsImxpbWl0IjoyLCJmaWx0ZXJzIjp7fSwiZW50aXR5VHlwZSI6WyJJbnN1cmFuY2UiXX0=` contains { "offset": 2, "limit": 2, "filters": { } }

 |

#### Headers

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| authorization | String | Yes | Set to `Bearer {access-token}` A valid token of the owner is required |
| viewTemplateId | String | No | File name of view templates configured |

::::: tabs
== 200: OK Response when content-type is application/json

```json
{
	"totalCount": 1,
	"nextPage": "<registry-url>/api/v1/Student?search=<base64 encoded search payload>",
	"prevPage": "<registry-url>/api/v1/Student?search=<base64 encoded search payload>",
	"data": [{
		"phoneNumber": "1234567890",
		"school": "UP Public School",
		"subject": "Math",
		"name": "Pranav Agate",
		"osid": "{id}",
		"osOwner": ["{owner-id}"],
		"_osState/school": "DRAFT"
	}]
}
```

`nextPage` and `prevPage` are only present when there is a next or previous page.

== 401: Unauthorized The request failed, for example because the token is missing or invalid (details in `params.errmsg`)

== 404: Not Found No record is owned by the caller, or the entity type is not part of the system
:::::

