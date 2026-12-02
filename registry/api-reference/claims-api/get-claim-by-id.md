---
title: "Get Claim by ID"
---

# Get Claim by ID

`GET` `/api/v1/{entity-name}/claims/{claimId}`

#### Path Parameters

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| entity-name | String | Yes | Name of the entity to which attestation request was sent |
| claimId | String | Yes | ID of the claim to be returned |

#### Headers

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| authorization | String | Yes | Set to `Bearer {access-token}`. The token must belong to a user who has an entity record of type `entity-name` (the attestor) |

:::: tabs
== 200: OK

```json
{
    "id": "{claimId}",
    "entity": "{entityName}",
    "entityId": "{entityId}",
    "status": "OPEN",
    "attestationId": "{attestationID}",
    "attestationName": "{attestationName}",
    "closed": false
}
```

== 500: Internal Server Error The claim could not be fetched (errors from the claim service are passed through with their status code)
::::

### Usage

::: code-group
```shell [cURL]
curl --location --request GET '{registry-url}/api/v1/{entity-name}/claims/{claimId}' \
--header 'Authorization: Bearer {access-token}'
```
```shell [HTTPie]
http GET '{registry-url}/api/v1/{entity-name}/claims/{claimId}' \
 Authorization:'Bearer {access-token}'
```
:::

`{registry-url}` is usually `http://localhost:{port}`. The port can be found under the `registry` section in the `docker-compose.yml` file and is usually `8081`
