---
title: "Custom passwords"
description: "Let record owners set their own password when they are invited."
---

# Custom passwords

Let record owners choose their own password at invitation, instead of the default one. This uses the `Student` schema
from [Create your own schemas](/registry/schemas/creating-your-own-schemas), with the [Docker Compose setup](/registry/install/docker-compose).

::::: steps
:::: step
### Name the password field in the schema

In `ownershipAttributes`, `password` points at the field that carries it; the `Student` schema uses `passwordToken`:

```json
"ownershipAttributes": [
  { "email": "/email", "mobile": "/phoneNumber", "userId": "/phoneNumber", "password": "/passwordToken" }
]
```

The field must also be in the schema's `properties`. Put `Student.json` in `schemas/` and restart the Registry
(`docker compose restart registry && docker compose up -d --wait registry`).
::::

:::: step
### Invite with a password

```bash
REGISTRY=http://localhost:8081
curl -sS -X POST "$REGISTRY/api/v1/Student/invite" -H 'Content-Type: application/json' \
  -d '{"name": "Asha Rao", "phoneNumber": "9000000005", "email": "asha@upps.in", "school": "UP Public School", "passwordToken": "asha@12345"}'
```

The Registry creates the record and the owner's Keycloak account with that password, and drops the field from the
record: it's never stored or returned.
::::

:::: step
### Sign in with it

Ask Keycloak at `keycloak:8080`, the address the Registry trusts (see [Try it](/registry/install/docker-compose#try-it)), then read the record:

```bash
TOKEN=$(curl -sS --resolve keycloak:8080:127.0.0.1 http://keycloak:8080/auth/realms/sunbird-rc/protocol/openid-connect/token \
  -d client_id=registry-frontend -d grant_type=password -d username=9000000005 --data-urlencode 'password=asha@12345' \
  | jq -r .access_token)
curl -sS "$REGISTRY/api/v1/Student" -H "Authorization: Bearer $TOKEN"
```
::::
:::::

::: warning
The password applies only when the account is created: updating the record doesn't change it, and an existing account
keeps its password. Without a password in the invitation, the default applies (`KEYCLOAK_DEFAULT_USER_PASSWORD` in
`.env`, the Registry's `sunbird_keycloak_user_password`).
:::
