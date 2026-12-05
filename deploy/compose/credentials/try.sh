#!/usr/bin/env bash
# Issues, verifies and revokes a credential with Sunbird RC Credentials on its own, against the stack in
# docker-compose.yml (or any deployment: set IDENTITY, SCHEMA and CREDENTIAL). Needs curl and jq.
# The guide credentials/guides/issue-from-your-system.md shows each step from this file (the region blocks).
set -euo pipefail

# region setup
IDENTITY=${IDENTITY:-http://localhost:3332}
SCHEMA=${SCHEMA:-http://localhost:3333}
CREDENTIAL=${CREDENTIAL:-http://localhost:3000}

post() { curl -sS --fail-with-body -X POST "$1" -H 'Content-Type: application/json' -d "$2"; }
# endregion setup
step() { printf '\n== %s\n' "$1"; }

step '1. Create the issuer DID'
# region issuer
ISSUER=$(post "$IDENTITY/did/generate" '{
  "content": [{ "method": "rcw", "alsoKnownAs": ["example-university"], "services": [] }]
}' | jq -r '.[0].id')
# endregion issuer
echo "$ISSUER"

step '2. Create a credential schema'
# region schema
SCHEMA_ID=$(post "$SCHEMA/credential-schema" '{
  "schema": {
    "type": "https://w3c-ccg.github.io/vc-json-schemas/",
    "version": "1.0.0",
    "name": "Course Completion",
    "author": "'"$ISSUER"'",
    "authored": "2026-12-01T00:00:00Z",
    "schema": {
      "$id": "Course-Completion-1.0",
      "$schema": "https://json-schema.org/draft/2019-09/schema",
      "description": "A learner completed a course",
      "type": "object",
      "properties": {
        "id": { "type": "string" },
        "name": { "type": "string" },
        "course": { "type": "string" },
        "grade": { "type": "string" }
      },
      "required": ["name", "course"],
      "additionalProperties": false
    }
  },
  "tags": ["example"],
  "status": "PUBLISHED"
}' | jq -r '.schema.id')
# endregion schema
echo "$SCHEMA_ID"

step '3. Issue a credential'
# region issue
ISSUED=$(post "$CREDENTIAL/credentials/issue" '{
  "credential": {
    "@context": ["https://www.w3.org/2018/credentials/v1", { "@vocab": "https://example.org/terms#" }],
    "type": ["VerifiableCredential", "CourseCompletion"],
    "issuer": "'"$ISSUER"'",
    "issuanceDate": "2026-12-01T00:00:00Z",
    "expirationDate": "2030-12-31T00:00:00Z",
    "credentialSubject": {
      "id": "did:example:learner-42",
      "name": "Asha Rao",
      "course": "Data Literacy",
      "grade": "A"
    }
  },
  "credentialSchemaId": "'"$SCHEMA_ID"'",
  "credentialSchemaVersion": "1.0.0",
  "tags": ["example"]
}')
CREDENTIAL_ID=$(echo "$ISSUED" | jq -r '.credential.id')
# endregion issue
echo "$ISSUED" | jq '.credential'

step '4. Verify it, by id and as a document'
# region verify
curl -sS --fail-with-body "$CREDENTIAL/credentials/$CREDENTIAL_ID/verify"; echo
post "$CREDENTIAL/credentials/verify" "$(echo "$ISSUED" | jq '{verifiableCredential: .credential}')"
# endregion verify
echo

step '5. Issue the same credential as an SD-JWT'
# region sd-jwt
post "$CREDENTIAL/credentials/issue" '{
  "format": "vc+sd-jwt",
  "credential": {
    "@context": ["https://www.w3.org/2018/credentials/v1", { "@vocab": "https://example.org/terms#" }],
    "type": ["VerifiableCredential", "CourseCompletion"],
    "issuer": "'"$ISSUER"'",
    "issuanceDate": "2026-12-01T00:00:00Z",
    "credentialSubject": { "id": "did:example:learner-42", "name": "Asha Rao", "course": "Data Literacy", "grade": "A" }
  },
  "credentialSchemaId": "'"$SCHEMA_ID"'",
  "credentialSchemaVersion": "1.0.0",
  "tags": ["example"]
}' | jq -r '.credential'
# endregion sd-jwt

step '6. Find the learner'"'"'s credentials'
# region search
post "$CREDENTIAL/credentials/search" '{ "subject": { "id": "did:example:learner-42" } }' | jq -r '.[].id'
# endregion search

step '7. Revoke the credential, then verify it again'
# region revoke
curl -sS --fail-with-body -X DELETE "$CREDENTIAL/credentials/$CREDENTIAL_ID" | jq -r '.status'
curl -sS --fail-with-body "$CREDENTIAL/credentials/$CREDENTIAL_ID/verify"
# endregion revoke
echo

# The flow worked only if the revoked credential now fails verification by id
curl -sS "$CREDENTIAL/credentials/$CREDENTIAL_ID/verify" | jq -e '.checks[0].revoked == "NOK"' >/dev/null
printf '\nDone: issued, verified and revoked %s\n' "$CREDENTIAL_ID"
