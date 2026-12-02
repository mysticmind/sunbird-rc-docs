---
title: "Get Attestation Certificate"
---

# Get Attestation Certificate

## Retrieve Attestation Certificate

`GET` `/api/v1/{entity-type}/{entity-id}/attestation/{attestation-name}/{attestation-id}`

#### Path Parameters

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| entity-name | String | Yes | Name of Entity for which attestation was raised |
| entity-id | String | Yes | ID of entity for which attestation was raised |
| attestation-name | String | Yes | Name of attestation for that entity-type |
| attestation-id | String | Yes | ID of the attestation for that record of entity |

#### Headers

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| accept | String | Yes | Set to `application/pdf, application/json, text/html, image/svg+xml` |
| template | String | No | if `enable_external_templates` is set to true, send in a url which has html template |
| template-key | String | No | A key pointing to html template which is present in `Schema` |
| access-token | String | No | Set to `Bearer {access-token}` if roles in schema is not anonymous. Else authorization can be empty |

:::: tabs
== 200: OK Successful retrieval of certification

```markup
PDF File
```
::::

### Usage

::: code-group
```shell [cURL]
curl --location --request GET '{registry-url}/api/v1/{entity-type}/{entity-id}/attestation/{attestation-name}/{attestation-id}' \
--header 'Accept: application/pdf' \
--header 'template: {url}' \
--header 'Authorization: Bearer {access-token}'
```
```shell [HTTPie]
http GET '{registry-url}/api/v1/{entity-type}/{entity-id}/attestation/{attestation-name}/{attestation-id}' \
 Accept:'application/pdf' \
 template:'{url}' \
 Authorization:'Bearer {access-token}'
```
:::

> `{registry-url}` is usually `http://localhost:{port}`. The port can be found under the `registry` section in the `docker-compose.yml` file and is usually `8081`
