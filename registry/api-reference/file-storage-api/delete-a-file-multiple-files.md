---
title: "Delete files"
---

# Delete files

<ApiVersion spec="registry-api" />

There are two delete endpoints: one deletes a single uploaded file, the other deletes a list of files.

## Delete a single file

<ApiOperation spec="registry-api" path="/api/v1/{entity}/{entityId}/{property}/documents/{documentId}" method="delete" />

## Delete multiple files

<ApiOperation spec="registry-api" path="/api/v1/{entity}/{entityId}/{property}/documents" method="delete" />

::: warning List only this record's files
The Registry checks that the caller may change the record in the URL, but deletes every location in the body without checking that it belongs to that record. Send only locations returned for this record. In the response, `errors` lists the bucket of each location that could not be deleted.
:::
