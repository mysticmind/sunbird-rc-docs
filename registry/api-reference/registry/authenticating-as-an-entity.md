---
title: "Generate token"
---

# Generate token

<ApiVersion spec="keycloak-api" />

A record's owner signs in to Keycloak to read, update and attest their own record. The Registry creates the owner's Keycloak user when the record is created or invited, if the schema has `ownershipAttributes` (and `enableLogin` is not `false`); the password is the default user password, `KEYCLOAK_DEFAULT_USER_PASSWORD` in `.env`.

## Request

Sign in with the password grant of the `registry-frontend` client:

<ApiOperation spec="keycloak-api" path="/auth/realms/{realm}/protocol/openid-connect/token" method="post" />

Important variables in the response body:

| Field          | In   | Type     | Description                                                        |
| -------------- | ---- | -------- | ------------------------------------------------------------------ |
| `access_token` | body | `string` | Send it as `Authorization: Bearer {access-token}`                  |
| `expires_in`   | body | `number` | Number of seconds before the access token expires                  |
| `token_type`   | body | `string` | `Bearer`                                                           |
| `scope`        | body | `string` | The scopes granted to the token                                    |

::: tip Token address
Request the token from the Keycloak address the Registry trusts as issuer (`OAUTH2_RESOURCES_0_URI`). With the Docker Compose setup that is `http://keycloak:8080`; from your machine, add `--resolve keycloak:8080:127.0.0.1` to curl. In production, use `https://<PUBLIC_HOST>`. A token from another address, such as `http://localhost:8080`, is rejected with 401. The realm is `sunbird-rc`.
:::
