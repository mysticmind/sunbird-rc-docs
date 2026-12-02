---
title: "Get Uploaded File"
---

# Get Uploaded File

`GET` `/api/v1/{entity-type}/{entity-id}/{property}/documents/{document-id}`

#### Path Parameters

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| entity-type | String | Yes | Entity for which file was uploaded |
| entity-id | String | Yes | Entity ID of corresponding entity |
| property | String | Yes | any String for eg templates for uploading html template |
| document-id | String | Yes | ID of document that was uploaded |

#### Headers

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| content-type | String | Yes | Set to `application/octet-stream` |
| authorization | String | Yes | Set to `Bearer {access-token}` if `roles` in schema config is not anonymous else this can be empty |

:::: tabs
== 200: OK Success response of uploaded file

```javascript
{file contents that was uploaded}
```
::::

## Usage

::: code-group
```shell [cURL]
curl --location \
    --request GET '{registry-url}/api/v1/{entity-type/{entity-id}/{property}/documents/{document-id}' \
    --header 'Authorization: Bearer {access-token}'
```
```shell [HTTPie]
http '{registry-url}/api/v1/{entity-type/{entity-id}/{property}/documents/{document-id}' \
 Authorization:'Bearer {access-token}'
```
:::

> `{registry-url}` is usually `http://localhost:{port}`. The port can be found under the `registry` section in the `docker-compose.yml` file and is usually `8081`.
