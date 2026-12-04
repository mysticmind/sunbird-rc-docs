---
title: "File storage APIs"
description: "Upload files for a record, and retrieve, replace or delete them."
---

# File storage APIs {{status:registry-file-storage}}

<ApiVersion spec="registry-api" />

File Storage APIs upload files for a record, such as documents or HTML templates, and retrieve or delete them later. The files are stored in [MinIO](https://min.io/) or another S3-compatible store.

::: info Turn it on
Set `filestorage_enabled=true` and the `filestorage_*` variables (see [Environment Variable Reference](/registry/configure/environment-variables#file-storage)). The Docker Compose example does not include MinIO.
:::

Unless the schema's `roles` include `anonymous`, the caller must own the record or have one of the schema's `roles`; attestors of the entity type can also read files. In {{version:registry}}, a schema that has `roles` but no `ownershipAttributes` doesn't enforce the roles here: a failed role check is only logged, so any valid token is accepted.

## Upload a file

<ApiOperation spec="registry-api" path="/api/v1/{entity}/{entityId}/{property}/documents" method="post" />

### Replace a file

<ApiOperation spec="registry-api" path="/api/v1/{entity}/{entityId}/{property}/documents/{documentId}" method="put" />

Deletes the existing document and uploads a new one in its place. Send the new file as a `multipart/form-data` field named `file` (singular). The headers and response are the same as for upload; the new file gets a new `document-id`, returned in `documentLocations`.

## Get an uploaded file

<ApiOperation spec="registry-api" path="/api/v1/{entity}/{entityId}/{property}/documents/{documentId}" method="get" />

## Delete files

There are two delete endpoints: one deletes a single uploaded file, the other deletes a list of files.

### Delete a single file

<ApiOperation spec="registry-api" path="/api/v1/{entity}/{entityId}/{property}/documents/{documentId}" method="delete" />

### Delete multiple files

<ApiOperation spec="registry-api" path="/api/v1/{entity}/{entityId}/{property}/documents" method="delete" />

::: warning List only this record's files
The Registry checks that the caller may change the record in the URL, but deletes every location in the body without checking that it belongs to that record. Send only locations returned for this record. In the response, `errors` lists the bucket of each location that could not be deleted.
:::
