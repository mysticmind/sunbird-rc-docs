# Scenarios

Each scenario follows published pages, so the steps here point to page sections rather than repeat commands: the
pages are what's being tested. "Checks" are what must hold for the scenario to pass. Run them in order; each one
starts clean and cleans up after itself.

Pages, by their path on the site:

* Compose: `registry/install/docker-compose`, `credentials/install/docker-compose`
* Credentials guide: `credentials/guides/issue-from-your-system`
* Wallets: `credentials/wallets/wallet-integration`, `credentials/api-reference/oid4vc-service-api`
* Registry API: `registry/api-reference/registry` (Revoke), `registry/api-reference/other-apis` (Verify)
* Schemas: `registry/schemas/creating-your-own-schemas`
* Helm: `use/kubernetes`

## 1. Docker Compose: Registry only

**Follow:** the Registry Compose page from Get the files to Try it, then Add your schemas, then Stop and clean up.

**Checks**
* `docker compose up -d --wait` exits 0; `registry`, `keycloak`, `claim-ms` and `db` are healthy; `keycloak-init`
  exits 0.
* `python3 try.py` exits 0, and again on a second run, and its output matches Try it's steps: the admin token, the
  invite (prints the id), the learner signing in and reading their record, the administrator reading and searching.
  Search leaves out `email` and `phone`.
* A token requested from `localhost:8080` is rejected (401); through `--resolve keycloak:8080:127.0.0.1` it works.
* After adding a schema file and the page's restart command, the new schema accepts a record.

**Clean-up:** the page's `down -v`.

## 2. Docker Compose: Credentials only, and wallets

**Follow:** the Credentials Compose page; the Credentials guide's steps 1 to 7; then the `oid4vc` profile and the
OID4VC Service API walkthrough (`python3 try-oid4vc.py`).

**Checks**
* Start in under a minute (images cached); Swagger at `/api` on 3332, 3333 and 3000.
* `python3 try.py` exits 0, and its output matches the guide's shown outputs: issuer DID, schema, `ldp_vc` issue,
  verify, `dc+sd-jwt`, search, revoke (`REVOKED`, then `revoked: NOK`); verifying the document still shows no
  revocation, as the page says.
