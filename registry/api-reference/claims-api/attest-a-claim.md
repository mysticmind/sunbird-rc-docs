---
title: "Attest A Claim"
---

# Attest A Claim

## Attest a particular claim

`POST` `/api/v1/{entity-type}/claims/{claimId}/attest`

#### Path Parameters

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| entity-type | String | Yes | Type of entity to which claim was sent |
| claimId | String | Yes | ID of claim that is to be attested |

#### Headers

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| authorization | String | Yes | Set to `Bearer {access-token}`. The token must belong to a user who has an entity record of type `entity-type` (the attestor) |
| content-type | String | Yes | Set to `application/json` |

#### Request Body

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| action | String | Yes | Either `GRANT_CLAIM` or `REJECT_CLAIM` |
| notes | String | No | Notes from the attestor, stored with the claim |

:::: tabs
== 200: OK Claim action accepted

```json
{
    "resmsgid": "",
    "msgid": "a3e4bd4e-6a4b-4c1f-9c1f-6f2a5b6f3c11",
    "err": "",
    "status": "SUCCESSFUL",
    "errmsg": ""
}
```

== 500: Internal Server Error The claim could not be attested (details in `errmsg`)
::::

### Usage

::: code-group
```shell [cURL]
curl --location --request POST '{registry-url}/api/v1/{entity-type}/claims/a52708f8-c06f-4df7-a078-d567ec769637/attest' \
--header 'Authorization: Bearer {access-token}' \
--header 'Content-Type: application/json' \
--data-raw '{
    "action":"GRANT_CLAIM"
}'
```
```shell [HTTPie]
printf '{
    "action":"GRANT_CLAIM"
}'| http POST '{registry-url}/api/v1/{entity-type}/claims/a52708f8-c06f-4df7-a078-d567ec769637/attest' \
 Authorization:'Bearer {access-token}' \
 Content-Type:'application/json'
```
:::

`{registry-url}` is usually `http://localhost:{port}`. The port can be found under the `registry` section in the `docker-compose.yml` file and is usually `8081`
