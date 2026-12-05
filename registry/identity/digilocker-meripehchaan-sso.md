---
title: "DigiLocker MeriPehchaan SSO"
description: "Let record owners sign in to the Registry with DigiLocker MeriPehchaan, through Keycloak."
---

# DigiLocker MeriPehchaan SSO

Let record owners sign in with DigiLocker MeriPehchaan, through Keycloak. DigiLocker doesn't return the nonce Keycloak sends, so nonce checking must be off: Sunbird RC's Keycloak image (`sunbird-rc-keycloak`) can turn it off, stock Keycloak can't (see [Custom Keycloak build](/registry/identity/identity-providers#custom-keycloak-build)).

::: info
**Prerequisites**

* A [DigiLocker partner account](https://www.digilocker.gov.in/web/partners/)
* Client secrets generated via [APISetu's DigiLocker resource center](https://apisetu.gov.in/digilocker)
* Redirect URL set to `<domain>/auth/realms/sunbird-rc/broker/<alias>/endpoint`, where `<alias>` is the identity provider's alias in Keycloak (`oidc` by default)
:::

:::: steps
::: step
### Turn off nonce checking

Set `VALIDATE_NONCE=false` on Keycloak. With Docker Compose, in a `docker-compose.override.yml` next to `docker-compose.yml` (Compose reads it on top):

```yaml [docker-compose.override.yml]
services:
  keycloak:
    environment:
      VALIDATE_NONCE: 'false'
```

Then `docker compose up -d --wait keycloak`. With Helm, set `keycloak: { extraEnv: { VALIDATE_NONCE: "false" } }` in your values file and upgrade.
:::

::: step
### Add the identity provider in Keycloak

Keycloak admin console (`<domain>/auth/admin/`), realm **sunbird-rc** → Identity Providers → Add provider → **OpenID Connect v1.0**.
:::

::: step
### Set the endpoints

| Setting               | Value                                                              |
| --------------------- | ------------------------------------------------------------------ |
| Authorization URL     | `https://digilocker.meripehchaan.gov.in/public/oauth2/1/authorize` |
| Token URL             | `https://digilocker.meripehchaan.gov.in/public/oauth2/2/token`     |
| Disable User Info     | On                                                                 |
| Client Authentication | Client secret sent as post                                         |
| Prompt                | consent                                                            |
| Use PKCE              | Enabled, method `S256`                                             |

Set the Client Id / Client Secret generated in the DigiLocker partner portal.
:::

::: step
### Show the DigiLocker button

The `sunbird-rc` login theme (OTP sign-in) has no identity-provider buttons: switch the client to Keycloak's own theme.
Clients → `registry-frontend` → Login Theme → `keycloak` → Save.
:::
::::

