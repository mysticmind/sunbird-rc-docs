---
title: "DigiLocker MeriPehchaan SSO"
---

# DigiLocker MeriPehchaan SSO

To surface the DigiLocker MeriPehchaan SSO login button, use Keycloak's own login theme instead of the default custom theme.

This login needs NONCE validation turned off in Keycloak (`VALIDATE_NONCE=false`). Sunbird RC's published Keycloak image supports that setting; see [Custom Keycloak build](/registry/identity/identity-providers#custom-keycloak-build).

::: info
**Prerequisites**

* Keycloak
* A [DigiLocker partner account](https://www.digilocker.gov.in/web/partners/)
* Client secrets generated via [APISetu's DigiLocker resource center](https://apisetu.gov.in/digilocker)
* Redirect URL set to `<domain>/auth/realms/sunbird-rc/broker/<alias>/endpoint`, where `<alias>` is the identity provider's alias in Keycloak (`oidc` by default)
:::

:::: steps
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
### Enable the default Keycloak theme

Clients → `registry-frontend` → Login Theme → `keycloak` → Save.
:::
::::

