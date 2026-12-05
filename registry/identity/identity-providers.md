---
title: "Identity providers and SSO"
description: "Use Keycloak or another OpenID Connect provider with the Registry, connect existing login systems, and build Sunbird RC's Keycloak yourself."
---

# Identity providers and SSO

An identity provider does two things for the Registry: it issues the tokens the Registry checks, and it creates record owners' accounts. Any OpenID Connect provider can issue the tokens. For creating owner accounts, Keycloak is the supported provider; the Auth0 and generic-IAM providers are experimental.

## Configure the registry core

```bash
oauth2_resource_uri=https://<domain>/auth/realms/sunbird-rc
oauth2_resource_email_path=email
oauth2_resource_consent_path=consent
oauth2_resource_roles_path=realm_access.roles
oauth2_resource_entity_path=entity
oauth2_resource_user_id_path=sub
```

The values shown are the defaults, apart from the address. The setups set the address as `OAUTH2_RESOURCES_0_URI`, which sets the same property.

| Platform   | `oauth2_resource_uri`                            |
| ---------- | ------------------------------------------------ |
| Keycloak   | `https://keycloak-domain/auth/realms/sunbird-rc` |
| Auth0      | `https://xxxx.us.auth0.com/` (API domain)        |
| FusionAuth | The tenant's configured issuer URL               |

## Enabling user-account creation on a new IAM platform

Sunbird RC ships **three** submodules under [`java/middleware/registry-middleware`](https://github.com/Sunbird-RC/sunbird-rc-core/tree/{{version:registry}}/java/middleware/registry-middleware):

| Submodule      | Keycloak                                           | auth0                                       | generic-iam                                       |
| -------------- | -------------------------------------------------- | ------------------------------------------- | ------------------------------------------------- |
| Status         | Supported                                          | Experimental                                | Experimental                                      |
| Path           | `java/middleware/registry-middleware/keycloak`     | `java/middleware/registry-middleware/auth0` | `java/middleware/registry-middleware/generic-iam` |
| Provider class | `dev.sunbirdrc.auth.keycloak.KeycloakProviderImpl` | `dev.sunbirdrc.auth.auth0.Auth0ProviderImpl` | `dev.sunbirdrc.auth.genericiam.AuthProviderImpl`  |

Identity providers are only loaded when `authentication_enabled=true`. To support a different platform, take one of two paths.

:::::: tabs
== Build a submodule

:::: steps
::: step
#### Create the submodule

Under `java/middleware/registry-middleware`.
:::

::: step
#### Implement IdentityProvider

Implement the [`IdentityProvider`](https://github.com/Sunbird-RC/sunbird-rc-core/blob/{{version:registry}}/java/middleware/registry-middleware/identity-provider/src/main/java/dev/sunbirdrc/registry/identity_providers/providers/IdentityProvider.java) interface (returns an `IdentityManager`); see the [Keycloak implementation](https://github.com/Sunbird-RC/sunbird-rc-core/blob/{{version:registry}}/java/middleware/registry-middleware/keycloak/src/main/java/dev/sunbirdrc/auth/keycloak/KeycloakProviderImpl.java) as an example.
:::

::: step
#### Implement IdentityManager

[`IdentityManager`](https://github.com/Sunbird-RC/sunbird-rc-core/blob/{{version:registry}}/java/middleware/registry-middleware/identity-provider/src/main/java/dev/sunbirdrc/registry/identity_providers/pojos/IdentityManager.java) handles user creation and returns the user id.
:::

::: step
#### Register as a Service Provider

Under `META-INF/services`: file name is the fully-qualified SPI name, contents are the fully-qualified implementation name.
:::

::: step
#### Point the registry at it

Set `identity_provider` to your new implementation's fully qualified class name.
:::
::::

== Build an external wrapper

Skip the submodule and build an external wrapper service exposing an API to create users in your IAM platform, following [this API spec](https://github.com/Sunbird-RC/sunbird-rc-core/blob/6a99ab9d564ef0518ff5fa8f6730a58e51808f6d/services/sample-fusionauth-service/api-spec.yml). A [sample FusionAuth implementation](https://github.com/Sunbird-RC/sunbird-rc-core/tree/6a99ab9d564ef0518ff5fa8f6730a58e51808f6d/services/sample-fusionauth-service) is provided.

::: info
Both links are pinned to a historical commit; the `services/` directory has since evolved, but the commit links still resolve.
:::

Then set these as OS environment variables (the generic-IAM provider reads `sunbird_sso_url` from the process environment; its default is `http://localhost:3990/fusionauth/api/v1/user`):

```bash
identity_provider=dev.sunbirdrc.auth.genericiam.AuthProviderImpl
sunbird_sso_url=http://<wrapper-host>:3990/fusionauth/api/v1/user
```

`sunbird_sso_url` is your wrapper's create-user endpoint.
::::::

## SSO with existing systems

Keycloak can broker single sign-on with an existing identity provider through standard OAuth. In Keycloak 14 (the `sunbird-rc-keycloak` image), in the `sunbird-rc` realm: **Clients** → **Create** a client for it, set its **Valid Redirect URIs** and **Web Origins**, and add any scope-to-field mappings under the client's **Mappers** tab.

For DigiLocker's login, see [DigiLocker MeriPehchaan SSO](/registry/identity/digilocker-meripehchaan-sso).

## Custom Keycloak build

Sunbird RC's Keycloak (`ghcr.io/sunbird-rc/sunbird-rc-keycloak`) is Keycloak 14 with one change that stock Keycloak doesn't have: NONCE validation can be turned off, which [DigiLocker MeriPehchaan SSO](/registry/identity/digilocker-meripehchaan-sso) needs ([tracking issue](https://github.com/Sunbird-RC/community/issues/593)). NONCE validation is on by default; set `VALIDATE_NONCE=false` to disable it.

The published image, `sunbird-rc-keycloak:{{version:registry:sunbird-rc-keycloak}}`, already includes this change, so you don't need to build anything to use `VALIDATE_NONCE=false`. Build Sunbird RC's Keycloak fork yourself only to change Keycloak further.

[Sunbird RC/keycloak](https://github.com/Sunbird-RC/keycloak/tree/configurable-nonce-validation) · [Build docs](https://github.com/Sunbird-RC/keycloak/blob/configurable-nonce-validation/docs/building.md)

**Prerequisites**: Java 11 (tested with 11.0.8), Maven.

:::: steps
::: step
### Build the distribution jar

```bash
git clone --branch configurable-nonce-validation https://github.com/Sunbird-RC/keycloak.git
cd keycloak
mvn clean install -Pdistribution
```

Output lands in `distribution/server-dist/target`.
:::

::: step
### Build the Docker image

The build fetches the distribution from the previous step over HTTP, so serve it first (the line in parentheses):

```bash
git clone https://github.com/keycloak/keycloak-containers.git
cd keycloak-containers
git checkout 14.0.0
cd server
(cd <path-to>/keycloak/distribution/server-dist/target && python3 -m http.server 8001) &
docker build -t <your-registry>/sunbird-rc-keycloak:<tag> --build-arg KEYCLOAK_DIST=http://<YOUR_IP_ADDRESS>:8001/keycloak-14.0.0.tar.gz .
```
:::

::: step
### Push it

Push it to your Docker registry, then use it in place of `ghcr.io/sunbird-rc/sunbird-rc-keycloak`: the `keycloak` service's `image` in the [Docker Compose setup](/registry/install/docker-compose), or `keycloak.image` in the [Helm chart](/use/kubernetes).
:::
::::
