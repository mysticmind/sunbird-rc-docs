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
| entity-type | String | Yes | The type of entity to modify |
| entity-id | String | Yes | The ID of entity to modify |

#### Headers

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| content-type | String | Yes | Set to `application/json` |
| authorization | String | No | Set to Bearer {access-token} if roles in Schema is not anonymous. Else token can be empty |

:::: tabs
== 200: OK Entity Deleted Success Response

```javascript
```
::::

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
