---
title: "Delete Schema"
---

# Delete Schema

## Request

## Delete a Schema

Only a schema in `DRAFT` status can be deleted. Deleting a `PUBLISHED` schema fails.

`DELETE` `/api/v1/Schema/{id}`

#### Path Parameters

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| id | String | Yes | ID of Schema to be deleted |

#### Headers

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| content-type | String | Yes | Set to `application/json` |
| authorization | String | Yes | Set to `Bearer {access-token}`. The token must have the `admin` role (see [Generate admin token](/registry/api-reference/registry/generate-admin-token)) |

:::: tabs
== 200: OK Success Response

```json
{
    "id": "sunbird-rc.registry.delete",
    "ver": "1.0",
    "ets": 1669117705369,
    "params": {
        "resmsgid": "",
        "msgid": "2ff44354-bb9a-4dce-93ba-053f97587df6",
        "err": "",
        "status": "SUCCESSFUL",
        "errmsg": ""
    },
    "responseCode": "OK"
}
```

== 500: Internal Server Error The schema could not be deleted, for example because it is published (details in `params.errmsg`)
::::

### Usage

::: code-group
```shell [cURL]
curl --location --request DELETE '{registry-url}/api/v1/Schema/{id}' \
--header 'Authorization: Bearer {access-token}' \
--header 'Content-Type: application/json'
```
```shell [HTTPie]
http  DELETE '{registry-url}/api/v1/Schema/{id}' \
 Authorization:'Bearer {access-token}' \
 Content-Type:'application/json'
```
:::

`{registry-url}` is usually `http://localhost:{port}`. The port can be found under the `registry` section in the `docker-compose.yml` file and is usually `8081`
