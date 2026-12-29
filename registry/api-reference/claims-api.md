---
title: "Attestation and claims APIs"
description: "Raise an attestation of a record's fields, and let attestors list, approve or reject the claims sent to them."
---

# Attestation and claims APIs

<ApiVersion spec="registry-api" />

Attestation starts when a record's owner raises a request to attest some of the record's fields, against one of the [attestation policies](/registry/schemas/attestation-policies) of its schema. The request becomes a claim, which an attestor lists and approves or rejects with the claims APIs. The caller's token for the claims APIs must belong to a user who has a record of the attestor's entity type. Once attested, the data can be retrieved as a verifiable credential (and as PDF, HTML or SVG, rendered from a template).

::: info Needs the Claims service
The raise and claims APIs exist only when the Registry runs with `claims_enabled=true` (the default), and need the Claims service at `claims_url` (they fail while it's unreachable). The attestation certificate API doesn't depend on this setting. With `claims_enabled=false`, the requests fall through to the entity APIs and fail: a request to raise an attestation is taken as a create request for an entity type named `send`, and fails with 404.
:::

## Raise an attestation

Sends some of a record's data for attestation, against one of the attestation policies of its schema. The attestor then sees it as a claim in the [Claims API](/registry/api-reference/claims-api).

<ApiOperation spec="registry-api" path="/api/v1/send" method="post" />

`PUT` is also accepted.

`entityId` is the record's `osid`, returned when you create the record or [get it](/registry/api-reference/registry#get-an-entity-by-id).

## Get all claims

<ApiOperation spec="registry-api" path="/api/v1/{entityName}/claims" method="get" />

## Get a claim by ID

<ApiOperation spec="registry-api" path="/api/v1/{entityName}/claims/{claimId}" method="get" />

## Attest a claim

<ApiOperation spec="registry-api" path="/api/v1/{entityName}/claims/{claimId}/attest" method="post" />

## Get an attestation certificate

Renders an attestation of a record as a certificate.

::: info Rendering
The API needs `certificate_enabled=true` (the default). With Signature V2 it renders through the Credentials service: for PDF and HTML, send `template-id` (a template from the credential schema) or a `template`. With the legacy Signature V1 it uses the `certificate-api` service, which the docs' setups don't run. With `certificate_enabled=false` it returns `Certificate service not enabled!`; if the certificate can't be produced, it returns 400.

It checks no owner or role: any valid token can fetch any record's certificate (no token is needed if the schema's `roles` include `anonymous`; without one otherwise, the response is 400).
:::

<ApiOperation spec="registry-api" path="/api/v1/{entityName}/{entityId}/attestation/{attestationName}/{attestationId}" method="get" />
