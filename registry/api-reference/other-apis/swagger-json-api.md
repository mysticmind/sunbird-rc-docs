---
title: "Swagger JSON API"
---

# Swagger JSON API

<ApiVersion spec="registry-api" />

## Returns all available registry apis

Returns a Swagger 2.0 document of the entity APIs, generated from the loaded schemas. `host` and `schemes` are taken from the request. The same document is shown at `/swagger-ui.html`. Both need `swagger_enabled` (default `true`).

<ApiOperation spec="registry-api" path="/api/docs/swagger.json" method="get" />
