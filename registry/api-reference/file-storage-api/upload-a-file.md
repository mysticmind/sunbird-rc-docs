---
title: "Upload A File"
---

# Upload A File

`POST` `/api/v1/{entity-type}/{entity-id}/{property}/documents`

#### Path Parameters

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| entity-type | String | Yes | Entity type for which the template will be uploaded |
| entity-id | String | Yes | Entity ID for mentioned Entity Type |

#### Headers

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| content-type | String | Yes | Set to `multipart/form-data` |
| authorization | String | No | Set to `Bearer {access-token}` if `roles` in schema config is not anonymous else this can be empty |

#### Request Body

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| files | Object | Yes | `files` is template-key which can be replaced with your choice. Requires a `html file` to be sent which will be uploaded |

:::: tabs
== 200: OK Success Response of File uploaded

```javascript
{
    "documentLocations": [
        "{url}"
    ],
    "errors": []
}
```
::::

## Usage

::: code-group
```shell [cURL]
curl --location \
    --header 'Authorization: {access-token}' \
    --form 'files=@"{file-path}"'
    --request POST 
    '{registry-url}/api/v1/{entity-type}/{entity-id}/{property}/documents' \
```
```shell [HTTPie]
http --ignore-stdin \
    --form POST \
    '{registry-url}/api/v1/{entity-type}/{entity-id}/{property}/documents' \
 'files'@{file-path} \
 Authorization:'Bearer {access-token}' \
```
:::

> `{registry-url}` is usually `http://localhost:{port}`. The port can be found under the `registry` section in the `docker-compose.yml` file and is usually `8081`.
