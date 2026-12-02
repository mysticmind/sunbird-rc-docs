---
title: "Get All Claims"
---

# Get All Claims

`GET` `/api/v1/{entity-name}/claims`

#### Path Parameters

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| entity-name | String | Yes | Name of the entity to which attestation request was sent |

#### Query Parameters

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| page | Number | No | Page number, starting at `0` |
| size | Number | No | Maximum number of claims to be returned in one page |

#### Headers

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| authorization | String | Yes | Set to `Bearer {access-token}`. The token must belong to a user who has an entity record of type `entity-name` (the attestor) |

:::: tabs
== 200: OK

```json
{
    "totalPages": 1,
    "content": [
        {
            "id": "{claimId}",
            "entity": "{entityName}",
            "entityId": "{entityId}",
            "status": "OPEN",
            "attestationId": "{attestationID}",
            "attestationName": "{attestationName}",
            "closed": false
        }
    ],
    "totalElements": 1
}
```

Each claim may contain more fields than shown here.

== 500: Internal Server Error The claims could not be fetched
::::

### Usage

::: code-group
```shell [cURL]
curl --location --request GET '{registry-url}/api/v1/{entity-name}/claims?page=0&size=10' \
--header 'Authorization: Bearer {access-token}'
```
```shell [HTTPie]
http GET '{registry-url}/api/v1/{entity-name}/claims?page=0&size=10' \
 Authorization:'Bearer {access-token}'
```
:::

`{registry-url}` is usually `http://localhost:{port}`. The port can be found under the `registry` section in the `docker-compose.yml` file and is usually `8081`
