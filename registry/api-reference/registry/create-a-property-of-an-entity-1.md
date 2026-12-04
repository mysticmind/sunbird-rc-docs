---
title: "Revoke a credential"
description: "Revokes the verifiable credential issued for a record"
---

# Revoke a credential

<ApiVersion spec="registry-api" />

Revokes the verifiable credential issued for a record. The record itself stays.

## Revoke a record's credential

<ApiOperation spec="registry-api" path="/api/v1/{entityName}/{entityId}/revoke" method="post" />

The API removes the record's reference to its credential (`_osCredentialId` with Signature V2, `_osSignedData` with the legacy Signature V1) and adds the credential to the registry's `RevokedCredential` list. With Signature V2 it also revokes the credential in the Credentials service. Checking it with the [Verify API](/registry/api-reference/other-apis/verify-api) then fails.

No request body is needed. Revoking a credential that is already revoked returns 500 with `Credential is already revoked`.

Updating or deleting a record also revokes its credential; an update then issues a new one.
