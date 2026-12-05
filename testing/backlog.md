# Backlog

Unclear and Nit findings from the audits that were triaged and not fixed yet (see "When a scenario passes" in
[`README.md`](README.md)). Fix them the next time the page is edited, or when one turns out to trip readers up. Add new
ones with the audit and run they came from; remove them once fixed.

| Page | Finding | From |
| --- | --- | --- |
| `credentials/guides/issue-from-your-system` | A credential schema without a `description` fails with `Schema validation failed ... [object Object]`, which doesn't say what's missing. The examples all include it; the page could say it's required | Third audit, run 3 |
| `use/kubernetes`, Keycloak high availability | Right after a Keycloak pod is deleted, one `try.sh` run stopped with a 500 from signing (Identity `socket hang up`); the next request worked. Not confirmed as related; watch for it in the next run | Third audit, run 6 |
| `use/kubernetes`, your own certificate authority | The trial uses `publicScheme: http`, so the Registry never fetches Keycloak's keys over HTTPS: the trusted CA is checked to be in the truststore, but not used end to end. Testing it needs HTTPS through an ingress | Third audit, run 4 |
