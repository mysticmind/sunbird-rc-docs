---
title: "Kubernetes (Helm)"
description: "Run Sunbird RC on Kubernetes with Helm, for production at scale: Registry, Keycloak, Claims, the Credentials services and OID4VC."
---

# Kubernetes (Helm)

For production across several nodes, and at national scale. The `sunbird-rc` chart runs **Registry {{version:registry}}** and **Credentials {{version:credentials}}**, behind a gateway with `sunbird-rc-core`'s routes. For one server, [Docker Compose](/registry/install/docker-compose) is simpler.

Choose the mode with its values file:

| Mode | Values file | Runs |
| --- | --- | --- |
| **Registry only** | `values-registry.yaml` | The Registry, Keycloak and the Claims service, behind the gateway |
| **Credentials only** | `values-credentials.yaml` | Identity, Credential Schema and Credential Issuance, for issuing from your own system, and the OID4VC service for wallets behind the gateway |
| **Registry and Credentials** | `values-registry-credentials.yaml` | All of them: the Registry signs a credential for each record, and creates a wallet offer for it |

The chart is in [`public/examples/helm/sunbird-rc`]({{repo-url}}/public/examples/helm/sunbird-rc) in this documentation's repository: [`values.yaml`]({{repo-url}}/public/examples/helm/sunbird-rc/values.yaml) has every setting, with production defaults, and [`values-trial.yaml`]({{repo-url}}/public/examples/helm/sunbird-rc/values-trial.yaml) the settings for a trial.

| Service | Replicas by default | Notes |
| --- | --- | --- |
| `gateway` | 2 | nginx with `sunbird-rc-core`'s routes for the mode: `/registry/`, `/auth/`, `/claim-ms/`, and the OID4VC paths. The one Service behind the Ingress |
| `registry` | 2 | Waits for Keycloak, and for the Credentials services when signing is on |
| `claim-ms` | 2 | |
| `keycloak` | 1 | Imports the `sunbird-rc` realm; a job sets the `admin-api` client secret from the Secret |
| `identity`, `credential-schema`, `credential` | 2 each | With `credentials.enabled` |
| `oid4vc-service` | 1 (2 with Redis) | With `oid4vc.enabled` |

## Before you start

