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
| document-id | String | Yes | ID of document that was uploaded: the last segment of its entry in `documentLocations` from the upload response |

#### Headers

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| accept | String | No | The file is returned as `application/octet-stream` |
| authorization | String | No | Set to `Bearer {access-token}` if `roles` in schema config is not anonymous else this can be empty |

:::: tabs
== 200: OK Success response of uploaded file

```
{file contents that was uploaded}
```

== 403: Forbidden The caller is neither authorized for this entity nor an attestor for it

== 500: Internal Server Error The file could not be fetched

```
Failed fetching the document
```
::::

## Usage

::: code-group
```shell [cURL]
curl --location \
    --request GET '{registry-url}/api/v1/{entity-type}/{entity-id}/{property}/documents/{document-id}' \
    --header 'Authorization: Bearer {access-token}'
```
```shell [HTTPie]
http '{registry-url}/api/v1/{entity-type}/{entity-id}/{property}/documents/{document-id}' \
 Authorization:'Bearer {access-token}'
```
:::

> `{registry-url}` is usually `http://localhost:{port}`. The port can be found under the `registry` section in the `docker-compose.yml` file and is usually `8081`.
