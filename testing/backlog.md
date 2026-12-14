# Backlog

Unclear and Nit findings from the audits that were triaged and not fixed yet (see "When a scenario passes" in
[`README.md`](README.md)). Fix them the next time the page is edited, or when one turns out to trip readers up. Add new
ones with the audit and run they came from; remove them once fixed.

| Page | Finding | From |
| --- | --- | --- |
| `use/kubernetes`, Keycloak high availability | Right after a Keycloak pod is deleted, one `try.sh` run (the shell version then) stopped with a 500 from signing (Identity `socket hang up`); the next request worked. Not confirmed as related; watch for it in the next run | Third audit, run 6 |
| `use/kubernetes`, Keycloak high availability | Once, the first token refresh right after deleting a Keycloak pod got a non-JSON reply from the gateway; 12 refreshes during a later deletion all returned 200. Not reproduced | Fourth audit, run 6 |
| `credentials/api-reference/oid4vc-service-api`, Usage | The issuer and verifier examples send `Authorization: Bearer $TOKEN` and link to the Registry's Keycloak token recipe; with Credentials only, authentication is off and the header can be dropped, which the page doesn't say (Unclear) | v2.1.0 check, scenario 2 |
| OID4VC and Identity API references | `/.well-known/openid-credential-issuer`, `/.well-known/openid-configuration`, `/oid4vc/offer/{id}` and `/did/resolve/{id}` show "200 No response body", but return JSON (Nit) | v2.1.0 check, scenario 2 |
| `credentials/guides/issue-from-your-system`, steps 1 to 7 | Steps 4 and 7 show compact JSON where `try.py` prints it indented; steps 1, 2, 5 and 6 show no expected output; step 6 prints two ids (the `ldp_vc` and `vc+sd-jwt` credentials) without saying so (Nit) | v2.1.0 check, scenario 2 |
| `credentials/install/docker-compose` | The Swagger line gives only the 3332 example; the other ports are on the guide (Nit) | v2.1.0 check, scenario 2 |
| `registry/install/docker-compose`, Production: Set the host name and secrets, Start and check | No way is given to try production on one machine: `try.py` uses its `resolve` only when `AUTH` is unset, and the `.env` default `rc.example.org` is a real public host. A tester used `PUBLIC_HOST=rc.localtest.me` (Unclear) | v2.1.0 check, scenario 3 |
| `registry/install/docker-compose`, Production | `WEB_DID_BASE_URL` (default `https://issuer.example.org`) and `OID4VC_PUBLIC_URL` aren't mentioned; `OID4VC_PUBLIC_URL` is ignored there, since `docker-compose.prod.yml` derives `PUBLIC_URL` from `PUBLIC_HOST` (Unclear) | v2.1.0 check, scenario 3 |
| `registry/install/docker-compose`, Signed credentials | Says it prints "true, then SUCCESSFUL, then false"; `try.py` prints `Valid: True` and `Valid after revoking: False` (Nit) | v2.1.0 check, scenario 3 |
| `registry/install/docker-compose`, Start and check | The example hard-codes `rc.example.org` rather than `<PUBLIC_HOST>`, and doesn't repeat that `try.py` needs `SSL_CERT_FILE` with a private CA (Nit) | v2.1.0 check, scenario 3 |
| `use/kubernetes`, Production: Vault (Credentials) | Right after vault-0 is unsealed, vault-1 answers each key with `Vault is not initialized` (400) until its raft join completes (about 20 s); the page warns only about `Sealed true`. Say to wait for `Initialized true` (Unclear) | v2.1.0 check, scenario 5 |
| `use/kubernetes`, Production: Vault (Credentials) | `vault operator raft list-peers` needs `VAULT_TOKEN` set to the root token (403 otherwise); "Save this as vault-values.yaml" doesn't say which folder (Nit) | v2.1.0 check, scenario 5 |
| `use/kubernetes`, Scale and exposure | The snippet includes `registry: {replicas: 3}` and `gateway.exposeClaims`, which do nothing in Credentials-only mode, without saying so (Nit) | v2.1.0 check, scenario 5 |
| `use/kubernetes`, Your own certificate authority (optional) | Says `ca.crt` is "the same file the CA ClusterIssuer uses" but gives no way to make a test CA without cert-manager; the openssl command is only a YAML comment in the "Your CA" tab under Ingress and TLS (Unclear) | v2.1.0 check, scenario 6 |
| `registry/api-reference/registry`, Revoke a credential | "see getting a token" links to the record owner's password grant; the token that fits the sample schema (roles: admin) is the `admin-api` client-credentials token (Nit) | v2.1.0 check, scenario 6 |
| `registry/api-reference/other-apis`, Verify, 400 response | "...on the Registry's revoked list (body shown; with Signature V2 this doesn't match, so ...)" is hard to parse (Nit) | v2.1.0 check, scenario 6 |
