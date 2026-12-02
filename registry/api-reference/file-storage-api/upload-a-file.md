---
title: "Upload A File"
---

# Upload A File

`POST` `/api/v1/{entity-type}/{entity-id}/{property}/documents`

#### Path Parameters

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| entity-type | String | Yes | Entity type for which the file will be uploaded |
| entity-id | String | Yes | Entity ID for mentioned Entity Type |
| property | String | Yes | Any name to group the files under, for example `templates` for HTML templates |

#### Headers

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| content-type | String | Yes | Set to `multipart/form-data` |
| authorization | String | No | Set to `Bearer {access-token}` if `roles` in schema config is not anonymous else this can be empty |

#### Request Body

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| files | File | Yes | The file(s) to upload. The form field must be named `files`; repeat it to upload several files in one request |

:::: tabs
== 200: OK Success Response of File uploaded

```json
{
    "documentLocations": [
        "{entity-type}/{entity-id}/{property}/documents/{document-id}"
    ],
    "errors": []
}
```

Each entry in `documentLocations` is the stored location of a file. Its last segment (`{uuid}-{file-name}`) is the `document-id` used by the get and delete APIs. Files that failed to upload are listed by name in `errors`.

== 403: Forbidden The caller is not authorized for this entity
::::

## Usage

::: code-group
```shell [cURL]
curl --location \
    --request POST '{registry-url}/api/v1/{entity-type}/{entity-id}/{property}/documents' \
    --header 'Authorization: Bearer {access-token}' \
    --form 'files=@"{file-path}"'
```
```shell [HTTPie]
http --ignore-stdin \
    --form POST \
    '{registry-url}/api/v1/{entity-type}/{entity-id}/{property}/documents' \
 'files'@{file-path} \
 Authorization:'Bearer {access-token}'
```
:::

## Replace a file

`PUT` `/api/v1/{entity-type}/{entity-id}/{property}/documents/{document-id}`

Deletes the existing document and uploads a new one in its place. Send the new file as a `multipart/form-data` field named `file` (singular). The headers and response are the same as for upload; the new file gets a new `document-id`, returned in `documentLocations`.

::: code-group
```shell [cURL]
curl --location \
    --request PUT '{registry-url}/api/v1/{entity-type}/{entity-id}/{property}/documents/{document-id}' \
    --header 'Authorization: Bearer {access-token}' \
    --form 'file=@"{file-path}"'
```
```shell [HTTPie]
http --ignore-stdin \
    --form PUT \
    '{registry-url}/api/v1/{entity-type}/{entity-id}/{property}/documents/{document-id}' \
 'file'@{file-path} \
 Authorization:'Bearer {access-token}'
```
:::

> `{registry-url}` is usually `http://localhost:{port}`. The port can be found under the `registry` section in the `docker-compose.yml` file and is usually `8081`.
