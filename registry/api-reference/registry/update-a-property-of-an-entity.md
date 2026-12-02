---
title: "Update A Property Of An Entity"
description: "To update the property of an existing entity, we need to make the following HTTP request"
---

# Update A Property Of An Entity

To update the property of an existing entity, we need to make the following HTTP request

## Update a property which is already added to entity

`PUT` `/api/v1/{entity-type}/{id}/{entity-property}/{property-id}`

#### Path Parameters

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| entity-type | String | Yes | Type of entity to update |
| id | String | Yes | id of the entity to update |
| entity-property | String | Yes | entity Property which to be updated in already existing entity |
| property-id | String | Yes | entity property osid which is to be updated in already existing property in entity |

#### Headers

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| content-type | String | Yes | Set to `application/json` |
| authorization | String | No | Set to `Bearer {access-token}` if roles in Schema is not anonymous. Else token can be empty |

:::: tabs
== 200: OK

```json
{
    "id": "sunbird-rc.registry.update",
    "ver": "1.0",
    "ets": 1669113253859,
    "params": {
        "resmsgid": "",
        "msgid": "129c291e-f089-4052-811f-025330c9b239",
        "err": "",
        "status": "SUCCESSFUL",
        "errmsg": ""
    },
    "responseCode": "OK"
}
```

== 404: Not Found The entity type is not part of the system, or the update failed (details in `params.errmsg`)
::::

## Usage

::: code-group
```shell [cURL]
curl --location \
	--request 'PUT' \
	--header 'content-type: application/json' \
	--header 'authorization: bearer {access-token}' \
	--data-raw '{
		"city": "Surat"
	}' \
	'{registry-url}/api/v1/{entity-type}/{id}/{entity-property}/{property-id}'
```
```shell [HTTPie]
printf '{
		"city": "Surat"
	}' | http PUT \
	'{registry-url}/api/v1/{entity-type}/{id}/{entity-property}/{property-id}' \
	'content-type: application/json' \
	'authorization: Bearer {access-token}'
```
:::

> `{registry-url}` is usually `http://localhost:{port}`. The port can be found under the `registry` section in the `docker-compose.yml` file and is usually `8081`.
