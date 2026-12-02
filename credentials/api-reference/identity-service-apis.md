---
title: "Identity Service APIs"
---

# Identity Service APIs

::: info
The reference below is generated from the sunbird-rc-core OpenAPI spec, which does not yet cover some current identity-service endpoints: `POST /utils/sign-jwt`, `POST /utils/verify-jwt`, `POST /utils/sign-sd-jwt`, `POST /utils/verify-sd-jwt`, `POST /utils/sign-mdoc`, `POST /utils/verify-mdoc`, `GET /.well-known/jwks.json`, `GET /{id}/did.json`, and the `keyPairType` field on `POST /did/generate`.
:::

<ApiOperation spec="identity-api" path="/health" method="get" />

<ApiOperation spec="identity-api" path="/did/generate" method="post" />

<ApiOperation spec="identity-api" path="/did/resolve/{id}" method="get" />

<ApiOperation spec="identity-api" path="/utils/sign" method="post" />

<ApiOperation spec="identity-api" path="/utils/verify" method="post" />

