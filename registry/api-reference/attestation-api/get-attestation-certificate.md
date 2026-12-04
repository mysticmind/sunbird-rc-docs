---
title: "Get attestation certificate"
---

# Get attestation certificate

<ApiVersion spec="registry-api" />

Renders an attestation of a record as a certificate.

::: warning Legacy: needs the Signature V1 certificate service
The API needs `certificate_enabled=true` (the default) and renders through the Signature V1 `certificate-api` service, which the Docker Compose setup does not run. With `certificate_enabled=false` it returns `Certificate service not enabled!`; if the certificate cannot be produced, it returns 400.
:::

## Retrieve Attestation Certificate

<ApiOperation spec="registry-api" path="/api/v1/{entityName}/{entityId}/attestation/{attestationName}/{attestationId}" method="get" />
