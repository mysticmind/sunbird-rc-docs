---
title: "Custom passwords"
---

# Custom passwords

Configure a schema so entities can set their own password, using a Student example.

::::: steps
:::: step
### Configure the schema

Save this as `schemas/Student.json` (in the [Docker Compose setup](/registry/install/docker-compose)) and restart the Registry with `docker compose restart registry && docker compose up -d --wait registry`. To create it through the [Schema API](/registry/api-reference/schema#create-a-schema) instead, send it as a string in the `schema` field.

```json [Student.json]
{
  "$schema": "http://json-schema.org/draft-07/schema",
  "type": "object",
  "title": "Student",
  "properties": { "Student": { "$ref": "#/definitions/Student" } },
  "required": ["Student"],
  "definitions": {
    "Student": {
      "$id": "#/properties/Student",
      "type": "object",
      "required": ["name", "phoneNumber", "email", "school"],
      "properties": {
        "name": { "type": "string" },
        "phoneNumber": { "type": "string" },
        "email": { "type": "string" },
        "school": { "type": "string" },
        "password": { "type": "string", "minLength": 8 }
      }
    }
  },
  "_osConfig": {
    "uniqueIndexFields": ["phoneNumber"],
    "ownershipAttributes": [
      { "email": "/email", "mobile": "/phoneNumber", "userId": "/phoneNumber", "password": "/password" }
    ],
    "inviteRoles": ["anonymous"]
  }
}
```

::: warning
If `password` isn't set as an ownership attribute, Sunbird RC falls back to the default password configured in the registry environment (`sunbird_keycloak_user_password`, used when `sunbird_keycloak_user_set_password=true`). Passwords only apply at creation: they can't be changed via the update-entity API, and if the user account already exists (created by another entity), the password won't be updated.
:::
::::

:::: step
### Invite the entity

Via the [Invite Entity API Endpoint](/registry/api-reference/registry#invite-an-entity):

::: code-group
```shell [cURL]
curl --location --request POST 'http://localhost:8081/api/v1/Student/invite' \
--header 'Content-Type: application/json' \
--data-raw '{ "name": "Pranav Agate", "phoneNumber": "1234567890", "email": "pranav@upps.in", "school": "UP Public School", "password": "pranav@1234" }'
```
```shell [HTTPie]
printf '{ "name": "Pranav Agate", "phoneNumber": "1234567890", "email": "pranav@upps.in", "school": "UP Public School", "password": "pranav@1234" }'| http POST 'http://localhost:8081/api/v1/Student/invite' \
 Content-Type:'application/json'
```
:::

This creates the entity and a matching IAM (Keycloak) user with that password.
::::

:::: step
### Get an access token

Ask Keycloak for the token at `http://keycloak:8080`, the address the Registry knows it by: a token's issuer must match it (see [Try it](/registry/install/docker-compose#try-it)). `--resolve` points that name at your machine.

```shell
curl --resolve keycloak:8080:127.0.0.1 'http://keycloak:8080/auth/realms/sunbird-rc/protocol/openid-connect/token' \
--data-urlencode 'client_id=registry-frontend' \
--data-urlencode 'username=1234567890' \
--data-urlencode 'password=pranav@1234' \
--data-urlencode 'grant_type=password'
```
::::

:::: step
### Retrieve the entity

Via the [Retrieve Entity API Endpoint](/registry/api-reference/registry#get-an-entity):

::: code-group
```shell [cURL]
curl --location --request GET 'http://localhost:8081/api/v1/Student' \
--header 'Authorization: Bearer {access-token}'
```
```shell [HTTPie]
http GET 'http://localhost:8081/api/v1/Student' \
 Authorization:'Bearer {access-token}'
```
:::

The password is never returned; it's only used at Keycloak account creation and isn't stored in the entity record.
::::
:::::

