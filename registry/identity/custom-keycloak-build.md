---
title: "Custom Keycloak Build"
---

# Custom Keycloak Build

SunbirdRC uses a custom Keycloak image that makes NONCE validation toggleable, a change not available in stock Keycloak, added specifically to support Digilocker Meripehchaan SSO ([tracking issue](https://github.com/Sunbird-RC/community/issues/593)).

[Sunbird RC/keycloak](https://github.com/Sunbird-RC/keycloak/tree/configurable-nonce-validation) [Build docs](https://github.com/Sunbird-RC/keycloak/blob/configurable-nonce-validation/docs/building.md)

::: info
NONCE validation is on by default; set `VALIDATE_NONCE=false` to disable it.
:::

**Prerequisites**: JAVA 11 (tested with 11.0.8), Maven.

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

```bash
git clone https://github.com/keycloak/keycloak-containers.git
cd keycloak-containers
git checkout 14.0.0
cd server
# serve the distribution built in the previous step
(cd <path-to>/keycloak/distribution/server-dist/target && python3 -m http.server 8001) &
docker build -t <your-registry>/sunbird-rc-keycloak:<tag> --build-arg KEYCLOAK_DIST=http://<YOUR_IP_ADDRESS>:8001/keycloak-14.0.0.tar.gz .
```
:::

::: step
### Push it

Push it to your Docker registry, then use it in place of `ghcr.io/sunbird-rc/sunbird-rc-keycloak`: the `keycloak` service's `image` in the [Docker Compose setup](/registry/install/docker-compose), or `keycloak.image` in the [Helm chart](/registry/install/helm).
:::
::::

