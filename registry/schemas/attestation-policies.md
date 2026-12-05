---
title: "Attestation policies"
---

# Attestation policies

<ApiVersion spec="registry-api" />

::: warning Experimental
The runtime policy APIs are not covered by the Registry's tests, policies are stored without validation, and stored policies are only used when `attestationPolicy.search_enabled` is on (see below). Prefer defining policies in the schema's `_osConfig.attestationPolicies`.
:::

Policies are usually defined in a schema's `_osConfig.attestationPolicies` (see [Schema configuration](/registry/schemas/schema-configuration)). These APIs create and manage additional policies for an entity type at runtime; they're stored in the registry and start in `DRAFT` status.

All these APIs need `Authorization: Bearer $TOKEN` and `Content-Type: application/json` headers (see [Generate a token](/registry/api-reference/registry/using-the-apis#generate-a-token)). Unless stated otherwise, they return a standard response envelope with the outcome in `params.status` and the data in `result`. An unknown entity type, or a policy the caller did not create, returns **400** with `params.errmsg` set to `Invalid entity name`; other failures return **500**.

## Policy fields

The same fields as a schema's policies: see [Attestation policies](/registry/schemas/schema-configuration#attestation-policies) in Schema configuration. `name` is required and must be unique for the entity type; the registry sets `entity`, `createdBy`, `status` and `updatedAt` itself.

## Create a policy

<ApiOperation spec="registry-api" path="/api/v1/{entityName}/attestationPolicy" method="post" />

The caller's token may only carry entity types listed in the registry setting `create_attestation_access_entities` (default `User`). The policy is created in `DRAFT` status and `result` holds the new policy's ID. If the caller is not allowed, or the name is already used, the API also returns 400 with `Invalid entity name`.

## List policies

<ApiOperation spec="registry-api" path="/api/v1/{entityName}/attestationPolicies" method="get" />

If the caller's token carries `{entity-type}`, `result` lists the entity type's policies: those defined in the schema, plus stored ones when the registry's `attestationPolicy.search_enabled` setting is `true` (off by default; the `search_attestation_db` variable in `application.yml` doesn't reach it, see [Environment Variable Reference](/registry/configure/environment-variables#more-registry-settings)). Otherwise `result` lists only the policies the caller created for that entity type.

## Update a policy

<ApiOperation spec="registry-api" path="/api/v1/{entityName}/attestationPolicy/{policyUUID}" method="put" />

Only the user who created the policy can update it. Send the full policy, as returned by the list API, with your changes, including its `osid`.

## Change a policy's status

<ApiOperation spec="registry-api" path="/api/v1/{entityName}/attestationPolicy/{policyId}/{status}" method="put" />

Sets the status of a policy you created. `{status}` is `DRAFT` or `PUBLISHED`. No request body is needed.

## Delete a policy

<ApiOperation spec="registry-api" path="/api/v1/{entityName}/attestationPolicy/{policyId}" method="delete" />

Deletes a policy you created. On success, `result` is `"deleted"`.
