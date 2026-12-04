---
title: "Troubleshooting"
description: "Check that Sunbird RC is healthy, and fix the problems people run into most: tokens rejected with 401, Keycloak, Vault, Postgres and Apple silicon."
---

# Troubleshooting

How to check that the services are healthy, and fixes for the problems people run into most. The commands use the
Docker Compose setups ([Registry](/registry/install/docker-compose), [Credentials](/credentials/install/docker-compose));
on Kubernetes, use the `kubectl` equivalents. If your problem isn't here, ask on
[GitHub Discussions](https://github.com/orgs/Sunbird-RC/discussions).

## Check the services

Every service should be `healthy`; then a service's recent logs:

```bash
docker compose ps
docker compose logs --tail 100 registry
```

On Kubernetes, every pod should be Running and ready:

```bash
kubectl -n sunbird-rc get pods
kubectl -n sunbird-rc logs deploy/registry --tail 100
```

Each service has a health endpoint, which the setups' health checks call:

| Service | Port | Health endpoint |
| --- | --- | --- |
| Registry | 8081 | `/health` (also reports the services it depends on) |
| Claims | 8082 | `/health` |
| Identity | 3332 | `/health` (includes Vault) |
| Credential Schema | 3333 | `/health` |
| Credential Issuance | 3000 | `/health` |
| OID4VC | 3400 | `/health` |
| Metrics | 8070 | `/health` |
| Keycloak | 8080 | `/auth/realms/sunbird-rc` |
| Vault | 8200 | `/v1/sys/health` |

For example, `curl -f http://localhost:8081/health`.

## Tokens and Keycloak

### 401 Unauthorized with a valid token

A token's issuer must match the address the Registry knows Keycloak by: `OAUTH2_RESOURCES_0_URI`, which is
`http://keycloak:8080/auth/realms/sunbird-rc` in the Docker Compose setup. A token requested at
`http://localhost:8080` has a different issuer and is rejected with 401, even though it is otherwise valid.

Request tokens at the address the Registry uses. From your machine, point that name at your machine:

```bash
curl --resolve keycloak:8080:127.0.0.1 \
  http://keycloak:8080/auth/realms/sunbird-rc/protocol/openid-connect/token ...
```

In production, request tokens at `https://<PUBLIC_HOST>/auth/realms/sunbird-rc/protocol/openid-connect/token`.

If the address is right and requests still fail, check the `admin-api` client's secret: the Registry signs in to
Keycloak with it (`KEYCLOAK_SECRET` in `.env`). Don't regenerate it in the Keycloak console; change `KEYCLOAK_SECRET`
and start the services again. See [Generate an admin token](/registry/api-reference/registry/using-the-apis#generate-an-admin-token).

### `getaddrinfo ENOTFOUND keycloak`

Something is calling `keycloak` by name from a place where that name doesn't resolve, usually your machine or a
service outside the Compose network. Use `--resolve` as above, or add `127.0.0.1 keycloak` to your hosts file.

If that doesn't help, set Keycloak's **Frontend URL** to the address the Registry uses:

1. Copy the value of `sunbird_sso_url` from the Registry's settings.
2. In the Keycloak administration console, open the `sunbird-rc` realm's **Realm Settings** and paste it into
   **Frontend URL**. Save.
3. If that address has no HTTPS, set **Require SSL** to `none` on the **Login** tab. Save.
4. Restart the Registry.

### `Role creation exception` in the Registry's logs

Creating or inviting a record fails because the `admin-api` client can't manage realm roles. In the Keycloak
administration console, open **Clients** > `admin-api` > **Service Account Roles**, choose `realm-management` under
**Client roles**, add `manage-realm` if it is missing, and restart the Registry.

### Keycloak's health check fails on `localhost`

Keycloak 14 (the `sunbird-rc-keycloak` image) doesn't listen on `localhost` inside its own container. A health check
or script inside the container must use the container's own address, as the setup's health check does:

```bash
curl -sf http://$(hostname -i | cut -d" " -f1):8080/auth/realms/sunbird-rc
```

### OTP sign-in instead of a password

The `registry-frontend` client uses the `sunbird-rc` login theme, which signs in with an OTP. For password sign-in,
set its **Login Theme** to `keycloak` (**Clients** > `registry-frontend`).

## Vault

### The Credentials services wait after a restart

Vault starts **sealed** after every restart, and the Identity service (and the services that depend on it) can't
start until it is unsealed. Check with `vault status` (`Sealed: true`), then unseal it with three of its unseal keys:

```bash
docker compose exec -e VAULT_ADDR=http://127.0.0.1:8200 vault vault operator unseal
```

Run it three times, with three different unseal keys.

On Kubernetes, unseal each Vault server, or set up auto-unseal so they unseal themselves: see
[Kubernetes (Helm)](/use/kubernetes#vault-credentials). The Docker Compose setups as downloaded run Vault in dev mode,
which never seals but loses its keys when it stops.

## Postgres and the Credentials services

### Prisma P1001: can't reach the database server

The Credentials services give up if Postgres doesn't answer within Prisma's default 5 seconds, which can happen while
Postgres starts or under emulation. Add `connect_timeout=60` to `DATABASE_URL`, as the setups do:

```text
postgres://postgres:<password>@db:5432/credentials?connect_timeout=60
```

### Prisma P3005: the database schema is not empty

A Credentials service refuses to create its tables in a database schema that already holds other tables, for example
the `public` schema shared with the Registry and Keycloak. Give each service its own schema with `?schema=`, as the
Registry setup does:

```text
postgres://postgres:<password>@db:5432/registry?schema=identity&connect_timeout=60
```

For a database that already has the tables, [baseline it](https://www.prisma.io/docs/orm/prisma-migrate/workflows/baselining)
and restart the Identity, Credential Schema and Credential Issuance services.

## Startup and platform

### The Registry fails at startup

The Registry needs Keycloak, and with signing on (Signature V2) the Credentials services, to be up before it starts.
The Docker Compose setups wait for them; if you run the services another way, start the Registry last, after
Keycloak and the Credentials services report healthy.

### `no matching manifest for linux/arm64` on Apple silicon

The Sunbird RC images are published for `linux/amd64` only. Add `platform: linux/amd64` to each Sunbird RC service in
your Compose file, as the setups do, so Docker runs them under emulation. A first start then takes several minutes.
On Kubernetes, run Sunbird RC on amd64 nodes.
