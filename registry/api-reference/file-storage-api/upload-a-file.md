---
title: "Upload A File"
---

# Upload A File

<ApiOperation spec="registry-api" path="/api/v1/{entity-type}/{entity-id}/{property}/documents" method="post" />

## Replace a file

<ApiOperation spec="registry-api" path="/api/v1/{entity-type}/{entity-id}/{property}/documents/{document-id}" method="put" />

Deletes the existing document and uploads a new one in its place. Send the new file as a `multipart/form-data` field named `file` (singular). The headers and response are the same as for upload; the new file gets a new `document-id`, returned in `documentLocations`.
