---
title: "Entity APIs"
description: "Create, invite, read, update, revoke and delete the records of an entity type."
---

# Entity APIs

<ApiVersion spec="registry-api" />

The Entity APIs create and change the records of an entity type. For a walkthrough from invite to attestation, and for getting tokens, see [Using the APIs](/registry/api-reference/registry/using-the-apis): an owner's token comes from [Generate a token](/registry/api-reference/registry/using-the-apis#generate-a-token), and a token with the `admin` role from [Generate an admin token](/registry/api-reference/registry/using-the-apis#generate-an-admin-token).

## Create an entity

Adds a record of an entity type. The body is validated against the entity's schema. Who may create records is set by the schema's `roles`. If the schema has a `credentialTemplate` and signing is on, the record is signed when it is created.

<ApiOperation spec="registry-api" path="/api/v1/{entityName}" method="post" />

::: info Asynchronous mode
Whether entities are created synchronously or asynchronously is a server setting, not a request option: set `ASYNC_ENABLED=true` (the registry's `async_enabled` environment variable) to turn it on. The `mode` and `callbackUrl` query parameters are accepted but ignored. In asynchronous mode the response returns `result.{entity-type}.transactionId` instead of `osid`.
:::

Important fields in the response body:

| Field | Type | Description |
| --- | --- | --- |
| `result.{entity-type}.osid` | `string` | The ID of the created record, used to read and change it |

## Invite an entity

Adds a record with minimal information, for example to invite another actor to the system. Who may invite is set by the schema's `inviteRoles`.

<ApiOperation spec="registry-api" path="/api/v1/{entityName}/invite" method="post" />

Important fields in the response body:

| Field                       | Type     | Description                                                                                    |
| --------------------------- | -------- | ---------------------------------------------------------------------------------------------- |
| `result.{entity-type}.osid` | `string` | The ID of the created record, used to read and change it |

::: info How an invite differs from create
* **No required-field validation.** Invite skips the schema's `required` checks, so a record can start with minimal information. To validate required fields, use the [create an entity API](/registry/api-reference/registry#create-an-entity).
* **Not signed.** Invited records get no verifiable credential (the registry setting `invite_signature_enabled`, default `true`, means "skip signing"). To issue a credential, create the record with the create API, or update it after the invite.
* **Creates the owner's sign-in.** When the schema has `ownershipAttributes`, the invite also creates the owner's Keycloak user, with the password from the field `ownershipAttributes.password` points to, or else the default user password (`KEYCLOAK_DEFAULT_USER_PASSWORD`).
:::

## Get an entity

Returns the records of an entity type that the caller owns (the records whose `osOwner` contains the token's user), in pages. Send the owner's token: see [Generate a token](/registry/api-reference/registry/using-the-apis#generate-a-token).

<ApiOperation spec="registry-api" path="/api/v1/{entityName}" method="get" />

## Get an entity by ID

Reads one record by its `osid`. The caller must own the record, have one of the schema's `roles`, or be an attestor for the entity type, unless the schema's `roles` include `anonymous`. In {{version:registry}}, a schema that has `roles` but no `ownershipAttributes` doesn't enforce the roles here: a failed role check is only logged, so any valid token is accepted.

<ApiOperation spec="registry-api" path="/api/v1/{entityName}/{entityId}" method="get" />

Important variables in the response body:

| Field              | Type   | Description                                                                                                                                                                                                                            |
| ------------------ | ------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `_osState/{field}` | String | State of an attestable field. Can be `DRAFT` (when it has not been sent for attestation), `ATTESTATION_REQUESTED` (when sent for attestation), `PUBLISHED` (when successfully attested), `REJECTED` (when rejected by the attestor) and `INVALID` (when the value changed after it was attested) |
| `osOwner`          | Array  | Keycloak user IDs of the record's owners.                                                                                                                                                                                              |

### Get the signed credential

When the Registry signs records (Signature V2, `signature_enabled=true`), send `Accept: application/vc+ld+json` to get the record's verifiable credential instead of its data (`REGISTRY` and `TOKEN` as in this page's examples):

```bash
curl -sS "$REGISTRY/api/v1/{entityName}/{entityId}" \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Accept: application/vc+ld+json'
```

Invited records are not signed, so they have no credential: see [Invite an entity](/registry/api-reference/registry#invite-an-entity).

## Update an entity

Changes a record. The Registry merges the body into the stored record: fields you leave out keep their values. For an array property, send the whole array: items keep their `osid`, items without one are added, and items you leave out are removed.

<ApiOperation spec="registry-api" path="/api/v1/{entityName}/{entityId}" method="put" />

If the record has a signed credential, the update revokes it and issues a new one. Every published attestation of the record is invalidated (and its credential revoked), whatever changed; pending ones whose data changed go back to draft and their claims are closed. Policies of type `AUTOMATED` raise their claims again.

## Create a property

Adds a value to a property of an existing record, for example a new item to an array property such as `education`. The path after the record's ID names the property. If the record has a signed credential, the Registry issues a new one and revokes the old one in the signature service (it isn't added to the `RevokedCredential` list).

<ApiOperation spec="registry-api" path="/api/v1/{entityName}/{entityId}/{property}" method="post" />

## Update a property

Changes one item of a property of an existing record, identified by the item's `osid`. If the record has a signed credential, the change revokes it and issues a new one. Published attestations of the record are invalidated, except one whose policy name is the property's name.

<ApiOperation spec="registry-api" path="/api/v1/{entityName}/{entityId}/{property}/{propertyId}" method="put" />

## Revoke a credential

Revokes the verifiable credential issued for a record. The record itself stays.

<ApiOperation spec="registry-api" path="/api/v1/{entityName}/{entityId}/revoke" method="post" />

The API removes the record's reference to its credential (`_osCredentialId` with Signature V2, `_osSignedData` with the legacy Signature V1) and adds the credential to the registry's `RevokedCredential` list. With Signature V2 it also revokes the credential in the Credentials service. Checking it by id with the [Verify API](/registry/api-reference/other-apis#verify) then returns `false`; checking the whole credential document still returns `true`. Fetching it as `application/vc+ld+json` afterwards returns **500**, because the record no longer points to it.

No request body is needed. Revoking a credential that is already revoked returns 500 with `Credential is already revoked`.

Updating or deleting a record also revokes its credential; an update then issues a new one.

## Delete an entity

Deletes a record. This is a soft delete (the record is marked deleted and no longer returned), unless the Registry runs with `hard_delete_enabled=true`.

<ApiOperation spec="registry-api" path="/api/v1/{entityName}/{entityId}" method="delete" />

If the entity has a signed credential, deleting it also revokes that credential.
