---
title: "Kubernetes (Helm)"
description: "Run Sunbird RC on Kubernetes with Helm: try it with one command, then set it up for production."
---

# Kubernetes (Helm)

Run Sunbird RC on a Kubernetes cluster, for production across several servers. The `sunbird-rc` chart runs **Registry {{version:registry}}** and **Credentials {{version:credentials}}**. One script, `install.sh`, checks your cluster, installs everything, and tests it.

For a single server, Docker Compose is simpler: see [Registry with Docker Compose](/registry/install/docker-compose) or [Credentials with Docker Compose](/credentials/install/docker-compose).

::: tip Quick start
1. [Get the files](#get-the-files).
2. Run `./install.sh dev registry`.
3. Wait for `ALL TESTS PASSED`. That's a working trial, with nothing else to set up.
:::

## Choose what to install

The last word of every command says what to install:

| Mode | Command word | What runs |
| --- | --- | --- |
| **Registry only** | `registry` | The Registry, Keycloak (sign-in) and the Claims service |
| **Credentials only** | `credentials` | The Credentials services (Identity, Credential Schema, Credential Issuance) and the OID4VC service for wallets |
| **Registry and Credentials** | `registry_credentials` | All of them: the Registry signs a credential for each record |

There are two environments:

* **`dev`** is a trial. Everything runs inside the cluster, with test passwords. Nothing to prepare.
* **`prod`** is production. It uses your own database, Vault and domain name. See [Production](#production).

Keycloak (sign-in) always runs inside the chart, with its tables in your database: you don't need to provide it.

## Before you start

| You need | Trial (`dev`) | Production (`prod`) |
| --- | --- | --- |
| Kubernetes 1.30 or later (1.33 recommended), with amd64 (x86_64) nodes | ✓ | ✓ |
| `kubectl`, connected to your cluster | ✓ | ✓ |
| Helm 3.14 or later (Helm 4 recommended) | ✓ | ✓ |
| A Linux or macOS machine (or WSL on Windows) with bash, and Python 3.9 or later | ✓ | ✓ |
| A default StorageClass, for the trial's database (most clusters have one: `kubectl get storageclass` shows `(default)`) | ✓ | Only if you run Vault in the cluster |
| A PostgreSQL database, 14 or later | | ✓ |
| A HashiCorp Vault | | Credentials modes only |
| A domain name, and an ingress controller in the cluster | | ✓ |
| cert-manager, for the HTTPS certificate | | ✓ |

The images run on amd64 only. On an arm64 laptop's local cluster they run under emulation, which works for a trial but is much slower.

If your cluster has no ingress controller, install a maintained one, such as [F5 NGINX Ingress Controller](https://github.com/nginx/kubernetes-ingress) or [Traefik](https://doc.traefik.io/traefik/providers/kubernetes-ingress/). The community `ingress-nginx` was [retired in March 2026](https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/). The examples below use the class `nginx`: use your controller's.

The versions of everything else are on [Requirements](/use/requirements).

### Cluster size

In production, each service runs two copies (replicas). Together they ask the cluster for about:

| Mode | CPU | Memory |
| --- | --- | --- |
| Registry only | 2.2 | 4.1 GiB |
| Credentials only | 2.0 | 3.6 GiB |
| Registry and Credentials | 4.0 | 7.6 GiB |

Add your Postgres and Vault if they run in the same cluster, and room for one more copy of a service while it updates (the Registry's is 0.5 CPU and 1 GiB). Three amd64 nodes of 4 CPU and 8 GiB each are a good starting point: the copies spread across the nodes, and everything still fits if one node goes down. The trial runs one copy of each service, so it needs about half.

Each service's CPU and memory are under `resources` in [`values.yaml`]({{repo-url}}/deploy/helm/sunbird-rc/values.yaml); to change them, set your own in `global-values.yaml` (for example `registry.resources`).

### Get the files

The chart and the script are in [`deploy/helm`]({{repo-tree}}/deploy/helm) in this documentation's repository. The tests also use the example scripts in `deploy/compose`, so get the whole `deploy` folder:

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/mysticmind/sunbird-rc-docs.git
cd sunbird-rc-docs && git sparse-checkout set deploy
cd deploy/helm
```

Every command on this page runs from `deploy/helm`. What's in it:

| File | What it is |
| --- | --- |
| [`install.sh`]({{repo-url}}/deploy/helm/install.sh) | The script you run |
| [`environments/dev/values-trial.yaml`]({{repo-url}}/deploy/helm/environments/dev/values-trial.yaml) | The trial's settings, with its test passwords |
| [`environments/prod/global-values.yaml`]({{repo-url}}/deploy/helm/environments/prod/global-values.yaml) | Your production settings: you fill this in |
| [`images.yaml`]({{repo-url}}/deploy/helm/images.yaml) | The version of every service: change it to use your own registry |
| [`sunbird-rc/`]({{repo-tree}}/deploy/helm/sunbird-rc) | The chart. [`values.yaml`]({{repo-url}}/deploy/helm/sunbird-rc/values.yaml) explains every setting |

## Try it

Run the trial with the mode you want:

::: code-group

```bash [Registry only]
./install.sh dev registry
```

```bash [Credentials only]
./install.sh dev credentials
```

```bash [Registry and Credentials]
./install.sh dev registry_credentials
```

:::

The script:

1. **Checks** your tools and your cluster, and says what's missing.
2. **Installs** everything, and waits until it's all running. The first time takes a few minutes; on a slow cluster, such as an arm64 laptop's, up to 30.
3. **Tests** it, and ends with `ALL TESTS PASSED` or `SOME TESTS FAILED`. The tests are the Docker Compose examples' scripts, run against the cluster through tunnels on local ports 8080, 3332, 3333, 3000 and 3400 (if one is taken, the script uses a free one and says so). They need Python 3.9 or later, with nothing to install.

::: warning In v2.2.0 the wallet test fails
With `credentials` or `registry_credentials`, the install ends with `SOME TESTS FAILED: OID4VC`: a [known problem](/credentials/wallets/wallet-integration#known-problem) with pre-authorized offers. If that's the only one, the rest works.
:::

If something isn't running by the end of the wait, the script stops with an error and skips the tests; the services keep starting. Check them with `./install.sh status`, and once they're all running, run the tests with the mode you installed:

```bash
./install.sh test dev registry_credentials
```

You can run the tests again any time; each run adds a few sample records. To install without them, put `SKIP_TEST=yes` in front of the install command.

### Use the trial

Open a tunnel from your machine to the cluster, and leave it running:

```bash
kubectl -n sunbird-rc port-forward svc/gateway 8080:80
```

The Registry is then at `http://localhost:8080/registry`, and Keycloak (sign-in) at `http://localhost:8080/auth`. The trial's test passwords:

| What | Value |
| --- | --- |
| Keycloak admin | user `admin`, password `trial-admin` |
| The `admin-api` client's secret, for API tokens | `trial-client-secret` |
| The default user's password | `trial-owner` |

The trial isn't for production: Vault keeps its keys in memory, and everyone knows the passwords.

::: details More on the trial: another namespace, wallets by hand, signed credentials
**Another namespace.** The trial installs in `sunbird-rc`. To use another, set `publicHost` in `environments/dev/values-trial.yaml` to `gateway.<name>.svc.cluster.local`, then run `NAMESPACE=<name> ./install.sh dev <mode>`. Install one release per namespace.

**The OID4VC walkthrough by hand.** To follow the [OID4VC Service API](/credentials/api-reference/oid4vc-service-api) walkthrough, open tunnels to the services it calls:

```bash
for s in identity:3332 credential-schema:3333 credential:3000 oid4vc-service:3400; do
  kubectl -n sunbird-rc port-forward svc/${s%:*} ${s#*:}:${s#*:} &
done
kubectl -n sunbird-rc port-forward svc/gateway 8080:80 &
for p in 3332 3333 3000 3400 8080; do
  for i in $(seq 30); do curl -s -o /dev/null http://localhost:$p && break; sleep 1; done
done
```

Then run its script from `deploy/compose/credentials` (`cd ../compose/credentials`). With the Registry, creating offers needs the `admin-api` token:

```bash
ISSUER_TOKEN=$(curl -s http://localhost:8080/auth/realms/sunbird-rc/protocol/openid-connect/token \
  -d grant_type=client_credentials -d client_id=admin-api -d client_secret=trial-client-secret | jq -r .access_token) \
  python3 try-oid4vc.py
```

With Credentials only, leave the token out: `python3 try-oid4vc.py`. Stop the tunnels afterwards with `pkill -f 'kubectl -n sunbird-rc port-forward'`. Credentials issued as `ldp_vc` or `jwt_vc_json` name the service's internal address for their contexts: see the [limits](/credentials/wallets/wallet-integration).

**Signed credentials.** [Verify](/registry/api-reference/other-apis#verify) and [revoke](/registry/api-reference/registry#revoke-a-credential) them with the Registry API at `http://localhost:8080/registry`.

**Phone wallets** can't use the trial: its address only works inside the cluster. For a real wallet, use [Production](#production), with a domain name the phone can reach.
:::

### Remove the trial

This removes everything, test database included, so the next trial starts clean:

```bash
./install.sh uninstall dev
```

## Production

Do these steps in order. Each one puts a few settings in `environments/prod/global-values.yaml`: replace every `<REQUIRED ...>` value in it (the install stops while one is left). Passwords never go in that file.

| You need | Setting | Step |
| --- | --- | --- |
| Your PostgreSQL database | `database.external` | [Postgres](#postgres) |
| Your Vault (Credentials modes only) | `vault.address` | [Vault](#vault-credentials) |
| The passwords | `secrets.existingSecret` (the name of where they're kept) | [Passwords](#passwords) |
| Your domain name and HTTPS certificate | `publicHost`, `publicScheme`, `ingress` | [Ingress and TLS](#ingress-and-tls) |

Every other setting has a working default, explained in [`values.yaml`]({{repo-url}}/deploy/helm/sunbird-rc/values.yaml).

::::: steps
:::: step
### Postgres

Use a managed or replicated PostgreSQL, 14 or later, with backups and failover. Create a user and a database it owns; for example, in `psql` as an admin user:

```sql
CREATE USER sunbird_rc WITH PASSWORD '<a strong password>';
CREATE DATABASE registry OWNER sunbird_rc;
```

Keep the password for the [Passwords](#passwords) step. Then add the database's address:

```yaml
database:
  name: registry
  external:
    host: pg.internal.example.org
    port: 5432
    user: sunbird_rc
    sslMode: require      # encrypts the connection; verify-full also checks the certificate
```

Every service uses this one database, and `sslMode` applies to all of them. The Registry and Keycloak use its `public` schema; the Credentials services each keep their tables in their own schema in it (`identity`, `credential_schema`, `credentials`).
::::

:::: step
### Vault (Credentials)

Skip this for Registry only. Vault keeps the issuers' signing keys. Run it with [HashiCorp's chart](https://developer.hashicorp.com/vault/docs/platform/k8s/helm), as three servers, so it keeps working if one goes down. Create its settings file, `vault-values.yaml`, by running this in `deploy/helm`:

```bash
cat > vault-values.yaml <<'EOF'
injector: { enabled: false }
server:
  image: { repository: hashicorp/vault, tag: "1.13.3" }
  ha:
    enabled: true
    replicas: 3
    raft:
      enabled: true
      config: |
        listener "tcp" {
          tls_disable = 1
          address = "[::]:8200"
          cluster_address = "[::]:8201"
        }
        storage "raft" {
          path = "/vault/data"
          retry_join { leader_api_addr = "http://vault-0.vault-internal:8200" }
          retry_join { leader_api_addr = "http://vault-1.vault-internal:8200" }
          retry_join { leader_api_addr = "http://vault-2.vault-internal:8200" }
        }
        service_registration "kubernetes" {}
EOF
```

The `server.affinity` default puts each server on a different node; keep it. On a one-node test cluster the second and third servers can't schedule, so add `--set server.affinity=""` to the `helm install` below.

```bash
helm repo add hashicorp https://helm.releases.hashicorp.com
helm install vault hashicorp/vault -n vault --create-namespace -f vault-values.yaml
kubectl -n vault exec vault-0 -- vault operator init
kubectl -n vault exec -it vault-0 -- vault operator unseal
```

* `vault operator init` prints 5 **unseal keys** and a **root token**. Keep them safe, and in separate places: losing them can mean losing Vault.
* Vault starts locked ("sealed"). Run the unseal command three times, with three different keys: it asks for one each time.
* Then do the same for `vault-1` and `vault-2`. After the third key they may still say `Sealed true`; they unlock a few seconds later.

Next, create a token for Sunbird RC that can only use its own keys. Open a shell in Vault, with the root token:

```bash
kubectl -n vault exec -it vault-0 -- sh
export VAULT_TOKEN=<root token>
vault secrets enable -path=kv kv-v2
echo 'path "kv/*" { capabilities = ["create", "read", "update", "delete", "list"] }' | vault policy write sunbird-rc -
vault auth tune -max-lease-ttl=87600h token/
vault token create -policy=sunbird-rc -orphan -ttl=87600h -field=token
```

The last line prints the token: you'll need it in the [Passwords](#passwords) step. Then add Vault's address:

```yaml
vault:
  address: http://vault-active.vault:8200   # always the server in charge
```

::: warning Plain HTTP inside the cluster
`tls_disable = 1` means Sunbird RC talks to Vault without encryption, inside the cluster. That's only acceptable if your cluster network is trusted, or encrypted by your network plugin or service mesh. To use HTTPS, turn on TLS in the `listener` with a certificate from a public certificate authority, and use `https://` in `vault.address`.
:::

Vault keeps its data on volumes, so the cluster needs a StorageClass. Keep the three servers on different nodes (the chart's default).

::: details Rotating the token
The token lasts 10 years and doesn't renew itself. Replace it on a schedule, and at once if it may have leaked. Create a new one as above, then type it (it isn't shown):

```bash
printf 'New Vault token: '; stty -echo; read -r NEW_TOKEN; stty echo; echo
```

Then, in the same terminal, save it and restart the Identity service, the only service that uses it:

```bash
kubectl -n sunbird-rc patch secret sunbird-rc-secrets --type merge -p "{\"stringData\":{\"vault-token\":\"$NEW_TOKEN\"}}"
kubectl -n sunbird-rc rollout restart deploy/identity
kubectl -n sunbird-rc rollout status deploy/identity
```

Once issuing works again (`CONFIRM=yes ./install.sh test prod <mode>`), cancel the old token in Vault, with the root token: `vault token revoke <old token>`.
:::

::: details Auto-unseal (recommended)
Without it, a Vault server that restarts stays locked until someone enters three unseal keys. With auto-unseal, Vault unlocks itself with a key kept somewhere else: a cloud key service, or a second, small Vault.

Add a `seal` block inside `server.ha.raft.config` in `vault-values.yaml`, after the `storage` block, then set Vault up with recovery keys instead of unseal keys. This is for a new Vault; one already set up with unseal keys needs Vault's [seal migration](https://developer.hashicorp.com/vault/docs/concepts/seal#seal-migration).

```bash
kubectl -n vault exec vault-0 -- vault operator init -recovery-shares=5 -recovery-threshold=3
```

All three servers then unlock on their own, now and after every restart. Keep the recovery keys safe: some admin tasks need them.

**With AWS KMS.** Give the Vault pods AWS credentials (IAM roles for service accounts, or `server.extraSecretEnvironmentVars` with `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`), and add:

```hcl
seal "awskms" {
  region     = "ap-south-1"
  kms_key_id = "<KMS key id or alias>"
}
```

**With another Vault (Transit)**, on-premises or where no cloud key service is allowed. A second, small Vault holds the key. On it, enable the `transit` engine, create a key (`autounseal`), and a token that can only use it (`update` on `transit/encrypt/autounseal` and `transit/decrypt/autounseal`, with `-period` so it renews). Give that token to the main Vault as `VAULT_TOKEN`, from a Secret in the `vault` namespace, and add:

```hcl
seal "transit" {
  address    = "https://unsealer.example.org:8200"
  key_name   = "autounseal"
  mount_path = "transit/"
}
```

Google Cloud KMS (`gcpckms`) and Azure Key Vault (`azurekeyvault`) work the same way: see [Vault's seal configuration](https://developer.hashicorp.com/vault/docs/configuration/seal). Auto-unseal through an HSM (PKCS#11) needs Vault Enterprise.

**To try Transit on a test cluster**, run the second Vault in dev mode (its root token is `root`) and set it up:

```bash
helm install unsealer hashicorp/vault -n vault-unsealer --create-namespace \
  --set server.dev.enabled=true --set injector.enabled=false --set server.image.tag=1.13.3
for i in $(seq 60); do kubectl -n vault-unsealer exec unsealer-vault-0 -- vault status >/dev/null 2>&1 && break; sleep 2; done
kubectl -n vault-unsealer exec -i unsealer-vault-0 -- sh -c '
  export VAULT_TOKEN=root
  vault secrets enable transit
  vault write -f transit/keys/autounseal
  printf "path \"transit/encrypt/autounseal\" { capabilities = [\"update\"] }\npath \"transit/decrypt/autounseal\" { capabilities = [\"update\"] }\n" | vault policy write autounseal -
  vault token create -policy=autounseal -period=24h -field=token'
```

Save the printed token in the `vault` namespace, before installing the main Vault:

```bash
kubectl get namespace vault >/dev/null 2>&1 || kubectl create namespace vault
kubectl -n vault create secret generic vault-transit --from-literal=token=<the printed token>
```

Then replace `vault-values.yaml` with this version, the same file plus the token and the `seal` block, by running this in `deploy/helm`. Install Vault with it, and set it up with recovery keys.

```bash
cat > vault-values.yaml <<'EOF'
injector: { enabled: false }
server:
  image: { repository: hashicorp/vault, tag: "1.13.3" }
  extraSecretEnvironmentVars:
    - { envName: VAULT_TOKEN, secretName: vault-transit, secretKey: token }
  ha:
    enabled: true
    replicas: 3
    raft:
      enabled: true
      config: |
        listener "tcp" {
          tls_disable = 1
          address = "[::]:8200"
          cluster_address = "[::]:8201"
        }
        storage "raft" {
          path = "/vault/data"
          retry_join { leader_api_addr = "http://vault-0.vault-internal:8200" }
          retry_join { leader_api_addr = "http://vault-1.vault-internal:8200" }
          retry_join { leader_api_addr = "http://vault-2.vault-internal:8200" }
        }
        service_registration "kubernetes" {}
        seal "transit" {
          address    = "http://unsealer-vault.vault-unsealer:8200"
          key_name   = "autounseal"
          mount_path = "transit/"
        }
EOF
```

Remove the test unsealer afterwards with `helm uninstall unsealer -n vault-unsealer` and `kubectl delete namespace vault-unsealer`.
:::

::: details Try this Vault on the trial, failover, and removing Vault
**On the trial.** In `environments/dev/values-trial.yaml`, set `vault.dev: false`, `vault.address`, and the new token as `secrets.vaultToken`. Then install without the tests, restart the OID4VC service (it may have started before the new Vault was ready; its token requests then fail with `Error signing JWT`), and test:

```bash
SKIP_TEST=yes ./install.sh dev credentials
kubectl -n sunbird-rc rollout restart deploy/oid4vc-service
kubectl -n sunbird-rc rollout status deploy/oid4vc-service
./install.sh test dev credentials
```

On a one-node test cluster, the second and third Vault servers can't start: add `--set server.affinity=""` to Vault's install.

**If a Vault server goes down**, another takes over within seconds, once all three have joined (`vault operator raft list-peers` shows them as voters, a minute or so after setup). Issuing can fail for up to half a minute, then recovers by itself.

**To remove Vault**: `helm uninstall vault -n vault`, then delete its volumes (`kubectl -n vault delete pvc -l app.kubernetes.io/instance=vault`) and the namespace. The volumes hold the keys: delete them only when you mean to.
:::
::::

:::: step
### Passwords

::: info Production only, once, before the first install
The script saves the passwords in the cluster, in a Kubernetes Secret. After the first install, every install and upgrade, from any terminal or from CI, uses that Secret and needs no passwords. The trial needs none of this: it uses test passwords.
:::

Name the Secret in `global-values.yaml`:

```yaml
secrets:
  existingSecret: sunbird-rc-secrets
```

The passwords your mode needs:

| Password | Modes | What it is |
| --- | --- | --- |
| `POSTGRES_PASSWORD` | all | Your database user's password: it must match your database |
| `KEYCLOAK_ADMIN_PASSWORD` | `registry`, `registry_credentials` | For Keycloak's admin console: you choose it |
| `KEYCLOAK_CLIENT_SECRET` | `registry`, `registry_credentials` | What your systems use to get tokens for the Registry APIs: you choose it |
| `KEYCLOAK_USER_PASSWORD` | `registry`, `registry_credentials` | The default user's password: you choose it |
| `VAULT_TOKEN` | `credentials`, `registry_credentials` | The token from the [Vault](#vault-credentials) step |

Use a database password without `@`, `/` or `:`, or URL-encode it.

Give them to the script in one of these ways:

* **Let the script ask (simplest).** Just run the install. It asks for each password the Secret doesn't have yet, twice, to catch typos. What you type isn't shown, and isn't saved in your shell history.
* **Export them first**, in the terminal where you'll run the install. They last until you close it. To keep them out of your shell history, start the line with a space (in zsh, macOS's default, run `setopt HIST_IGNORE_SPACE` first):

  ```bash
  export POSTGRES_PASSWORD='...' KEYCLOAK_ADMIN_PASSWORD='...' KEYCLOAK_CLIENT_SECRET='...' KEYCLOAK_USER_PASSWORD='...' VAULT_TOKEN='...'
  ```

* **From CI** (GitHub Actions, say): keep them in the pipeline's secrets, and pass them to the script with the names above.
* **Create the Secret yourself**, or with a secret manager (External Secrets, say), with the keys `postgres-password`, `keycloak-admin-password`, `keycloak-client-secret`, `keycloak-user-password` and `vault-token`.

To change a password later, change it in your database or Vault first (for those two), then export it and run the install again. The others stay as they are.
::::

:::: step
### Ingress and TLS

This makes Sunbird RC reachable at your domain name, over HTTPS. The chart creates one Ingress for your domain name, to the gateway; it works with any ingress controller. Install [cert-manager](https://cert-manager.io/), which gets the certificate:

```bash
helm repo add jetstack https://charts.jetstack.io
helm install cert-manager jetstack/cert-manager -n cert-manager --create-namespace --set crds.enabled=true
```

Tell it where to get certificates. For a public domain name, use Let's Encrypt (free). Run this in `deploy/helm`: it creates `letsencrypt.yaml`.

```bash
cat > letsencrypt.yaml <<'EOF'
apiVersion: cert-manager.io/v1
kind: ClusterIssuer
metadata: { name: letsencrypt }
spec:
  acme:
    server: https://acme-v02.api.letsencrypt.org/directory
    email: ops@example.org
    privateKeySecretRef: { name: letsencrypt-account }
    solvers: [{ http01: { ingress: { ingressClassName: nginx } } }]
EOF
```

Open `letsencrypt.yaml` and replace `ops@example.org` with your email (Let's Encrypt writes to it before a certificate expires), and `nginx` with your ingress controller's class if it's different. Then apply it:

```bash
kubectl apply -f letsencrypt.yaml
```

Then add your domain name and the ingress settings:

```yaml
publicHost: rc.example.org
publicScheme: https
ingress:
  className: nginx                 # your ingress controller's class
  certManager:
    clusterIssuer: letsencrypt     # the certificate is saved in the Secret rc-tls
```

For Let's Encrypt, your domain name's DNS must point at the ingress controller, and port 80 must be open to the internet. The services also reach Keycloak at your domain name, so the cluster must reach it too. If HTTPS ends at a load balancer in front of the cluster, leave `certManager` out.

::: details Your organisation's certificate authority, testing, and removing cert-manager
**Your own certificate authority.** Put its certificate and key in a Secret (`kubectl -n cert-manager create secret tls org-ca --cert=ca.crt --key=ca.key`), run the block below (it creates `org-ca.yaml` and applies it), and set `clusterIssuer: org-ca` instead of `letsencrypt`. Then also do [Your own certificate authority](#more-settings) below, with the same `ca.crt`, so the Registry trusts it. For a test, make a CA with `openssl req -x509 -newkey rsa:2048 -nodes -days 30 -subj "/CN=Test CA" -keyout ca.key -out ca.crt -addext basicConstraints=critical,CA:TRUE -addext keyUsage=critical,keyCertSign,cRLSign`.

```bash
cat > org-ca.yaml <<'EOF'
apiVersion: cert-manager.io/v1
kind: ClusterIssuer
metadata: { name: org-ca }
spec: { ca: { secretName: org-ca } }
EOF
kubectl apply -f org-ca.yaml
```

**Testing Let's Encrypt.** Use its staging server first (`https://acme-staging-v02.api.letsencrypt.org/directory`), which has generous limits, then switch to the real one. If port 80 can't be opened, use a [DNS-01 solver](https://cert-manager.io/docs/configuration/acme/dns01/).

**On the trial.** Add only `ingress` (`enabled: true`, your class and the ClusterIssuer) to `environments/dev/values-trial.yaml`, and run the install again. The certificate becomes Ready (`kubectl -n sunbird-rc get certificate`).

**Removing cert-manager:**

```bash
kubectl delete clusterissuer --all
helm uninstall cert-manager -n cert-manager
kubectl get crd -o name | grep cert-manager.io | xargs kubectl delete
kubectl delete namespace cert-manager
kubectl -n kube-system delete lease cert-manager-controller cert-manager-cainjector-leader-election --ignore-not-found
```
:::
::::

:::: step
### Install and check

Run the install with your mode (`prod registry`, `prod credentials` or `prod registry_credentials`):

```bash
./install.sh prod registry_credentials
```

The script checks your cluster and settings, asks for the passwords (the first time), installs everything, and waits until it's all running. If something isn't ready in time, it stops with an error (`./install.sh status` shows what's running). At the end, it tells you what to do next: point your domain name's DNS at the address it shows.

To check everything works, run the tests. They add sample records to your data, so they ask first:

```bash
CONFIRM=yes ./install.sh test prod registry_credentials
```

To see what would be installed, without installing, run `./install.sh template prod <mode>`: it writes everything to `rendered.yaml`.

::: details Without the script
Create the Secret first ([Passwords](#passwords)), then:

```bash
helm upgrade --install rc ./sunbird-rc -n sunbird-rc --create-namespace \
  -f sunbird-rc/values-registry-credentials.yaml -f images.yaml -f environments/prod/global-values.yaml --wait --timeout 20m
```
:::
::::
:::::

### More settings

All optional. Add them to `global-values.yaml` when you need them. To try one on the trial first, add it to `environments/dev/values-trial.yaml` and run `./install.sh dev <mode>` again. Keep the trial's `publicHost` and `publicScheme`: its in-cluster address is the one its services can reach. The trial turns the ingress and the PodDisruptionBudgets (which keep a service running while nodes are maintained) off: set `ingress.enabled: true` and `podDisruptionBudget: true` to try those.

::: details Your own certificate authority
If your certificate is from your organisation's or a national certificate authority, not a public one, the Registry must trust it. Put the CA certificate in the namespace before you install:

```bash
kubectl get namespace sunbird-rc >/dev/null 2>&1 || kubectl create namespace sunbird-rc
kubectl -n sunbird-rc create configmap trusted-ca --from-file=ca.crt=ca.crt
```

```yaml
trustedCA:
  existingConfigMap: trusted-ca
  key: ca.crt
```

To check, look for "Certificate was added to keystore" in `kubectl -n sunbird-rc logs deploy/registry -c trust-ca`. The Registry uses it only over HTTPS, so on the trial (plain HTTP) that's as far as it can be checked.
:::

::: details More copies of a service
Each service runs two copies. To change that:

```yaml
registry: { replicas: 3 }
keycloak: { replicas: 2 }
oid4vc: { redisUrl: redis://redis.internal:6379 }
```

* **Keycloak** runs one copy by default. With two or more, they share sign-in sessions, so one can go down without signing anyone out. To check they joined up: `kubectl -n sunbird-rc logs deploy/keycloak | grep ISPN000094` lists every member.
* **The OID4VC service** runs one copy unless you give it Redis (`oid4vc.redisUrl`, or `rediss://` for TLS); then it runs two.
* **The Registry** runs several copies without Redis. It needs Redis only if you add schemas while it runs, through its Schema API: see the [Environment Variable Reference](/registry/configure/environment-variables) (`manager_type`, `redis_*`, set with `registry.extraEnv`).
:::

::: details What's reachable from outside
Only the gateway is reachable from outside the cluster, through the ingress. Some services have no login of their own, so the gateway keeps them inside:

* **The Claims service** isn't routed (`gateway.exposeClaims: false`). Claims and attestations work through the Registry's APIs. Set it to `true` only behind your own authentication.
* **The Credentials APIs** (Identity, Credential Schema, Credential Issuance) aren't routed. Your systems call them inside the cluster, such as `http://credential.sunbird-rc.svc:3000`. To reach them from outside, put them behind your own authenticated API gateway.
* **The OID4VC service**: only the parts wallets use are routed. Creating offers and presentation requests stays inside the cluster, at `http://oid4vc-service.sunbird-rc.svc:3400`, and needs a token. With the Registry, any token from its Keycloak works. With Credentials only, set `oid4vc.auth.jwksUri` and `oid4vc.auth.issuer` to your own sign-in provider's.
* **The OID4VC signing DID.** Set `oid4vc.issuerDid` to a DID you create once with the Identity service (`POST /did/generate`); otherwise it creates a temporary one at each start.
:::

### Not included

* **Elasticsearch, Kafka, notifications, ID generation, encryption, metrics, file storage, DigiLocker.** Not in the chart. Set their Registry settings with `registry.extraEnv`: see the [Environment Variable Reference](/registry/configure/environment-variables).
* **Backups** of your Postgres and Vault, and Vault's keys. See [Backup and restore](/registry/configure/backup-and-restore).

## Schemas

The Registry reads its schemas from the chart's `sunbird-rc/files/schemas/` folder (the sample `Learner.json` is there). To add one, such as the Student example in [Create your own schemas](/registry/schemas/creating-your-own-schemas), copy it there and run the install again, with the mode you installed (and `prod` in production):

```bash
cp Student.json sunbird-rc/files/schemas/
./install.sh dev registry
```

The Registry restarts with the new schema. On the trial, the tests run again too.

To check it on the trial, open the tunnel (`kubectl -n sunbird-rc port-forward svc/gateway 8080:80`), get a token, and create a record:

```bash
TOKEN=$(curl -s http://localhost:8080/auth/realms/sunbird-rc/protocol/openid-connect/token \
  -d grant_type=client_credentials -d client_id=admin-api -d client_secret=trial-client-secret | jq -r .access_token)
curl -sS -X POST http://localhost:8080/registry/api/v1/Student -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' -d '{"name": "Ravi", "phoneNumber": "9000000002", "email": "ravi@example.org", "school": "Example School"}'
```

The [Registry APIs](/registry/api-reference/registry/using-the-apis) work the same way, with `REGISTRY=http://localhost:8080/registry`.

::: details Schemas from your own ConfigMap
Put your schema files in a `schemas/` folder in `deploy/helm`, add `schemas: { existingConfigMap: my-schemas }` to your environment's file, and run:

```bash
kubectl -n sunbird-rc create configmap my-schemas --from-file=schemas/ --dry-run=client -o yaml | kubectl apply -f -
./install.sh dev registry
```
:::

## Upgrade

[`images.yaml`]({{repo-url}}/deploy/helm/images.yaml) lists the version of every service (the same as the chart's defaults). Read [Upgrading](/use/upgrading) first, for what changed between releases. Then:

1. **Back up** your Postgres and Vault ([Backup and restore](/registry/configure/backup-and-restore)). A new release can change the database, and only a backup undoes that.
2. **Get the new `deploy/helm`**, keeping your `environments/prod/global-values.yaml`. Compare it with the new one for new or renamed settings.
3. **Preview** what will change, without changing anything:

   ```bash
   ./install.sh template prod registry_credentials
   ```

4. **Upgrade**, with the same command and mode as before:

   ```bash
   ./install.sh prod registry_credentials
   ```

**If the upgrade goes wrong**, go back to the version before it:

```bash
helm history rc -n sunbird-rc
helm rollback rc -n sunbird-rc
```

A rollback restores the settings and versions, not your data. If the new release had already changed the database, restore the backup from step 1 too.

## Uninstall

**Production.** This removes Sunbird RC, and keeps the namespace and your passwords. Your Postgres and Vault aren't touched, so your data stays there; back them up before you remove them for good ([Backup and restore](/registry/configure/backup-and-restore)):

```bash
./install.sh uninstall prod
```

**Trial.** This removes everything, test database included. It first checks that the install really is a trial:

```bash
./install.sh uninstall dev
```

## Troubleshooting

Start with what's running:

```bash
./install.sh status
```

**The install stops before installing.** The script checks everything first, and says what's wrong:

| Message | What to do |
| --- | --- |
| `replace the <REQUIRED ...> values above` | Fill in the values it lists, in `environments/prod/global-values.yaml` |
| `the two ... entries don't match` | You typed a password differently the second time: run the install again |
| `Secret '...' does not have the passwords above` | It ran where it can't ask, such as CI: set the passwords it lists ([Passwords](#passwords)) |
| `release 'rc' runs '...', and '...' would remove ...` | You gave a different mode from the one installed: use the installed one. To change mode on purpose: on the trial, `./install.sh uninstall dev` first; in production, put `CHANGE_MODE=yes` in front of the command |
| `cannot reach the cluster` | `kubectl` isn't connected to your cluster: check `kubectl config current-context` |
| `no amd64 (x86_64) nodes in the cluster` | Production only: add amd64 nodes, as the images run on amd64 only |
| `missing permissions in namespace ...` | Ask your cluster admin for the permissions it lists as `NOT allowed` |
| `release 'rc' is stuck in 'pending-install'` (or `pending-upgrade`) | An earlier install was interrupted. If none is running, run the `helm uninstall` command it prints (your data is kept), then install again |

**`not every pod is ready yet`.** Some services weren't running in time; they keep starting. The first install takes a few minutes, and up to 30 on a slow cluster. Watch them, and once every line shows `1/1`, run the tests with the mode you installed:

```bash
kubectl -n sunbird-rc get pods -w
```

```bash
./install.sh test dev registry_credentials
```

**A service keeps restarting (`CrashLoopBackOff`).** Read its last log, with the name from `get pods` (here `identity`):

```bash
kubectl -n sunbird-rc logs deploy/identity --previous --tail=30
```

* `Can't reach database server`: the database didn't answer in time. On a slow trial cluster, wait: it gets through as the services restart. In production, check `database.external`, that the cluster can reach your database, and `sslMode`.
* Keycloak restarting on the first install, while it creates its tables: wait for it.

**`keycloak-init` keeps printing `waiting for Keycloak`.** It's waiting for Keycloak to start. Check Keycloak's log: `kubectl -n sunbird-rc logs deploy/keycloak`.

**The trial's database stays `Pending`.** The cluster has no default StorageClass. Set one, or install one, such as your cloud's, or [local-path-provisioner](https://github.com/rancher/local-path-provisioner) on a local cluster.

**`SOME TESTS FAILED`.** The output above it shows which step failed, and why. Fix the cause, and run `./install.sh test` again; no need to reinstall. If a port the tests use is taken, the script uses a free one instead, and says which.

**Switching mode on the trial.** Remove it first: `./install.sh uninstall dev`, then `./install.sh dev <mode>`. Adding a mode (`registry` or `credentials` to `registry_credentials`) works without removing anything.

## The older `devops` charts

::: warning Deprecated: don't use the devops charts
The Helm charts in the `Sunbird-RC/devops` repository (`deploy-as-code/helm`) are deprecated: they were written for older releases and aren't maintained. Use this chart instead, with a fresh set of settings. To keep an existing deployment's data, back up its database first ([Backup and restore](/registry/configure/backup-and-restore)) and point this chart at it ([Postgres](#postgres)); [Upgrading](/use/upgrading) lists what changes between releases.
:::
