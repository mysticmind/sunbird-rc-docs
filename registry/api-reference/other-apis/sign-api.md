---
title: "Sign API"
---

# Sign API

<ApiVersion spec="registry-api" />

::: warning Legacy: Signature V1 only
This API signs through the Signature V1 certificate signer. With Signature V2 (the Credentials services), it does not produce a credential: it answers 200 with `params.status` set to `UNSUCCESSFUL`. With Signature V2, the Registry signs records when they are created or updated: get a record's credential with [Get an entity by ID](/registry/api-reference/registry/get-an-entity-by-id#get-the-signed-credential) and `Accept: application/vc+ld+json`. With signing off (`signature_enabled=false`), this API returns 503.
:::

## Sign the Payload without storing

<ApiOperation spec="registry-api" path="/utils/sign" method="post" />
