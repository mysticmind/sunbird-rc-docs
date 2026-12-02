---
title: "Publish A Schema"
---

# Publish A Schema

## Request

## Publish a Schema

`PUT` `/api/v1/Schema/{id}`

Publishing is one-way: a `PUBLISHED` schema cannot be set back to `DRAFT`, and its definition can no longer be changed.

#### Path Parameters

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| id | String | Yes | id of the schema that is to be published |

#### Headers

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| content-type | String | Yes | Set to `application/json` |
| authorization | String | Yes | Set to `Bearer {access-token}`. The token must have the `admin` role (see [Generate admin token](/registry/api-reference/registry/generate-admin-token)) |

#### Request Body

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| status |  | Yes | PUBLISHED |

:::: tabs
== 200: OK Success Response of Published Schema

```json
{
    "id": "sunbird-rc.registry.update",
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
::::

Sample Schema Request Payload

```json
{
  "status": "PUBLISHED"
}
```

### Usage

::: code-group
```shell [cURL]
curl --location --request PUT '{registry-url}/api/v1/Schema/{id}' \
--header 'Authorization: Bearer {access-token}' \
--header 'Content-Type: application/json' \
--data-raw '{
  "status": "PUBLISHED"
}'
```
```shell [HTTPie]
printf '{
  "status": "PUBLISHED"
}'| http  PUT '{registry-url}/api/v1/Schema/{id}' \
 Authorization:'Bearer {access-token}' \
 Content-Type:'application/json'
```
:::

`{registry-url}` is usually `http://localhost:{port}`. The port can be found under the `registry` section in the `docker-compose.yml` file and is usually `8081`