* OID4VC: discovery; an OID4VCI-enabled schema appears in the issuer metadata; offer, token (a replay is refused),
  proof of possession (`aud` is the metadata's `credential_issuer`), credential; OID4VP request, response, status
  with all checks OK; the negative tests give their documented codes; authentication is off (no token needed).

**Clean-up:** one `down -v` while the stack is up (not `down` then `down -v`: Vault's unnamed volumes stay).

## 3. Docker Compose: Registry and Credentials, wallets, and production

**Follow:** the Registry Compose page with signing on (`DID_ENABLED`, `SIGNATURE_ENABLED`, the `credentials`
profile); Signed credentials; Wallets; then Production on the same machine.

**Checks: signed credentials**
* `SIGNATURE_ENABLED=true python3 try.py` passes all steps: the record's credential has an `Ed25519Signature2020` proof;
  verify by id `true`, revoke `SUCCESSFUL`, verify by id `false`.
* Verifying the whole credential stays `true` after revoking; a tampered copy is `false`; a second revoke fails with `Credential is already revoked`.

**Checks: wallets**
* The OID4VC service is healthy and reports Keycloak `UP`.
* Creating an offer: no token or a bad token 401, the `admin-api` token 201.
* The walkthrough's script completes with `ISSUER_TOKEN` set to the `admin-api` token, and stops with 401 without it.
* With `OID4VC_ENABLED=true`, the Registry's own offer request is logged as refused, as the page warns.

**Checks: the Registry's API, against the docs** (with signing on, before production)
* `npm run check-api-contract -- --registry <the setup's folder>` passes: schemas, invitations, sign-in, attestation
  (raise, list, read, grant), records, search, and verify and revoke, each response as the API pages document it.

**Checks: production (local)**
* Vault: init, unseal with three keys, the policy and limited token; the services run with the limited token (check
  with `docker compose config` that `VAULT_TOKEN` isn't the root token).
* With a self-signed certificate and `docker-compose.ca.yml`, `try.py` passes through nginx at
  `https://<PUBLIC_HOST>`. Without the add-on, step 2 fails with 401.
* Through nginx: `POST /oid4vc/offer`, `POST /vp/request` and `GET /vp/status/...` give 403; `/.well-known/jwks.json`,
  `/oid4vc-jwks.json`, the issuer metadata, `/render-templates/`, `/contexts/` and `/vct/` are served.
* The Credentials services answer on `BIND_ADDRESS` (3332, 3333, 3000, 3400) and nowhere else.

**Clean-up:** the page's `down -v`, while up; check no volumes or network remain.

**Can't test locally:** a public certificate and DNS.

## 4. Helm: Registry only

**Follow:** the Helm page: Get the chart, Try it (Registry only), Schemas, the Production options below, removal.

**Checks: trial**
* Install with `--wait` succeeds; all pods Ready; the `keycloak-init` job logs the secret set.
* Through `port-forward svc/gateway 8080:80`, `try.py` passes with the trial secrets.

**Checks: schema change**
* After adding a schema to `files/schemas/` and `helm upgrade` (same files, same order), only the Registry pod is
  replaced and the new schema accepts a record.

**Checks: production options** (each a fresh install, your values file after the trial's)
* Keycloak with two replicas: the pods form one cluster; with one deleted, new sign-ins work and existing sessions
  can refresh.
* cert-manager with a CA ClusterIssuer: the certificate for `publicHost` becomes Ready; `trustedCA` puts the CA in
  the Registry's truststore and `try.py` still passes.

**Clean-up:** the page's removal; remove cert-manager and its CRDs if installed; compare with the snapshot.

**Can't test locally:** HTTPS through an ingress controller, public DNS.

## 5. Helm: Credentials only, wallets, Vault HA

**Follow:** the Helm page: Try it (Credentials only), the OID4VC walkthrough against the trial, Vault (Credentials)
with HA and Transit, Scale and exposure (Redis).

**Checks: trial and wallets**
* Install succeeds; `cd ../compose/credentials && python3 try.py` passes; the gateway serves the issuer metadata.
* The walkthrough's script, through the page's port-forwards, completes for `jwt_vc_json`, `vc+sd-jwt`, `mso_mdoc` (signed
  by the mdoc issuer DID) and the rendered credential; through the gateway the three issuer calls give 403, and
  `/render-templates/`, `/contexts/` and `/vct/` are served.

**Checks: Vault HA**
* Three Raft servers initialise and unseal (`exec -it` for unseal); on one node, `server.affinity=""`.
* The chart pointed at `vault-active` (with `vault.dev: false` on the trial) issues credentials; with the active pod
  deleted, issuing continues and the deleted pod comes back sealed.
* With Transit auto-unseal (an unsealer Vault), a deleted pod comes back unsealed by itself.

**Checks: Redis**
* `oid4vc.redisUrl` renders two replicas, `SESSION_STORE=redis` and a PodDisruptionBudget.

**Clean-up:** the Sunbird RC release, the Vault release(s), their PVCs and namespaces, cluster role bindings;
compare with the snapshot.

**Can't test locally:** cloud KMS auto-unseal, a real Redis server, a real wallet.

## 6. Helm: Registry and Credentials, production-style

**Follow:** the Helm page: Try it (Registry and Credentials), the Registry API's verify and revoke, the OID4VC
walkthrough, Schemas, then one production-style install.

**Checks: trial**
* `SIGNATURE_ENABLED=true python3 try.py` passes all steps through the gateway port-forward.
* Verify and revoke give the same results as scenario 3, at `http://localhost:8080/registry`.
* OID4VC: offers need the `admin-api` token (401 without, a master-realm token also 401); a record owner's token is
  accepted (no role check, as documented); the gateway refuses the issuer calls with or without a token; the
  wallet-side flow and `mso_mdoc` complete.
* A schema change with `helm upgrade` using the install's own files replaces only the Registry.

**Checks: production-style install** (mode file, trial file, then yours)
* `secrets.existingSecret` with your own values: every service reads it, and the trial's secrets no longer work.
* Two Keycloak replicas with PodDisruptionBudgets: sessions survive a deleted pod.
* `trustedCA` with a test CA: the CA is in the Registry's truststore; `try.py` with signing passes.

**Clean-up:** removal steps; compare with the snapshot.

**Can't test locally:** HTTPS through an ingress, an external PostgreSQL with TLS, Vault HA with cloud KMS.
