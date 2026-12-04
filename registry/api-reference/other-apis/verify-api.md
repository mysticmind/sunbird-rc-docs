---
title: "Verify API"
---

# Verify API

<ApiVersion spec="registry-api" />

Checks a signed credential. The endpoint is public: it needs no token. It needs signing to be on (`signature_enabled=true`).

<ApiOperation spec="registry-api" path="/api/v1/verify" method="post" />

The Registry first checks its list of revoked credentials. A revoked credential returns **400** with `{"verified": false, "results": "Credential is revoked"}`. Otherwise the credential goes to the signature service, and the response is **200** with that service's result: `true` if the credential verifies, `false` if it does not. If verification cannot run, the response is 400 with an empty body.
