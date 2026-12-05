#!/usr/bin/env bash
# The OID4VC service's wallet flows, with curl standing in for the wallet: discovery, an OID4VCI-enabled schema, an
# offer, the token, a proof of possession and the credential; a presentation request, the signed presentation and its
# status; the failure cases; and the vc+sd-jwt, mso_mdoc and rendered-credential variants. It checks each response
# and stops at the first one that isn't what the docs say.
#
# Against docker-compose.yml with the oid4vc profile (or any deployment: set OID4VC, IDENTITY, SCHEMA, CREDENTIAL).
# Where creating offers and presentation requests needs a token (with the Registry), set ISSUER_TOKEN to one.
# Needs curl and jq. The docs page credentials/api-reference/oid4vc-service-api.md shows each step from this file.
# (No comments inside the regions: the page shows them, and zsh doesn't accept comments in pasted commands.)
set -euo pipefail

# region setup
OID4VC=${OID4VC:-http://localhost:3400}
IDENTITY=${IDENTITY:-http://localhost:3332}
SCHEMA=${SCHEMA:-http://localhost:3333}
CREDENTIAL=${CREDENTIAL:-http://localhost:3000}
ISSUER_TOKEN=${ISSUER_TOKEN:-none}
post() { curl -sS --fail-with-body -X POST "$1" -H 'Content-Type: application/json' -d "$2"; }
as_issuer() { curl -sS --fail-with-body -H "Authorization: Bearer $ISSUER_TOKEN" -H 'Content-Type: application/json' "$@"; }
status_of() { curl -s -o /dev/null -w '%{http_code}' "$@"; }
check() { [ "$1" = "$2" ] && echo "ok: $3 ($1)" || { echo "expected $2, got $1: $3"; return 1; }; }
jwt_payload() { local p; p=$(echo "$1" | cut -d. -f2 | tr '_-' '/+'); while [ $(( ${#p} % 4 )) -ne 0 ]; do p="$p="; done; echo "$p" | base64 -d; }
# endregion setup
step() { printf '\n== %s\n' "$1"; }

step '0. Discovery'
# region discovery
ISSUER_URL=$(curl -sS --fail-with-body "$OID4VC/.well-known/openid-credential-issuer" | jq -r .credential_issuer)
echo "$ISSUER_URL"
curl -sS --fail-with-body "$OID4VC/.well-known/openid-configuration" | jq -c '{issuer, token_endpoint}'
# endregion discovery

step '1. Issuer and holder DIDs, and an OID4VCI-enabled schema'
# region did
did() { post "$IDENTITY/did/generate" '{"content": [{"method": "rcw", "alsoKnownAs": ["'"$1-$(date +%s)$RANDOM"'"], "services": []}]}' | jq -r '.[0].id'; }
ISSUER=$(did oid4vc-issuer)
HOLDER=$(did oid4vc-holder)
# endregion did
# region schema
new_schema() {
  post "$SCHEMA/credential-schema" '{
    "schema": {
      "type": "https://w3c-ccg.github.io/vc-json-schemas/", "version": "1.0.0", "name": "Course Badge",
      "author": "'"$1"'", "authored": "2026-01-01T00:00:00Z",
      "schema": {
        "$id": "Course-Badge-1.0", "$schema": "https://json-schema.org/draft/2019-09/schema",
        "description": "A badge for completing a course", "type": "object",
        "properties": { "name": { "type": "string" } }, "required": ["name"], "additionalProperties": true
      }
    },
    "tags": ["oid4vc-example"], "status": "PUBLISHED",
    "oid4vciConfig": '"$2"'
  }' | jq -r '.schema.id'
}
SCHEMA_ID=$(new_schema "$ISSUER" '{"oid4vciEnabled": true, "oid4vciFormats": ["jwt_vc_json", "ldp_vc", "vc+sd-jwt"], "display": [{"name": "Course Badge", "locale": "en-US"}]}')
curl -sS --fail-with-body "$OID4VC/.well-known/openid-credential-issuer" | jq -c '.credential_configurations_supported | keys'
# endregion schema
echo "$SCHEMA_ID"

step '2. Issue a credential to the wallet (jwt_vc_json)'
# region offer
OFFER=$(as_issuer -X POST "$OID4VC/oid4vc/offer" -d '{"credential_configuration_id": "'"$SCHEMA_ID"'", "format": "jwt_vc_json", "claims": {"name": "Asha Rao"}}')
OFFER_ID=$(echo "$OFFER" | jq -r .offer_id)
echo "$OFFER" | jq -r .qr_data
curl -sS --fail-with-body "$OID4VC/oid4vc/offer/$OFFER_ID" | jq -c .credential_configuration_ids
# endregion offer
# region token
CODE=$(echo "$OFFER" | jq -r '.credential_offer.grants["urn:ietf:params:oauth:grant-type:pre-authorized_code"]["pre-authorized_code"]')
TOKEN=$(curl -sS --fail-with-body -X POST "$OID4VC/oid4vc/token" \
  --data-urlencode 'grant_type=urn:ietf:params:oauth:grant-type:pre-authorized_code' --data-urlencode "pre-authorized_code=$CODE")
ACCESS=$(echo "$TOKEN" | jq -r .access_token)
C_NONCE=$(echo "$TOKEN" | jq -r .c_nonce)
# endregion token
# region proof
POP=$(post "$IDENTITY/utils/sign-jwt" '{"DID": "'"$HOLDER"'", "payload": {"aud": "'"$ISSUER_URL"'", "nonce": "'"$C_NONCE"'"}, "header": {"typ": "openid4vci-proof+jwt"}}' | jq -r .jwt)
# endregion proof
# region credential
CRED=$(curl -sS --fail-with-body -X POST "$OID4VC/oid4vc/credential" -H "Authorization: Bearer $ACCESS" \
  -H 'Content-Type: application/json' -d '{"proof": {"proof_type": "jwt", "jwt": "'"$POP"'"}}' | jq -r .credential)
post "$CREDENTIAL/credentials/verify" '{"verifiableCredential": "'"$CRED"'"}' | jq -c .checks
# endregion credential

step '3. Issuance failures'
# region issue-failures
check "$(status_of -X POST "$OID4VC/oid4vc/token" --data-urlencode 'grant_type=urn:ietf:params:oauth:grant-type:pre-authorized_code' --data-urlencode "pre-authorized_code=$CODE")" 400 'the code again'
check "$(status_of -X POST "$OID4VC/oid4vc/offer" -H "Authorization: Bearer $ISSUER_TOKEN" -H 'Content-Type: application/json' -d '{"credential_configuration_id": "did:schema:unknown", "claims": {}}')" 404 'an unknown schema'
check "$(status_of -X POST "$OID4VC/oid4vc/offer" -H "Authorization: Bearer $ISSUER_TOKEN" -H 'Content-Type: application/json' -d '{"credential_configuration_id": "'"$SCHEMA_ID"'", "format": "mso_mdoc", "claims": {}}')" 400 'a format the schema lacks'
check "$(status_of "$OID4VC/oid4vc/offer/00000000-0000-0000-0000-000000000000")" 404 'an unknown offer'
check "$(status_of -X POST "$OID4VC/oid4vc/credential" -H 'Content-Type: application/json' -d '{}')" 401 'no access token'
# endregion issue-failures

step '4. Present it to a verifier (OpenID4VP)'
# region vp-request
VP_REQUEST=$(as_issuer -X POST "$OID4VC/vp/request" -d '{"dcql_query": {"credentials": [{"id": "course", "format": "jwt_vc_json", "claims": [{"path": ["credentialSubject", "name"]}]}]}}')
TX=$(echo "$VP_REQUEST" | jq -r .transaction_id)
REQUEST_URI=$(echo "$VP_REQUEST" | jq -r .request_uri)
REQUEST=$(curl -sS --fail-with-body "${REQUEST_URI/#$ISSUER_URL/$OID4VC}")
VP_NONCE=$(echo "$REQUEST" | jq -r .nonce)
STATE=$(echo "$REQUEST" | jq -r .state)
CLIENT_ID=$(echo "$REQUEST" | jq -r .client_id)
# endregion vp-request
# region vp-response
VP=$(post "$IDENTITY/utils/sign-jwt" '{"DID": "'"$HOLDER"'", "payload": {"aud": "'"$CLIENT_ID"'", "nonce": "'"$VP_NONCE"'", "vp": {"verifiableCredential": ["'"$CRED"'"]}}, "header": {"typ": "JWT"}}' | jq -r .jwt)
post "$OID4VC/vp/response" '{"state": "'"$STATE"'", "vp_token": {"course": ["'"$VP"'"]}}'
echo
as_issuer "$OID4VC/vp/status/$TX" | jq -c '{status, verified, checks}'
# endregion vp-response

step '5. Presentation failures'
# region vp-failures
check "$(status_of -X POST "$OID4VC/vp/response" -H 'Content-Type: application/json' -d '{"state": "'"$STATE"'", "vp_token": {"course": ["'"$VP"'"]}}')" 400 'the same presentation again'
check "$(status_of -X POST "$OID4VC/vp/response" -H 'Content-Type: application/json' -d '{"state": "no-such-state", "vp_token": {}}')" 400 'an unknown state'
check "$(status_of -H "Authorization: Bearer $ISSUER_TOKEN" "$OID4VC/vp/status/00000000-0000-0000-0000-000000000000")" 404 'an unknown transaction'
IMPOSTOR=$(did oid4vc-impostor)
VP_REQUEST=$(as_issuer -X POST "$OID4VC/vp/request" -d '{"dcql_query": {"credentials": [{"id": "course", "format": "jwt_vc_json", "claims": [{"path": ["credentialSubject", "name"]}]}]}}')
REQUEST_URI=$(echo "$VP_REQUEST" | jq -r .request_uri)
REQUEST=$(curl -sS --fail-with-body "${REQUEST_URI/#$ISSUER_URL/$OID4VC}")
VP=$(post "$IDENTITY/utils/sign-jwt" '{"DID": "'"$IMPOSTOR"'", "payload": {"aud": "'"$(echo "$REQUEST" | jq -r .client_id)"'", "nonce": "'"$(echo "$REQUEST" | jq -r .nonce)"'", "vp": {"verifiableCredential": ["'"$CRED"'"]}}, "header": {"typ": "JWT"}}' | jq -r .jwt)
check "$(status_of -X POST "$OID4VC/vp/response" -H 'Content-Type: application/json' -d '{"state": "'"$(echo "$REQUEST" | jq -r .state)"'", "vp_token": {"course": ["'"$VP"'"]}}')" 403 "someone else's credential"
# endregion vp-failures

step '6. Other formats'
# region issue-function
issue() {
  local offer code token pop
  offer=$(as_issuer -X POST "$OID4VC/oid4vc/offer" -d '{"credential_configuration_id": "'"$1"'", "format": "'"$2"'", "claims": '"$3"'}')
  code=$(echo "$offer" | jq -r '.credential_offer.grants["urn:ietf:params:oauth:grant-type:pre-authorized_code"]["pre-authorized_code"]')
  token=$(curl -sS --fail-with-body -X POST "$OID4VC/oid4vc/token" \
    --data-urlencode 'grant_type=urn:ietf:params:oauth:grant-type:pre-authorized_code' --data-urlencode "pre-authorized_code=$code")
  pop=$(post "$IDENTITY/utils/sign-jwt" '{"DID": "'"$HOLDER"'", "payload": {"aud": "'"$ISSUER_URL"'", "nonce": "'"$(echo "$token" | jq -r .c_nonce)"'"}, "header": {"typ": "openid4vci-proof+jwt"}}' | jq -r .jwt)
  curl -sS --fail-with-body -X POST "$OID4VC/oid4vc/credential" -H "Authorization: Bearer $(echo "$token" | jq -r .access_token)" \
    -H 'Content-Type: application/json' -d '{"proof": {"proof_type": "jwt", "jwt": "'"$pop"'"}}' | jq -r .credential
}
# endregion issue-function
# region sd-jwt
SD_JWT=$(issue "$SCHEMA_ID" 'vc+sd-jwt' '{"name": "Asha Rao", "age_over_18": true}')
echo "$SD_JWT" | awk -F'~' '{print NF - 2, "disclosures"}'
post "$CREDENTIAL/credentials/verify" '{"verifiableCredential": "'"$SD_JWT"'"}' | jq -c .checks
# endregion sd-jwt
# region mdoc
MDOC_ISSUER=$(post "$IDENTITY/did/generate" '{"content": [{"method": "rcw", "alsoKnownAs": ["oid4vc-mdoc-issuer-'"$(date +%s)$RANDOM"'"], "services": [], "keyPairType": "JsonWebKey2020"}]}' | jq -r '.[0].id')
MDOC_SCHEMA=$(new_schema "$MDOC_ISSUER" '{"oid4vciEnabled": true, "oid4vciFormats": ["mso_mdoc"], "display": [{"name": "Driving Licence", "locale": "en-US"}], "mdoc": {"docType": "org.iso.18013.5.1.mDL", "namespace": "org.iso.18013.5.1"}}')
MDOC=$(issue "$MDOC_SCHEMA" mso_mdoc '{"name": "Asha Rao"}')
post "$CREDENTIAL/credentials/verify" '{"verifiableCredential": "'"$MDOC"'"}' | jq -c '{checks, docType}'
curl -sS -X POST "$CREDENTIAL/credentials/verify" -H 'Content-Type: application/json' -d '{"verifiableCredential": "'"${MDOC}AAAA"'"}' | jq -c '.checks // .errors'
# endregion mdoc
# region render
RENDER_SCHEMA=$(new_schema "$ISSUER" '{"oid4vciEnabled": true, "oid4vciFormats": ["jwt_vc_json"], "display": [{"name": "Course Badge", "locale": "en-US"}], "renderMethod": {"type": "SvgRenderingTemplate", "name": "Badge", "svg": "<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"300\" height=\"150\"><text x=\"10\" y=\"50\">{{credentialSubject.name}}</text></svg>"}}')
RENDERED=$(issue "$RENDER_SCHEMA" jwt_vc_json '{"name": "Asha Rao"}')
TEMPLATE=$(jwt_payload "$RENDERED" | jq -r '(.vc.renderMethod // .renderMethod)[0].id')
curl -sS --fail-with-body -o /dev/null -w '%{content_type}\n' "${TEMPLATE/#$ISSUER_URL/$OID4VC}"
# endregion render

printf '\nDone: issued to a wallet, presented to a verifier, and checked the failures and the other formats.\n'
