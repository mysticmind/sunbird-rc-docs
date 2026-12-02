---
title: "Delete An Entity"
description: "To soft delete an entity, we need to make the following HTTP request"
---

# Delete An Entity

To soft delete an entity, we need to make the following HTTP request

## Deleting an Entity

`DELETE` `/api/v1/{entity-type}/{id}`

#### Path Parameters

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| entity-type | String | Yes | The type of entity to delete |
| id | String | Yes | The ID of entity to delete |

#### Headers

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| content-type | String | Yes | Set to `application/json` |
| authorization | String | No | Set to Bearer {access-token} if roles in Schema is not anonymous. Else token can be empty |

:::: tabs
== 200: OK Entity Deleted Success Response

```json
{
    "id": "sunbird-rc.registry.delete",
    "ver": "1.0",
    "ets": 1634371946769,
    "params": {
        "resmsgid": "",
        "msgid": "d51e6e6a-027d-4a42-84bb-2ce00e31d993",
        "err": "",
        "status": "SUCCESSFUL",
        "errmsg": ""
    },
    "responseCode": "OK"
}
```

== 404: Not Found The entity type is not part of the system

== 500: Internal Server Error The entity could not be deleted (details in `params.errmsg`)
::::

If the entity has a signed credential, deleting it also revokes that credential.

## Usage

**cURL**

```
curl --location \
	 --request 'DELETE' \
	 --header 'content-type: application/json' \
	 --header 'authorization: Bearer {access-token}' \
	 '{registry-url}/api/v1/Teacher/{id}'
```

**HTTPie**

```
http DELETE \
	'{registry_url}/api/v1/Teacher/{id}' \
	'content-type: application/json' \
	'authorization: Bearer {access-token}'
```

> `{registry-url}` is usually `http://localhost:{port}`. The port can be found under the `registry` section in the `docker-compose.yml` file and is usually `8081`.
