---
title: "Generate admin token"
---

# Generate admin token

<ApiVersion spec="keycloak-api" />

Admin APIs, such as the [Schema APIs](/registry/api-reference/schema) and invites for schemas whose `inviteRoles` is `admin`, need a token that carries the realm role `admin`.

## Token for the admin-api client

The `sunbird-rc` realm ships a confidential client, `admin-api`, whose service account has the `admin` role. The Registry uses the same client. In the Docker Compose setup, `keycloak-init` sets its secret from `KEYCLOAK_SECRET` in `.env`, so there is nothing to set up in the Keycloak console: request a token with the client credentials grant.

<ApiOperation spec="keycloak-api" path="/auth/realms/{realm}/protocol/openid-connect/token" method="post" variant="generate-admin-token-2" />

::: warning Do not regenerate the admin-api secret in the console
The Registry signs in to Keycloak with the same secret (`sunbird_sso_admin_client_secret`). To change it, change `KEYCLOAK_SECRET` in `.env` and start the services again, so that `keycloak-init` and the Registry both pick it up.
:::

::: tip Token address
Request the token from the Keycloak address the Registry trusts as issuer (`OAUTH2_RESOURCES_0_URI`). With the Docker Compose setup that is `http://keycloak:8080`; from your machine, add `--resolve keycloak:8080:127.0.0.1` to curl. In production, use `https://<PUBLIC_HOST>`. A token from another address, such as `http://localhost:8080`, is rejected with 401. The realm is `sunbird-rc`.
:::

Important variables in the response body:

| Field          | In   | Type     | Description                                                        |
| -------------- | ---- | -------- | ------------------------------------------------------------------ |
| `access_token` | body | `string` | Send it as `Authorization: Bearer {access-token}`                  |
| `expires_in`   | body | `number` | Number of seconds before the access token expires                  |
| `token_type`   | body | `string` | `Bearer`                                                           |

## Token for a user with the admin role

A person can also get an admin token by signing in as a Keycloak user that has the `admin` realm role. The `admin` role already exists in the shipped realm. To create such a user in the Keycloak admin console (`http://localhost:8080/auth/` with the Docker Compose setup, signing in with `KEYCLOAK_ADMIN_USER` and `KEYCLOAK_ADMIN_PASSWORD` from `.env`):

* Select the `sunbird-rc` realm, open `Users` and click `Add user`.
* Fill in the user's details and click `Save`.
* In the `Credentials` tab, set a password and turn off `Temporary`.
* In the `Role Mappings` tab, select `admin` under `Available Roles` and click `Add selected`.

Then request a token with the password grant, through the `registry-frontend` client:

<ApiOperation spec="keycloak-api" path="/auth/realms/{realm}/protocol/openid-connect/token" method="post" variant="generate-admin-token-1" />

## Another client for a back-end service

To give a back-end service its own credentials instead of sharing `admin-api`, create a client in the `sunbird-rc` realm: set `Access Type` to `confidential`, turn on `Service Accounts Enabled`, add the `admin` role in the `Service Account Roles` tab, and copy the secret from the `Credentials` tab. Request its token as for `admin-api`, with its own `client_id` and `client_secret`.
