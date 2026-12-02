---
title: "Delete A File/ Multiple Files"
---

# Delete A File/ Multiple Files

There are two delete endpoints: one deletes a single uploaded file, the other deletes a list of files.

## Delete a single file

`DELETE` `/api/v1/{entity-type}/{entity-id}/{property}/documents/{document-id}`

#### Path Parameters

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| entity-type | String | Yes | Entity type for which the file was uploaded |
| entity-id | String | Yes | Entity ID for mentioned Entity Type |
| property | String | Yes | The property name used when uploading, for example `templates` |
| document-id | String | Yes | ID of the uploaded document: the last segment of its entry in `documentLocations` from the upload response (`{uuid}-{file-name}`) |

#### Headers

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| authorization | String | No | Set to `Bearer {access-token}` if roles in schema is not anonymous. Else authorization can be empty |

:::: tabs
== 200: OK File deleted

```json
"OK"
```

== 403: Forbidden The caller is not authorized for this entity

== 500: Internal Server Error The file could not be deleted

```
Failed deleting the document
```
::::

### Usage

::: code-group
```shell [cURL]
curl --location \
    --request DELETE '{registry-url}/api/v1/{entity-type}/{entity-id}/{property}/documents/{document-id}' \
    --header 'Authorization: Bearer {access-token}'
```
```shell [HTTPie]
http DELETE '{registry-url}/api/v1/{entity-type}/{entity-id}/{property}/documents/{document-id}' \
 Authorization:'Bearer {access-token}'
```
:::

## Delete multiple files

`DELETE` `/api/v1/{entity-type}/{entity-id}/{property}/documents`

#### Path Parameters

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| entity-type | String | Yes | Entity type for which the files were uploaded |
| entity-id | String | Yes | Entity ID for mentioned Entity Type |
| property | String | Yes | The property name used when uploading, for example `templates` |

#### Headers

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| content-type | String | Yes | Set to `application/json` |
| authorization | String | No | Set to `Bearer {access-token}` if roles in schema is not anonymous. Else authorization can be empty |

#### Request Body

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| (body) | Array of String | Yes | The file locations to delete, exactly as returned in `documentLocations` by the upload API |

:::: tabs
== 200: OK Files deleted

```json
{
    "documentLocations": [],
    "errors": []
}
```

== 403: Forbidden The caller is not authorized for this entity
::::

### Usage

::: code-group
```shell [cURL]
curl --location \
    --request DELETE '{registry-url}/api/v1/{entity-type}/{entity-id}/{property}/documents' \
    --header 'Authorization: Bearer {access-token}' \
    --header 'Content-Type: application/json' \
    --data-raw '[
        "{entity-type}/{entity-id}/{property}/documents/{document-id}"
    ]'
```
```shell [HTTPie]
printf '[
    "{entity-type}/{entity-id}/{property}/documents/{document-id}"
]' | http DELETE '{registry-url}/api/v1/{entity-type}/{entity-id}/{property}/documents' \
 Authorization:'Bearer {access-token}' \
 Content-Type:'application/json'
```
:::

> `{registry-url}` is usually `http://localhost:{port}`. The port can be found under the `registry` section in the `docker-compose.yml` file and is usually `8081`.
