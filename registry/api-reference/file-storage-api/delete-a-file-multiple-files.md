---
title: "Delete A File/ Multiple Files"
---

# Delete A File/ Multiple Files

<ApiVersion spec="registry-api" />

There are two delete endpoints: one deletes a single uploaded file, the other deletes a list of files.

## Delete a single file

<ApiOperation spec="registry-api" path="/api/v1/{entity}/{entityId}/{property}/documents/{documentId}" method="delete" />

## Delete multiple files

<ApiOperation spec="registry-api" path="/api/v1/{entity}/{entityId}/{property}/documents" method="delete" />
