---
title: "Publish A Schema"
---

# Publish A Schema

<ApiVersion spec="registry-api" />

## Request

## Publish a Schema

<ApiOperation spec="registry-api" path="/api/v1/Schema/{entityId}" method="put" />

Publishing is one-way: a `PUBLISHED` schema cannot be set back to `DRAFT`, and its definition can no longer be changed.
