---
title: "SSO with existing systems"
---

# SSO with existing systems

Standard OAuth-based integration.

:::: steps
::: step
### Onboard a new API client
:::

::: step
### Set up the redirect URL and valid origin
:::

::: step
### Configure scope-field mapping, if required
:::
::::

In Keycloak 14 (the `sunbird-rc-keycloak` image), in realm **sunbird-rc**: Clients → Create, set **Valid Redirect URIs** and **Web Origins**, then add any scope-field mappings under the client's **Mappers** tab.

::: card
[Digilocker Meripehchaan SSO](/registry/identity/digilocker-meripehchaan-sso)
:::

