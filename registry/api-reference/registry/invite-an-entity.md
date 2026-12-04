---
title: "Invite an entity"
description: "Adds a record with minimal information and creates its owner's sign-in"
---

# Invite an entity

<ApiVersion spec="registry-api" />

Adds a record with minimal information, for example to invite another actor to the system. Who may invite is set by the schema's `inviteRoles`.

## Invite an Entity

<ApiOperation spec="registry-api" path="/api/v1/{entityName}/invite" method="post" />

Important Fields in Response Body

| Field                       | Type     | Description                                                                                    |
| --------------------------- | -------- | ---------------------------------------------------------------------------------------------- |
| `result.{entity-type}.osid` | `string` | The ID of the created record, used to read and change it |

::: info How an invite differs from create
* **No required-field validation.** Invite skips the schema's `required` checks, so a record can start with minimal information. To validate required fields, use the [create an entity API](/registry/api-reference/registry/create-an-entity).
* **Not signed.** Invited records get no verifiable credential (the registry setting `invite_signature_enabled`, default `true`, means "skip signing"). To issue a credential, create the record with the create API, or update it after the invite.
* **Creates the owner's sign-in.** When the schema has `ownershipAttributes`, the invite also creates the owner's Keycloak user, with the default user password (`KEYCLOAK_DEFAULT_USER_PASSWORD`).
:::
