---
title: "Attestation Policies"
---

# Attestation Policies

Attestation policies are usually defined in a schema's `_osConfig.attestationPolicies` (see [Schema Configuration](/registry/schemas/schema-configuration)). The APIs below let users create and manage additional policies for an entity type at runtime. Policies created this way are stored in the registry and start in `DRAFT` status.

All these APIs need `authorization: Bearer {access-token}` and `content-type: application/json` headers. Unless stated otherwise, they return a standard response envelope with the outcome in `params.status` and the data in `result`. An unknown entity type, or a policy the caller did not create, returns **400** with `params.errmsg` set to `Invalid entity name`; other failures return **500**.

## Policy fields

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| name | String | Yes | Policy name. Must be unique for the entity type |
| attestationProperties | Object | No | Map of property names to the JSON paths of the data to attest |
| type | String | No | `MANUAL` or `AUTOMATED` |
| conditions | String | No | Expression that identifies the attestor |
| attestorPlugin | String | No | The attestor plugin, for example `did:internal:ClaimPluginActor?entity=Teacher` |
| attestorSignin | String | No | Sign-in redirection used by consent-based screens |
| credentialTemplate | Object | No | Credential template for the attested data |
| additionalInput | Object | No | Extra inputs for the attestation |
| onComplete | String | No | Action to run when the attestation completes |

The registry sets `entity`, `createdBy`, `status` and `updatedAt` itself.

## Create a policy

`POST` `/api/v1/{entity-type}/attestationPolicy`

The caller's token may only carry entity types listed in the registry setting `create_attestation_access_entities` (default `User`). The policy is created in `DRAFT` status and `result` holds the new policy's ID. If the caller is not allowed, or the name is already used, the API also returns 400 with `Invalid entity name`.

::: code-group
```shell [cURL]
curl --location --request POST '{registry-url}/api/v1/{entity-type}/attestationPolicy' \
--header 'Authorization: Bearer {access-token}' \
--header 'Content-Type: application/json' \
--data-raw '{
  "name": "schoolAffiliation",
  "type": "MANUAL",
  "attestorPlugin": "did:internal:ClaimPluginActor?entity=Teacher",
  "attestationProperties": {
    "school": "$.school"
  }
}'
```
```shell [HTTPie]
printf '{
  "name": "schoolAffiliation",
  "type": "MANUAL",
  "attestorPlugin": "did:internal:ClaimPluginActor?entity=Teacher",
  "attestationProperties": {
    "school": "$.school"
  }
}'| http POST '{registry-url}/api/v1/{entity-type}/attestationPolicy' \
 Authorization:'Bearer {access-token}' \
 Content-Type:'application/json'
```
:::

## List policies

`GET` `/api/v1/{entity-type}/attestationPolicies`

If the caller's token carries `{entity-type}`, `result` lists the entity type's policies: those defined in the schema, plus stored ones when the registry's `attestationPolicy.search_enabled` setting is `true` (off by default; the `search_attestation_db` variable in `application.yml` doesn't reach it, see [Environment Variable Reference](/registry/configure/environment-variables#more-registry-settings)). Otherwise `result` lists only the policies the caller created for that entity type.

::: code-group
```shell [cURL]
curl --location --request GET '{registry-url}/api/v1/{entity-type}/attestationPolicies' \
--header 'Authorization: Bearer {access-token}'
```
```shell [HTTPie]
http GET '{registry-url}/api/v1/{entity-type}/attestationPolicies' \
 Authorization:'Bearer {access-token}'
```
:::

## Update a policy

`PUT` `/api/v1/{entity-type}/attestationPolicy/{policy-id}`

Only the user who created the policy can update it. Send the full policy, as returned by the list API, with your changes, including its `osid`.

## Change a policy's status

`PUT` `/api/v1/{entity-type}/attestationPolicy/{policy-id}/{status}`

Sets the status of a policy you created. `{status}` is `DRAFT` or `PUBLISHED`. No request body is needed.

::: code-group
```shell [cURL]
curl --location --request PUT '{registry-url}/api/v1/{entity-type}/attestationPolicy/{policy-id}/PUBLISHED' \
--header 'Authorization: Bearer {access-token}'
```
```shell [HTTPie]
http PUT '{registry-url}/api/v1/{entity-type}/attestationPolicy/{policy-id}/PUBLISHED' \
 Authorization:'Bearer {access-token}'
```
:::

## Delete a policy

`DELETE` `/api/v1/{entity-type}/attestationPolicy/{policy-id}`

Deletes a policy you created. On success, `result` is `"deleted"`.

::: code-group
```shell [cURL]
curl --location --request DELETE '{registry-url}/api/v1/{entity-type}/attestationPolicy/{policy-id}' \
--header 'Authorization: Bearer {access-token}'
```
```shell [HTTPie]
http DELETE '{registry-url}/api/v1/{entity-type}/attestationPolicy/{policy-id}' \
 Authorization:'Bearer {access-token}'
```
:::

> `{registry-url}` is usually `http://localhost:{port}`. The port can be found under the `registry` section in the `docker-compose.yml` file and is usually `8081`.
