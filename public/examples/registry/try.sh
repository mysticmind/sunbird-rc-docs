#!/usr/bin/env bash
# A first flow against the Registry in docker-compose.yml: an administrator invites a learner (which also creates
# their sign-in), the learner reads their own record, and the administrator reads and searches. Needs curl and jq,
# and the .env next to this file. The docs page registry/install/docker-compose.md shows each step from this file.
set -euo pipefail
cd "$(dirname "$0")"

# region setup
if [ -f .env ]; then source .env; fi   # KEYCLOAK_SECRET and KEYCLOAK_DEFAULT_USER_PASSWORD (or set them yourself)
REGISTRY=${REGISTRY:-http://localhost:8081}
# Ask Keycloak for tokens as "keycloak:8080", the address the Registry knows it by: a token's issuer must match
TOKEN_URL=http://keycloak:8080/auth/realms/sunbird-rc/protocol/openid-connect/token
token() { curl -sS --fail-with-body --resolve keycloak:8080:127.0.0.1 "$TOKEN_URL" "$@" | jq -r .access_token; }
# endregion setup
# In production, use the public address instead: REGISTRY=https://<PUBLIC_HOST>/registry AUTH=https://<PUBLIC_HOST>
if [ -n "${AUTH:-}" ]; then
  TOKEN_URL=$AUTH/auth/realms/sunbird-rc/protocol/openid-connect/token
  token() { curl -sS --fail-with-body "$TOKEN_URL" "$@" | jq -r .access_token; }
fi
step() { printf '\n== %s\n' "$1"; }

step '1. Get an administrator token'
# region admin-token
ADMIN=$(token -d grant_type=client_credentials -d client_id=admin-api -d client_secret="$KEYCLOAK_SECRET")
# endregion admin-token
echo "${ADMIN:0:24}..."

step '2. Invite a learner'
# region invite
EMAIL="asha.$(date +%s)@example.org"   # unique, so the flow can run again
ID=$(curl -sS --fail-with-body -X POST "$REGISTRY/api/v1/Learner/invite" \
  -H "Authorization: Bearer $ADMIN" -H 'Content-Type: application/json' \
  -d '{"name": "Asha Rao", "email": "'"$EMAIL"'", "phone": "9000000001", "course": "Data Literacy", "grade": "A"}' \
  | jq -r '.result.Learner.osid')
echo "Invited: $ID"
# endregion invite

step '3. The learner signs in and reads their own record'
# region owner
LEARNER=$(token -d grant_type=password -d client_id=registry-frontend \
  -d username="$EMAIL" -d password="$KEYCLOAK_DEFAULT_USER_PASSWORD")
curl -sS --fail-with-body "$REGISTRY/api/v1/Learner" -H "Authorization: Bearer $LEARNER" | jq '.data[0]'
# endregion owner

step '4. The administrator reads the record and searches'
# region admin-read
curl -sS --fail-with-body "$REGISTRY/api/v1/Learner/$ID" -H "Authorization: Bearer $ADMIN" | jq .
curl -sS --fail-with-body -X POST "$REGISTRY/api/v1/Learner/search" \
  -H "Authorization: Bearer $ADMIN" -H 'Content-Type: application/json' \
  -d '{"filters": {"course": {"eq": "Data Literacy"}}}' | jq '.data'
# endregion admin-read

if [ "${SIGNATURE_ENABLED:-false}" = true ]; then
  step '5. Create a record directly, and get its signed credential (credentials profile)'
  # region signed
  SIGNED=$(curl -sS --fail-with-body -X POST "$REGISTRY/api/v1/Learner" \
    -H "Authorization: Bearer $ADMIN" -H 'Content-Type: application/json' \
    -d '{"name": "Bala Iyer", "email": "bala.'"$(date +%s)"'@example.org", "course": "Data Literacy", "grade": "B"}' \
    | jq -r '.result.Learner.osid')
  curl -sS --fail-with-body "$REGISTRY/api/v1/Learner/$SIGNED" \
    -H "Authorization: Bearer $ADMIN" -H 'Accept: application/vc+ld+json' | jq .
  # endregion signed
  curl -sS "$REGISTRY/api/v1/Learner/$SIGNED" -H "Authorization: Bearer $ADMIN" -H 'Accept: application/vc+ld+json' \
    | jq -e '.proof.type == "Ed25519Signature2020"' >/dev/null

  step '6. Verify the credential, revoke it, and verify again'
  # region verify-revoke
  CREDENTIAL_ID=$(curl -sS --fail-with-body "$REGISTRY/api/v1/Learner/$SIGNED" -H "Authorization: Bearer $ADMIN" \
    | jq -r '._osCredentialId')
  verify() { curl -sS -X POST "$REGISTRY/api/v1/verify" -H 'Content-Type: application/json' \
    -d '{"signedCredentials": "'"$CREDENTIAL_ID"'"}'; echo; }
  verify                                                       # true
  curl -sS --fail-with-body -X POST "$REGISTRY/api/v1/Learner/$SIGNED/revoke" \
    -H "Authorization: Bearer $ADMIN" | jq -r '.params.status'   # SUCCESSFUL
  verify                                                       # false: verify by id to see a revocation
  # endregion verify-revoke
fi

printf '\nDone: invited, signed in and found learner %s\n' "$ID"
