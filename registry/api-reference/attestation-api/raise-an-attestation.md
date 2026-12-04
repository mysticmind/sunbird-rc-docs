---
title: "Raise an attestation"
---

# Raise an attestation

<ApiVersion spec="registry-api" />

Sends some of a record's data for attestation, against one of the attestation policies of its schema. The attestor then sees it as a claim in the [Claims API](/registry/api-reference/claims-api).

::: info Needs the Claims service
This API exists only when the Registry runs with `claims_enabled=true` and can reach the Claims service (`claims_url`). Otherwise the request is taken as a create request for an entity type named `send`, and fails with 404.
:::

## Making a Claim

<ApiOperation spec="registry-api" path="/api/v1/send" method="post" />

`PUT` is also accepted.

`entityId` is the record's `osid`, returned when you create the record or [get it](/registry/api-reference/registry/get-an-entity-by-id).
