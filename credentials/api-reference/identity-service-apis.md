---
title: "Identity service APIs"
---

# Identity service APIs

<ApiVersion spec="identity-api" />

<ApiOperation spec="identity-api" path="/health" method="get" />

<ApiOperation spec="identity-api" path="/did/generate" method="post" />

<ApiOperation spec="identity-api" path="/did/resolve/{id}" method="get" />

<ApiOperation spec="identity-api" path="/{id}/did.json" method="get" />

<ApiOperation spec="identity-api" path="/.well-known/jwks.json" method="get" />

<ApiOperation spec="identity-api" path="/utils/sign" method="post" />

<ApiOperation spec="identity-api" path="/utils/verify" method="post" />

<ApiOperation spec="identity-api" path="/utils/sign-jwt" method="post" />

<ApiOperation spec="identity-api" path="/utils/verify-jwt" method="post" />

<ApiOperation spec="identity-api" path="/utils/sign-sd-jwt" method="post" />

<ApiOperation spec="identity-api" path="/utils/verify-sd-jwt" method="post" />

<ApiOperation spec="identity-api" path="/utils/sign-mdoc" method="post" />

<ApiOperation spec="identity-api" path="/utils/verify-mdoc" method="post" />

<ApiOperation spec="identity-api" path="/utils/verify-mdoc-issuer" method="post" />
