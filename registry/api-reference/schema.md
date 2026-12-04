---
title: "Schema APIs"
description: "Create, read, update, publish and delete entity schemas at runtime."
---

# Schema APIs

<ApiVersion spec="registry-api" />

The Schema APIs create, read, update, publish and delete entity schemas at runtime. Creating a schema needs a token with the `admin` role: see [Generate an admin token](/registry/api-reference/registry/using-the-apis#generate-an-admin-token). In {{version:registry}}, reading, updating, publishing and deleting a schema by its id need a valid token but don't check the role (a failed check is only logged), so any authenticated user can change schemas: keep the Registry's APIs away from untrusted users.

## Create a schema

<ApiOperation spec="registry-api" path="/api/v1/Schema" method="post" />

Important fields in the response body:

| Field                  | Type     | Description                                                                                     |
| ---------------------- | -------- | ----------------------------------------------------------------------------------------------- |
| `result.Schema.osid`   | `string` | The ID of the created schema, used to get, update, publish and delete it                        |

A new schema is a draft unless the body sets `status` to `PUBLISHED`: [publish it](/registry/api-reference/schema#publish-a-schema) before creating records of its entity type. Set `"status": "DRAFT"` explicitly when creating a draft: in {{version:registry}}, a schema created without a `status` has none stored, and can't be deleted (the delete fails with "The property does not exist").

## Get a schema

<ApiOperation spec="registry-api" path="/api/v1/Schema/{entityId}" method="get" />

## Update a schema

<ApiOperation spec="registry-api" path="/api/v1/Schema/{entityId}" method="put" variant="update-schema" />

The body is merged into the stored schema: send only the fields you change. Once a schema is `PUBLISHED`, its status cannot be set back to `DRAFT`, and changes inside its `definitions` are rejected. Other parts of the JSON schema, such as `_osConfig`, can still be updated and take effect.

## Publish a schema

<ApiOperation spec="registry-api" path="/api/v1/Schema/{entityId}" method="put" />

Publishing makes the entity type available: records can be created only once its schema is `PUBLISHED`. The body is merged into the stored schema, so `{"status": "PUBLISHED"}` is enough.

Publishing is one-way: a `PUBLISHED` schema cannot be set back to `DRAFT`, and changes inside its `definitions` are rejected. Other parts, such as `_osConfig`, can still be updated.

## Delete a schema

Only a schema in `DRAFT` status can be deleted, and only if that status was set (see [Create a schema](#create-a-schema)). Deleting a `PUBLISHED` schema fails.

<ApiOperation spec="registry-api" path="/api/v1/Schema/{entityId}" method="delete" />
