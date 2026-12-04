---
title: "Claims API"
---

# Claims API

Claims APIs let an attestor list the claims sent to them and approve or reject a claim. The caller's token must belong to a user who has a record of the attestor's entity type.

::: info Needs the Claims service
These APIs exist only when the Registry runs with `claims_enabled=true` and can reach the Claims service (`claims_url`). Otherwise the requests fall through to the entity APIs and fail.
:::

- [Get all claims](/registry/api-reference/claims-api/get-all-claims)
- [Get claim by ID](/registry/api-reference/claims-api/get-claim-by-id)
- [Attest a claim](/registry/api-reference/claims-api/attest-a-claim)
