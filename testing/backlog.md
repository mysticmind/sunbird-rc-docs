# Backlog

Unclear and Nit findings from the audits that were triaged and not fixed yet (see "When a scenario passes" in
[`README.md`](README.md)). Fix them the next time the page is edited, or when one turns out to trip readers up. Add new
ones with the audit and run they came from; remove them once fixed.

| Page | Finding | From |
| --- | --- | --- |
| `credentials/guides/issue-from-your-system` | A credential schema without a `description` fails with `Schema validation failed ... [object Object]`, which doesn't say what's missing. The examples all include it; the page could say it's required | Third audit, run 3 |
| `use/kubernetes`, Keycloak high availability | Right after a Keycloak pod is deleted, one `try.sh` run (the shell version then) stopped with a 500 from signing (Identity `socket hang up`); the next request worked. Not confirmed as related; watch for it in the next run | Third audit, run 6 |
| `use/kubernetes`, your own certificate authority | The trial uses `publicScheme: http`, so the Registry never fetches Keycloak's keys over HTTPS: the trusted CA is checked to be in the truststore, but not used end to end. Testing it needs HTTPS through an ingress | Third audit, run 4 |
| `registry/api-reference/registry/using-the-apis`, Making a claim | With test `Teacher` and `Student` schemas shaped as the page assumes (policy `conditions` `(ATTESTOR#$.school#.contains(REQUESTER#$.school#))`), the claim is stored with the condition resolved to `'UP Public School'`, but a `Teacher` from that school lists no claims (`content: []`), so attesting returns `Forbidden`. Every other step works. Needs a look at how the Registry matches attestors before the page can be called tested | Fourth audit, my check after run 3 |
| `use/kubernetes`, Keycloak high availability | Once, the first token refresh right after deleting a Keycloak pod got a non-JSON reply from the gateway; 12 refreshes during a later deletion all returned 200. Not reproduced | Fourth audit, run 6 |
| `testing/` | A script that starts each Compose setup and the Helm trial, runs `try.py` and `try-oid4vc.py` against it, and cleans up, so these run as regression checks instead of in audits | Fourth audit, review of the round |