* Kubernetes 1.30 or later, `kubectl` and Helm 3.14 or later (Helm 4 works).
* An ingress controller, and a host name for Sunbird RC whose DNS points at it.
* **Production:** a PostgreSQL database, and (for signed credentials) a HashiCorp Vault. See [Production](#production).
* The images are published for `linux/amd64` only: run Sunbird RC on amd64 nodes.

Get the chart:

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/mysticmind/sunbird-rc-docs.git
cd sunbird-rc-docs && git sparse-checkout set public/examples/helm && cd public/examples/helm
```

## Try it

Add `values-trial.yaml` after the mode's file: it runs Postgres and a dev-mode Vault inside the release, one replica each.

```bash
helm install rc ./sunbird-rc -n sunbird-rc --create-namespace \
  -f sunbird-rc/values-registry-credentials.yaml -f sunbird-rc/values-trial.yaml \
  --set publicHost=rc.example.org --wait --timeout 20m
```

Install one release per namespace: the services keep the names they have in the Docker Compose setup (`registry`, `keycloak`, `identity`, ...), so the gateway can use the same routes. Then run the Docker Compose examples' scripts against it: the [Registry's `try.sh`]({{repo-url}}/public/examples/registry/try.sh) through the gateway, or for Credentials only the [Credentials `try.sh`]({{repo-url}}/public/examples/credentials-standalone/try.sh) against the in-cluster APIs (with `kubectl port-forward`):

```bash
REGISTRY=http://rc.example.org/registry AUTH=http://rc.example.org bash try.sh   # Registry
IDENTITY=http://localhost:3332 SCHEMA=http://localhost:3333 CREDENTIAL=http://localhost:3000 bash try.sh   # Credentials
```

Not for production: Vault keeps keys in memory, and the trial secrets are in the file.

## Production

Start from `values.yaml`'s defaults, and set:

::::: steps
:::: step
### Postgres

Use a managed or replicated PostgreSQL (14 or later), with backups and failover. Create a database (`registry` by default) and give the chart its address:

```yaml
database:
  name: registry
  external: { host: pg.internal.example.org, port: 5432, user: sunbird_rc }
```

The Registry and Keycloak use the database's `public` schema; each Credentials service creates its own schema in it (`identity`, `credential_schema`, `credentials`).
::::

:::: step
### Vault

For signed credentials, run Vault in HA mode with [HashiCorp's Helm chart](https://developer.hashicorp.com/vault/docs/platform/k8s/helm) (Raft storage, and auto-unseal through your cloud's KMS or an HSM). Then enable the key store and create a token for the Identity service that can only use it:

```bash
vault secrets enable -path=kv kv-v2
echo 'path "kv/*" { capabilities = ["create", "read", "update", "delete", "list"] }' | vault policy write sunbird-rc -
vault auth tune -max-lease-ttl=87600h token/
vault token create -policy=sunbird-rc -orphan -ttl=87600h -field=token
```

```yaml
vault:
  address: http://vault.vault:8200
```
::::

:::: step
### Secrets

Create the Secret yourself (or with your secret manager), and name it:

```bash
kubectl -n sunbird-rc create secret generic sunbird-rc-secrets \
  --from-literal=postgres-password=... --from-literal=keycloak-admin-password=... \
  --from-literal=keycloak-client-secret=... --from-literal=keycloak-user-password=... \
  --from-literal=vault-token=<the token from the Vault step>
```

```yaml
secrets:
  existingSecret: sunbird-rc-secrets
```

Use a database password without URL-reserved characters (such as `@`, `/`, `:`), or URL-encode it: the Credentials services read it as part of a URL.
::::

:::: step
### Host name, ingress and TLS

```yaml
publicHost: rc.example.org
publicScheme: https
ingress:
  className: nginx                     # your controller's class
  tlsSecretName: rc-example-org-tls    # e.g. issued by cert-manager
  annotations:
    cert-manager.io/cluster-issuer: letsencrypt
```

Keycloak issues tokens for `https://<publicHost>/auth`, and the Registry checks them against that address, so pods must reach it too: through the ingress, with a certificate they trust (a public certificate authority, or yours added to the Registry's Java truststore).
::::

:::: step
### Scale and exposure

Keep the mode's values file, and adjust in yours:

```yaml
registry: { replicas: 3 }
oid4vc: { redisUrl: redis://redis.internal:6379 }   # Redis lets it run more than one replica
gateway: { exposeClaims: false }                    # the Claims service has no authentication
```

The Credentials APIs have no authentication of their own, so the chart doesn't route them through the gateway: your systems call them inside the cluster (`http://credential.<namespace>.svc:3000` and so on). To reach them from outside, put them behind your own authenticated API gateway.

Every service has resource requests and limits (`resources`), and a PodDisruptionBudget when it runs more than one replica.
::::

:::: step
### Install and check

```bash
helm install rc ./sunbird-rc -n sunbird-rc -f sunbird-rc/values-registry-credentials.yaml -f my-values.yaml \
  --wait --timeout 20m
kubectl -n sunbird-rc get pods
REGISTRY=https://rc.example.org/registry AUTH=https://rc.example.org bash try.sh
```
::::
:::::

### What it doesn't do for you

* **Keycloak high availability.** The chart runs Keycloak 14 as one replica. For HA, run Keycloak as its own cluster and give the Registry its address.
* **Elasticsearch, Kafka, notifications, ID generation, encryption, metrics, file storage, DigiLocker.** Not in the chart; set their Registry settings with `registry.extraEnv` (see the [Environment Variable Reference](/registry/configure/environment-variables)).
* **Backups**: of your Postgres, and of Vault (and its unseal keys, kept apart).

## Upgrade

The chart's `values.yaml` has the image of every service at the current releases. Get the new chart, compare your values with its `values.yaml`, and upgrade:

```bash
helm upgrade rc ./sunbird-rc -n sunbird-rc -f sunbird-rc/values-<mode>.yaml -f my-values.yaml --wait --timeout 20m
```

See [Upgrading](/use/for-existing-adopters) for what changed between releases.

## Coming from the `devops` charts

The `Sunbird-RC/devops` charts (`deploy-as-code/helm`) were for older releases. This chart replaces them:

| `devops` charts | `sunbird-rc` chart |
| --- | --- |
| Three charts: `v1` (Registry), `v2/credentialling`, `v2/registryAndCredentialling` | One chart, with a values file per mode: `values-registry.yaml`, `values-credentials.yaml`, `values-registry-credentials.yaml` |
| An umbrella chart with a subchart per service | Components switched on in the values |
| `global.host` | `publicHost` |
| `global.database.*` | `database.external.*` |
| Base64 values in `global.secrets` | A Kubernetes Secret: `secrets.existingSecret` |
| `global.vault.*` | `vault.address`, and the token in the Secret |
| `global.registry.signature_enabled`, `claims_enabled` | `registry.signing`, `registry.claims` |
| An Ingress per service, with nginx-ingress rewrites | One Ingress to the gateway, for any ingress controller |
| Image tags per subchart (`v2.0.0`) | The current releases in `values.yaml`, checked by the docs build |
| Certificate signer and certificate API (Signature V1) | Not included: Signature V2 through the Credentials services |
