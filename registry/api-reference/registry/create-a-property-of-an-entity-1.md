---
title: "Revoke a Credential"
description: "To revoke an existing VC (Verifiable Credential) or an entity, we need to make the following HTTP request"
---

# Revoke a Credential

<ApiVersion spec="registry-api" />

To revoke an existing VC (Verifiable Credential) or an entity, we need to make the following HTTP request

## This revokes an existing  verifiable credential

<ApiOperation spec="registry-api" path="/api/v1/{entityName}/{entityId}/revoke" method="post" />

The API revokes a verifiable credential by updating the signature data attached to it. This is done by updating the *\_osSignedData* field in the corresponding entity table to an *Empty String*. and storing the signedData in the **RevokedCredential** Registry.

No request body is needed.
