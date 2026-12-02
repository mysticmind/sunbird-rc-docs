---
title: "Create An Entity"
description: "To create an entity, we need to make the following HTTP request"
---

# Create An Entity

To create an entity, we need to make the following HTTP request

## Request

## Create a record for entity-type

`POST` `/api/v1/{entity-type}`

#### Path Parameters

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| entity-type | String | Yes | The type of entity to create |

::: info Asynchronous mode
Whether entities are created synchronously or asynchronously is a server setting, not a request option: set `ASYNC_ENABLED=true` (the registry's `async_enabled` environment variable) to turn it on. The `mode` and `callbackUrl` query parameters are accepted but ignored. In asynchronous mode the response returns `result.{entity-type}.transactionId` instead of `osid`.
:::

#### Headers

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| content-type | String | Yes | Set to `application/json` |
| authorization | String | No | Set to `Bearer {access-token}` if `roles` in schema config is not anonymous else this can be empty |

#### Request Body

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| ... |  | Yes | The entity's data |

:::: tabs
== 200: OK Success Response of entity Created

```json
{
	"id": "sunbird-rc.registry.post",
	"ver": "1.0",
	"ets": 1634198998956,
	"params": {
		"resmsgid": "",
		"msgid": "3ee6a76f-d6c8-4262-a7ee-ddbe66fcb127",
		"err": "",
		"status": "SUCCESSFUL",
		"errmsg": ""
	},
	"responseCode": "OK",
	"result": { "{entity-type}": { "osid": "1-9d6099fc-2c01-4714-bceb-55ff28c482f9" } }
}
```

== 400: Bad Request The data failed schema validation

== 404: Not Found The entity type is not part of the system
::::

Sample Request Body for Teacher as Entity-Type

```json
{
 "name": "Sunbird",
 "school": "UP Public School",
 "phoneNumber": "1234567890",
 "subject": "Math"
}
```

Important Fields in Response Body

| Field | Type | Description |
| --- | --- | --- |
| `result.{entity-type}.osid` | `string` | The ID of the create entity in the registry, used for retrieval and modification of the entity |

### Usage

So to create a `Teacher` entity named Pranav Agate who teaches Math at UP Public School, we would make the following API call:

::: code-group
```shell [cURL]
curl --location \
	--request 'POST' \
	--header 'content-type: application/json' \
	--data-raw '{
		"name": "Pranav Agate",
		"school": "UP Public School",
		"subject": "Math",
		"contact": "1234567890"
	}' \
	'{registry-url}/api/v1/{entity-type}'
```
```shell [HTTPie]
printf '{
            "name": "Pranav Agate",
            "school": "UP Public School",
            "subject": "Math",
            "contact": "1234567890"
        }' | http post \
	'{registry-url}/api/v1/{entity-type}' \
	'content-type: application/json'
```
:::

`{registry-url}` is usually `http://localhost:{port}`. The port can be found under the `registry` section in the `docker-compose.yml` file and is usually `8081`
