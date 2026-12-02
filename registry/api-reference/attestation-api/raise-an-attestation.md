---
title: "Raise An Attestation"
---

# Raise An Attestation

## Making a Claim

`POST` `/api/v1/send` (`PUT` is also accepted)

#### Headers

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| content-type | String | Yes | Set to `application/json` |
| authorization | String | No | Set to `Bearer {access-token}` if roles in schema of which attestation is to raised does not contain `anonymous` else token can be empty |

#### Request Body

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| entityName | String | Yes | The entity type whose data is to be attested |
| entityId | String | Yes | The `osid` of the entity |
| name | String | Yes | The `name` of the attestation policy (from `_osConfig.attestationPolicies` in the schema) |
| propertiesOSID | Object | No | Map of property name to a list of `osid`s, selecting which items of array properties to attest |
| additionalInput | Object | No | Extra data passed along with the attestation request |

:::: tabs
== 200: OK Success Response of attestation sent

```json
{
    "id": "sunbird-rc.registry.send",
    "ver": "1.0",
    "ets": 1668756344546,
    "params": {
        "resmsgid": "",
        "msgid": "d1ff3fa8-fac8-4b4b-a2a9-6910d395bfde",
        "err": "",
        "status": "SUCCESSFUL",
        "errmsg": ""
    },
    "responseCode": "OK",
    "result": {
        "attestationOSID": "1-c809dccf-4d93-453f-a110-d04443f5d679"
    }
}
```

== 401: Unauthorized The caller is not authorized for this entity

== 500: Internal Server Error The attestation could not be raised (details in `params.errmsg`)
::::

Sample Request Body

```json
{
  "entityName": "Teacher",
  "entityId": "{id}",
  "name": "schoolAffiliation",
  "propertiesOSID": {
    "{property-name}": ["{property-osid}"]
  }
}
```

If you retrieve the entity by the [Retrieve Entity API Endpoint](/registry/api-reference/registry/get-an-entity-by-id), you can see the `id` field in `osid`.

### Usage

::: code-group
```shell [cURL]
curl --location --request POST '{registry-url}/api/v1/send' \
--header 'Authorization: Bearer {access-token}' \
--header 'Content-Type: application/json' \
--data-raw '{
  "entityName": "Teacher",
  "entityId": "{id}",
  "name": "schoolAffiliation"
}'
```
```shell [HTTPie]
printf '{
  "entityName": "Teacher",
  "entityId": "{id}",
  "name": "schoolAffiliation"
}'| http POST '{registry-url}/api/v1/send' \
 Authorization:'Bearer {access-token}' \
 Content-Type:'application/json'
```
:::

`{registry-url}` is usually `http://localhost:{port}`. The port can be found under the `registry` section in the `docker-compose.yml` file and is usually `8081`
