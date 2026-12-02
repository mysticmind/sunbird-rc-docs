---
title: "Credential Issuance APIs"
---

# Credential Issuance APIs

::: info
The reference below is generated from the sunbird-rc-core OpenAPI spec, which does not yet cover some current credentials-service endpoints: `GET /credentials`, `POST /credentials/verify` (verify a credential passed in the body, including `jwt_vc_json`, `vc+sd-jwt` and `mso_mdoc`), and `GET /credentials/status-list/{id}`.
:::

<ApiOperation spec="issue-api" path="/credentials/issue" method="post" />

<ApiOperation spec="issue-api" path="/credentials/{id}" method="get" />

<ApiOperation spec="issue-api" path="/credentials/{id}" method="delete" />

<ApiOperation spec="issue-api" path="/credentials/search" method="post" />

<ApiOperation spec="issue-api" path="/credentials/{id}/verify" method="get" />

<ApiOperation spec="issue-api" path="/credentials/revocation-list" method="get" />

