# Backlog

Unclear and Nit findings from the audits that were triaged and not fixed yet (see "When a scenario passes" in
[`README.md`](README.md)). Fix them the next time the page is edited, or when one turns out to trip readers up. Add new
ones with the audit and run they came from; remove them once fixed.

| Page | Finding | From |
| --- | --- | --- |
| `use/kubernetes`, Keycloak high availability | Right after a Keycloak pod is deleted, one `try.sh` run (the shell version then) stopped with a 500 from signing (Identity `socket hang up`); the next request worked. Not confirmed as related; watch for it in the next run | Third audit, run 6 |
| `use/kubernetes`, your own certificate authority | The trial uses `publicScheme: http`, so the Registry never fetches Keycloak's keys over HTTPS: the trusted CA is checked to be in the truststore, but not used end to end. Testing it needs HTTPS through an ingress | Third audit, run 4 |
| `use/kubernetes`, Keycloak high availability | Once, the first token refresh right after deleting a Keycloak pod got a non-JSON reply from the gateway; 12 refreshes during a later deletion all returned 200. Not reproduced | Fourth audit, run 6 |
| `use/kubernetes`, Before you start and Ingress and TLS | The page says the chart's Ingress "works with any ingress controller" but doesn't say how to get one when a cluster has none. A one-line pointer to ingress-nginx's install guide would cover it | Review of backlog item 5 |
