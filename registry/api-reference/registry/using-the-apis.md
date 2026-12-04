---
title: "Using the APIs"
description: "A walkthrough of the Registry APIs, from invite to attestation, and how to get tokens for owners and admins."
---

# Using the APIs

<ApiVersion spec="keycloak-api" />

The following guide walks you through the different Registry APIs using the example of a student-teacher registry.

::: info What this guide assumes
It assumes `Teacher` and `Student` schemas whose `inviteRoles` include `anonymous` (so the invites need no token), whose `ownershipAttributes.userId` points at `phoneNumber`, and, for the claim at the end, a `Student` attestation policy whose attestor is `Teacher`. The [Docker Compose example](/registry/install/docker-compose) ships a different schema, `Learner`: there, invite with an [admin token](/registry/api-reference/registry/using-the-apis#generate-an-admin-token) and sign in with the learner's email address. Its `try.sh` runs that flow end to end.
:::

## Inviting an entity

We can create entities in the registry using the [Invite Entity API Endpoint](/registry/api-reference/registry#invite-an-entity). Invited records are not signed; see the note on that page.

To create a `Teacher` entity named Pranav Agate who teaches Math at UP Public School, we would make the following API call:

::: code-group
```shell [cURL]
curl --location \
	--request 'POST' \
	--header 'content-type: application/json' \
	--data-raw '{
		"name": "Pranav Agate",
		"phoneNumber": "1234567890",
		"email": "pranav@upps.in",
		"subject": "Math",
		"school": "UP Public School"
	}' \
	'http://localhost:8081/api/v1/Teacher/invite'
```
```shell [HTTPie]
echo '{
	"name": "Pranav Agate",
	"phoneNumber": "1234567890",
	"email": "pranav@upps.in",
	"subject": "Math",
	"school": "UP Public School"
}' | http post \
	'http://localhost:8081/api/v1/Teacher/invite' \
	'content-type: application/json'
```
:::

This will store the entity in the registry and return the following object:

```json
{
	"id": "sunbird-rc.registry.invite",
	"ver": "1.0",
	"ets": 1634198998956,
	"params": {
		"resmsgid": "",
		"msgid": "3ee6a76f-d6c8-4262-a7ee-ddbe66fcb127",
		"err": "",
		"status": "SUCCESSFUL",
		"errmsg": ""
	},
	"responseCode": "OK",
	"result": { "Teacher": { "osid": "1-9d6099fc-2c01-4714-bceb-55ff28c482f9" } }
}
```

Important variables in the response body:

| Field                       | In   | Type     | Description                                                                                    |
| --------------------------- | ---- | -------- | ---------------------------------------------------------------------------------------------- |
| `result.{entity-type}.osid` | body | `string` | The ID of the created record, used to read and change it                                       |

## Requesting access to an entity's data

There are two ways to get a token for the `Teacher`: sign in through the browser (the OAuth 2.0 authorization code flow, this section), or send the username and password directly ([Generate a token](#generate-a-token), simpler for scripts and tests).

::: tip Token address
Request tokens from the Keycloak address the Registry trusts as issuer (`OAUTH2_RESOURCES_0_URI`). With the Docker Compose setup that is `http://keycloak:8080`; from your machine, add `--resolve keycloak:8080:127.0.0.1` to curl (for the browser and HTTPie, add `127.0.0.1 keycloak` to your hosts file instead). In production, use `https://<PUBLIC_HOST>`. A token from another address, such as `http://localhost:8080`, is rejected with 401.
:::

To go through the browser flow, we must first decide which scope to request. In this case, we will be requesting the `openid` scope. Then, we must construct a URL that sends the entity to Keycloak's sign-in page as follows:

> The following example has been indented and split into multiple lines for readability only.

```
# Keycloak's authorization endpoint
http://keycloak:8080/auth/realms/sunbird-rc/protocol/openid-connect/auth?
 scope=openid& # The space separated list of scopes we want the entity to grant us access to
 response_type=code& # Return an authorization code once the entity grants access
 redirect_uri=*& # Send the code to this URL
 client_id=registry-frontend # The client requesting access to the entity's data
```

Here is what the URL looks like when it's url-encoded:

`http://keycloak:8080/auth/realms/sunbird-rc/protocol/openid-connect/auth?scope=openid&response_type=code&redirect_uri=*&client_id=registry-frontend`

Open the URL and sign in as an entity. In this case, we can sign in as the `Teacher` entity we created in the [Inviting an entity section](#inviting-an-entity): enter `1234567890` as the username and the default user password as the password.

> Here, `registry-frontend` is the preconfigured client we use to make requests to keycloak. The default password for all entities is the value of `KEYCLOAK_DEFAULT_USER_PASSWORD` in your `.env` file.

The shipped `registry-frontend` client does not ask for consent, so Keycloak redirects straight after sign-in. (To make users approve access first, turn on `Consent Required` for the client in the Keycloak console; they then see a screen asking them to grant access to `Registry Frontend`.)

The redirect goes to the `redirect_uri` with the response appended. You will see an error page, as we have not set up a frontend application to parse the response and request an access token automatically. For this example (and to gain a better understanding of how the flow works), we will parse keycloak's response manually.

Notice that the URL query parameters contain two variables: `session_state` and `code`. The `code` parameter is of most importance here: it is a one-time code that will allow us to retrieve an access token with access to the entity's data. Copy the value of the `code` parameter (everything after `code=` in the URL). To retrieve an access token, we make the following request:

::: code-group
```shell [cURL]
curl --location \
	--resolve keycloak:8080:127.0.0.1 \
	--request POST \
	--header 'content-type: application/x-www-form-urlencoded' \
	--data 'client_id=registry-frontend' \
	--data 'code={code}' \
	--data 'redirect_uri=*' \
	--data 'grant_type=authorization_code' \
	'http://keycloak:8080/auth/realms/sunbird-rc/protocol/openid-connect/token'
```
```shell [HTTPie]
http --form post \
	'http://keycloak:8080/auth/realms/sunbird-rc/protocol/openid-connect/token' \
	'content-type: application/x-www-form-urlencoded' \
	'client_id=registry-frontend' \
	'code={code}' \
	'redirect_uri=*' \
	'grant_type=authorization_code'
```
:::

> If you get a `invalid_grant: Code not valid` error, just go through the consent flow again. The `code` expires quickly, so try to make the request for the access token as soon as you get redirected to the redirect URL!

This API call should return a JSON object as follows:

```json
{
	"access_token": "eyJhbGciOiJSUzI1NiIsInR5cCIgOiAiSldUIiwia2lk...2cSSaBKuB58I2OYDGw",
	"expires_in": 300,
	"not-before-policy": 0,
	"refresh_expires_in": 1800,
	"refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCIgOiAiSldUIiwia2lk...9HulwVv12bBDUdU_nidZXo",
	"scope": "openid email profile",
	"session_state": "300f8a46-e430-4fd6-92aa-a2d337d7343e",
	"token_type": "Bearer"
}
```

Important variables in the response body:

| Field          | In   | Type     | Description                                                                    |
| -------------- | ---- | -------- | ------------------------------------------------------------------------------ |
| `access_token` | body | `string` | Send it as `Authorization: Bearer {access-token}`                              |
| `expires_in`   | body | `number` | Number of seconds before the access token expires                              |
| `token_type`   | body | `string` | `Bearer`                                                                       |
| `scope`        | body | `string` | The scopes granted; it contains `openid`, the scope requested above            |

Once we have the access token, we can start retrieving and modifying entity data.

## Generate a token

A record's owner signs in to Keycloak to read, update and attest their own record. The Registry creates the owner's Keycloak user when the record is created or invited, if the schema has `ownershipAttributes` (and `enableLogin` is not `false`); the password comes from the record field that `ownershipAttributes.password` points to, or else is the default user password, `KEYCLOAK_DEFAULT_USER_PASSWORD` in `.env`.

Sign in with the password grant of the `registry-frontend` client:

<ApiOperation spec="keycloak-api" path="/auth/realms/{realm}/protocol/openid-connect/token" method="post" />

Important variables in the response body:

| Field          | In   | Type     | Description                                                        |
| -------------- | ---- | -------- | ------------------------------------------------------------------ |
| `access_token` | body | `string` | Send it as `Authorization: Bearer {access-token}`                  |
| `expires_in`   | body | `number` | Number of seconds before the access token expires                  |
| `token_type`   | body | `string` | `Bearer`                                                           |
| `scope`        | body | `string` | The scopes granted to the token                                    |

Request the token from the Keycloak address the Registry trusts as issuer: see the token address note under [Requesting access to an entity's data](#requesting-access-to-an-entitys-data). The realm is `sunbird-rc`.

This password grant needs no browser, which makes it the usual choice for scripts and tests; the shipped `registry-frontend` client allows it.

So to authenticate as the `Teacher` entity we just created, we would make the following API call:

::: code-group
```shell [cURL]
curl --location \
	--resolve keycloak:8080:127.0.0.1 \
	--request POST \
	--header 'content-type: application/x-www-form-urlencoded' \
	--data 'client_id=registry-frontend' \
	--data 'username=1234567890' \
	--data 'password={password}' \
	--data 'grant_type=password' \
	'http://keycloak:8080/auth/realms/sunbird-rc/protocol/openid-connect/token'
```
```shell [HTTPie]
http --form post \
	'http://keycloak:8080/auth/realms/sunbird-rc/protocol/openid-connect/token' \
	'content-type: application/x-www-form-urlencoded' \
	'client_id=registry-frontend' \
	'username=1234567890' \
	'password={password}' \
	'grant_type=password'
```
:::

> Here, `registry-frontend` is the preconfigured client we use to make requests to keycloak. The default password for all entities is the value of `KEYCLOAK_DEFAULT_USER_PASSWORD` in your `.env` file.

This API call should return a JSON object as follows:

```json
{
	"access_token": "eyJhbGciOiJSUzI1NiIsInR5cCIgOiAiSldUIiwia2lk...2cSSaBKuB58I2OYDGw",
	"expires_in": 300,
	"not-before-policy": 0,
	"refresh_expires_in": 1800,
	"refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCIgOiAiSldUIiwia2lk...9HulwVv12bBDUdU_nidZXo",
	"scope": "email profile",
	"session_state": "300f8a46-e430-4fd6-92aa-a2d337d7343e",
	"token_type": "Bearer"
}
```

## Retrieving an entity

We can retrieve entities in the registry using the [Retrieve Entity API Endpoint](/registry/api-reference/registry#get-an-entity-by-id).

So to retrieve the entity we created earlier, we would make the following request:

::: code-group
```shell [cURL]
curl --location \
	--request GET \
	--header 'content-type: application/json' \
	--header 'authorization: bearer {access-token}' \
	'http://localhost:8081/api/v1/Teacher/{id}'
```
```shell [HTTPie]
http get \
	'http://localhost:8081/api/v1/Teacher/{id}' \
	'authorization: bearer {access-token}'
```
:::

> Replace the `{id}` above with the entity's `osid` you saved from the create entity request. Replace the `{access-token}` with the `Teacher` entity's access token from the consent/authentication step.

This will return the entity's JSON representation as follows:

```json
{
	"phoneNumber": "1234567890",
	"school": "UP Public School",
	"subject": "Math",
	"name": "Pranav Agate",
	"osid": "{id}",
	"osOwner": ["{owner-id}"],
	"_osState/school": "DRAFT"
}
```

Important variables in the response body:

| Field              | In   | Type     | Description                                                                                                                                                                                                                            |
| ------------------ | ---- | -------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `osOwner`          | body | `array`  | Keycloak user IDs of the record's owners.                                                                                                                                                                                              |
| `_osState/{field}` | body | `string` | State of an attestable field. Can be `DRAFT` (when it has not been sent for attestation), `ATTESTATION_REQUESTED` (when sent for attestation), `PUBLISHED` (when successfully attested), `REJECTED` (when rejected by the attestor) and `INVALID` (when the value changed after it was attested) |

## Updating an entity

We can update entities in the registry using the [Update Entity API Endpoint](/registry/api-reference/registry#update-an-entity).

So to update the subject our `Teacher` entity Pranav Agate teaches to `Biology`, we would make the following API call:

::: code-group
```shell [cURL]
curl --location \
	--request 'PUT' \
	--header 'content-type: application/json' \
	--header 'authorization: bearer {access-token}' \
	--data-raw '{
		"name": "Pranav Agate",
		"phoneNumber": "1234567890",
		"email": "pranav@upps.in",
		"subject": "Biology",
		"school": "UP Public School"
	}' \
	'http://localhost:8081/api/v1/Teacher/{id}'
```
```shell [HTTPie]
echo '{
	"name": "Pranav Agate",
	"phoneNumber": "1234567890",
	"email": "pranav@upps.in",
	"subject": "Biology",
	"school": "UP Public School"
}' | http put \
	'http://localhost:8081/api/v1/Teacher/{id}' \
	'content-type: application/json' \
	'authorization: bearer {access-token}'
```
:::

> Replace the `{id}` above with the entity's `osid` you saved from the create entity request. Replace the `{access-token}` with the `Teacher` entity's access token from the consent/authentication step.

> The Registry merges the body into the stored record: fields you leave out keep their values. For an array property, send the whole array: items keep their `osid`, items without one are added, and items you leave out are removed. If the record has a signed credential, the update revokes it and issues a new one.

This will update the entity in the registry and return the following object:

```json
{
	"id": "sunbird-rc.registry.update",
	"ver": "1.0",
	"ets": 1634371946769,
	"params": {
		"resmsgid": "",
		"msgid": "d51e6e6a-027d-4a42-84bb-2ce00e31d993",
		"err": "",
		"status": "SUCCESSFUL",
		"errmsg": ""
	},
	"responseCode": "OK"
}
```

## Deleting an entity

We can delete entities in the registry using the [Delete Entity API Endpoint](/registry/api-reference/registry#delete-an-entity).

So to delete our `Teacher` entity, we would make the following API call:

::: code-group
```shell [cURL]
curl --location \
	 --request 'DELETE' \
	 --header 'content-type: application/json' \
	 --header 'authorization: bearer {access-token}' \
	 'http://localhost:8081/api/v1/Teacher/{id}'
```
```shell [HTTPie]
http DELETE \
	'http://localhost:8081/api/v1/Teacher/{id}' \
	'content-type: application/json' \
	'authorization: bearer {access-token}'
```
:::

> Replace the `{id}` above with the entity's `osid` you saved from the create entity request. Replace the `{access-token}` with the `Teacher` entity's access token from the consent/authentication step.

This will delete the entity in the registry and return the following object:

```json
{
	"id": "sunbird-rc.registry.delete",
	"ver": "1.0",
	"ets": 1634371946769,
	"params": {
		"resmsgid": "",
		"msgid": "d51e6e6a-027d-4a42-84bb-2ce00e31d993",
		"err": "",
		"status": "SUCCESSFUL",
		"errmsg": ""
	},
	"responseCode": "OK"
}
```

## Making a claim

To make a claim, we can use the [Raise An Attestation API Endpoint](/registry/api-reference/claims-api#raise-an-attestation). A claim is raised against one of the attestation policies defined in the entity's schema (`_osConfig.attestationPolicies`, see [Schema Configuration](/registry/schemas/schema-configuration)).

First, let us create a `Student` entity named Prashant Joshi who also goes to UP Public School:

::: code-group
```shell [cURL]
curl --location \
	--request 'POST' \
	--header 'content-type: application/json' \
	--data-raw '{
		"name": "Prashant Joshi",
		"phoneNumber": "9876543210",
		"email": "prashant@upps.in",
		"school": "UP Public School"
	}' \
	'http://localhost:8081/api/v1/Student/invite'
```
```shell [HTTPie]
echo '{
	"name": "Prashant Joshi",
	"phoneNumber": "9876543210",
	"email": "prashant@upps.in",
	"school": "UP Public School"
}' | http post \
	'http://localhost:8081/api/v1/Student/invite' \
	'content-type: application/json'
```
:::

Next, we can get an access token for Prashant by either making a POST request to the authentication server (see [Generate a token](#generate-a-token) to know how to do that) OR by requesting entity consent to access their data (see [Requesting access to an entity's data](#requesting-access-to-an-entitys-data) to know how to do that).

Then, we can send the claim (that Prashant is a student at UP Public School) for attestation by making the following request:

::: code-group
```shell [cURL]
curl --location \
	--request 'POST' \
	--header 'content-type: application/json' \
	--header 'authorization: bearer {access-token}' \
	--data-raw '{
		"entityName": "Student",
		"entityId": "{id}",
		"name": "{attestation-name}"
	}' \
	'http://localhost:8081/api/v1/send'
```
```shell [HTTPie]
echo '{
	"entityName": "Student",
	"entityId": "{id}",
	"name": "{attestation-name}"
}' | http post \
	'http://localhost:8081/api/v1/send' \
	'content-type: application/json' \
	'authorization: bearer {access-token}'
```
:::

> Replace the `{id}` above with the entity's `osid` you saved from the create entity request, and `{attestation-name}` with the `name` of the attestation policy in the `Student` schema. Replace the `{access-token}` with the `Student` entity's access token from the consent/authentication step.

This will send the claim for attestation and return the following object:

```json
{
	"id": "sunbird-rc.registry.send",
	"ver": "1.0",
	"ets": 1634371946769,
	"params": {
		"resmsgid": "",
		"msgid": "ksi38Dsl-8dIw-492j-6vlS-84KRe0Csop35",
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

The attestor (here, a `Teacher`) can then list the claims sent to them with the [Get All Claims API Endpoint](/registry/api-reference/claims-api#get-all-claims) (`GET /api/v1/Teacher/claims`). The `id` of each claim in the response is the `{claim-id}` used to attest it.

## Attesting or rejecting a claim

We can attest/reject an entity's claim using the [Attest Claim API Endpoint](/registry/api-reference/claims-api#attest-a-claim).

So to attest the claim we made in the previous section (that Prashant is a student at UP Public School), we make the following request:

::: code-group
```shell [cURL]
curl --location \
	--request 'POST' \
	--header 'content-type: application/json' \
	--header 'authorization: bearer {access-token}' \
	--data-raw '{
		"action": "GRANT_CLAIM"
	}' \
	'http://localhost:8081/api/v1/Teacher/claims/{claim-id}/attest'
```
```shell [HTTPie]
echo '{
	"action": "GRANT_CLAIM"
}' | http post \
	'http://localhost:8081/api/v1/Teacher/claims/{claim-id}/attest' \
	'content-type: application/json' \
	'authorization: bearer {access-token}'
```
:::

> Replace the `{claim-id}` above with the claim `id` from the Get All Claims response. Replace the `{access-token}` with the `Teacher` entity's access token from the consent/authentication step. Replace `GRANT_CLAIM` with `REJECT_CLAIM` to reject the claim instead.

This will attest/reject the claim and return HTTP 200 with a JSON body whose `status` is `SUCCESSFUL`.

## Generate an admin token

Admin APIs, such as the [Schema APIs](/registry/api-reference/schema) and invites for schemas whose `inviteRoles` is `admin`, need a token that carries the realm role `admin`.

### Token for the admin-api client

The `sunbird-rc` realm ships a confidential client, `admin-api`, whose service account has the `admin` role. The Registry uses the same client. In the Docker Compose setup, `keycloak-init` sets its secret from `KEYCLOAK_SECRET` in `.env`, so there is nothing to set up in the Keycloak console: request a token with the client credentials grant.

<ApiOperation spec="keycloak-api" path="/auth/realms/{realm}/protocol/openid-connect/token" method="post" variant="generate-admin-token-2" />

::: warning Do not regenerate the admin-api secret in the console
The Registry signs in to Keycloak with the same secret (`sunbird_sso_admin_client_secret`). To change it, change `KEYCLOAK_SECRET` in `.env` and start the services again, so that `keycloak-init` and the Registry both pick it up.
:::

Request the token from the Keycloak address the Registry trusts as issuer: see the token address note under [Requesting access to an entity's data](#requesting-access-to-an-entitys-data). The realm is `sunbird-rc`.

Important variables in the response body:

| Field          | In   | Type     | Description                                                        |
| -------------- | ---- | -------- | ------------------------------------------------------------------ |
| `access_token` | body | `string` | Send it as `Authorization: Bearer {access-token}`                  |
| `expires_in`   | body | `number` | Number of seconds before the access token expires                  |
| `token_type`   | body | `string` | `Bearer`                                                           |

### Token for a user with the admin role

A person can also get an admin token by signing in as a Keycloak user that has the `admin` realm role. The `admin` role already exists in the shipped realm. To create such a user in the Keycloak admin console (`http://localhost:8080/auth/` with the Docker Compose setup, signing in with `KEYCLOAK_ADMIN_USER` and `KEYCLOAK_ADMIN_PASSWORD` from `.env`):

* Select the `sunbird-rc` realm, open `Users` and click `Add user`.
* Fill in the user's details and click `Save`.
* In the `Credentials` tab, set a password and turn off `Temporary`.
* In the `Role Mappings` tab, select `admin` under `Available Roles` and click `Add selected`.

Then request a token with the password grant, through the `registry-frontend` client:

<ApiOperation spec="keycloak-api" path="/auth/realms/{realm}/protocol/openid-connect/token" method="post" variant="generate-admin-token-1" />

### Another client for a back-end service

To give a back-end service its own credentials instead of sharing `admin-api`, create a client in the `sunbird-rc` realm: set `Access Type` to `confidential`, turn on `Service Accounts Enabled`, add the `admin` role in the `Service Account Roles` tab, and copy the secret from the `Credentials` tab. Request its token as for `admin-api`, with its own `client_id` and `client_secret`.
