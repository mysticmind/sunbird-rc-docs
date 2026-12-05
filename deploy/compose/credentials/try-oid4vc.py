#!/usr/bin/env python3
"""The OID4VC service's wallet flows, with this script standing in for the wallet and the verifier.

The steps, each explained on the docs page credentials/api-reference/oid4vc-service-api.md:

  0. Discovery: the issuer's metadata.
  1. An issuer DID, a holder DID, and a credential schema opted into OpenID4VCI.
  2. Issuance: the issuer makes an offer; the wallet swaps its code for a token, proves it holds the holder's key,
     and gets the credential, which then verifies.
  3. Issuance failures, each with the status code the docs give.
  4. Presentation: the verifier asks for a credential; the wallet signs a presentation of it; the verifier reads
     the result.
  5. Presentation failures.
  6. The other formats: vc+sd-jwt, mso_mdoc, and a credential with a rendering template.

Run it with `python3 try-oid4vc.py`, against docker-compose.yml with the oid4vc profile, or any deployment (set
OID4VC, IDENTITY, SCHEMA and CREDENTIAL). Where creating offers and presentation requests needs a token (with the
Registry), set ISSUER_TOKEN. It needs Python 3.9 or later and nothing else. It prints each step's result, and stops
at the first response that isn't what the docs say.
"""
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request


# Helpers: HTTP requests, checks and printing. The steps below use only these.

def request(method, url, body=None, form=None, token=None):
    """Send a request and return (status, response, content type). The response is parsed JSON, or text.

    body is sent as JSON, form as a form; token goes in the Authorization header.
    """
    headers = {}
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    if form is not None:
        data = urllib.parse.urlencode(form).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data, headers, method=method)) as response:
            return response.status, parse(response.read()), response.headers.get("Content-Type")
    except urllib.error.HTTPError as error:
        return error.code, parse(error.read()), error.headers.get("Content-Type")
    except urllib.error.URLError as error:
        sys.exit(f"Can't reach {url}: {error.reason}. Is the service running?")


def parse(raw):
    text = raw.decode()
    try:
        return json.loads(text)
    except ValueError:
        return text


def call(method, url, **options):
    """Send a request and return its response; stop the script if it fails."""
    status, response, _ = request(method, url, **options)
    if status >= 400:
        sys.exit(f"{method} {url} failed with {status}: {response}")
    return response


def get(url, **options):
    return call("GET", url, **options)


def post(url, body=None, **options):
    return call("POST", url, body=body, **options)


def status_of(method, url, **options):
    """Send a request and return only its status code."""
    return request(method, url, **options)[0]


def check(status, expected, what):
    """Stop the script unless a failure case returned the status code the docs give."""
    if status != expected:
        sys.exit(f"expected {expected}, got {status}: {what}")
    print(f"ok: {what} ({status})")


def jwt_payload(jwt):
    """The decoded payload (middle part) of a JWT."""
    part = jwt.split(".")[1]
    return json.loads(base64.urlsafe_b64decode(part + "=" * (-len(part) % 4)))


def show(data):
    print(json.dumps(data))


def step(title):
    print(f"\n== {title}")


# region setup
OID4VC = os.environ.get("OID4VC", "http://localhost:3400")
IDENTITY = os.environ.get("IDENTITY", "http://localhost:3332")
SCHEMA = os.environ.get("SCHEMA", "http://localhost:3333")
CREDENTIAL = os.environ.get("CREDENTIAL", "http://localhost:3000")
ISSUER_TOKEN = os.environ.get("ISSUER_TOKEN")
# endregion setup

step("0. Discovery")
# region discovery
metadata = get(f"{OID4VC}/.well-known/openid-credential-issuer")
issuer_url = metadata["credential_issuer"]
print(issuer_url)

oauth = get(f"{OID4VC}/.well-known/openid-configuration")
print(oauth["issuer"], oauth["token_endpoint"])


def local(url):
    """An address the service returns, made reachable from here: its public address (issuer_url) is swapped for
    OID4VC. They're the same with Docker Compose; on Kubernetes the public address is in-cluster."""
    if url.startswith(issuer_url):
        return OID4VC + url[len(issuer_url):]
    return url
# endregion discovery

step("1. Issuer and holder DIDs, and an OID4VCI-enabled schema")
# region did
def new_did(name, key_type=None):
    """A new DID from the Identity service; key_type JsonWebKey2020 gives an EC P-256 key."""
    did_request = {"method": "rcw", "alsoKnownAs": [f"{name}-{time.time_ns()}"], "services": []}
    if key_type:
        did_request["keyPairType"] = key_type
    return post(f"{IDENTITY}/did/generate", {"content": [did_request]})[0]["id"]


issuer_did = new_did("oid4vc-issuer")
holder_did = new_did("oid4vc-holder")
# endregion did
# region schema
def new_schema(author, oid4vci_config):
    """A published credential schema with the given author and oid4vciConfig; returns its id."""
    created = post(f"{SCHEMA}/credential-schema", {
        "schema": {
            "type": "https://w3c-ccg.github.io/vc-json-schemas/",
            "version": "1.0.0",
            "name": "Course Badge",
            "author": author,
            "authored": "2026-01-01T00:00:00Z",
            "schema": {
                "$id": "Course-Badge-1.0",
                "$schema": "https://json-schema.org/draft/2019-09/schema",
                "description": "A badge for completing a course",
                "type": "object",
                "properties": {"name": {"type": "string"}},
                "required": ["name"],
                "additionalProperties": True,
            },
        },
        "tags": ["oid4vc-example"],
        "status": "PUBLISHED",
        "oid4vciConfig": oid4vci_config,
    })
    return created["schema"]["id"]


schema_id = new_schema(issuer_did, {
    "oid4vciEnabled": True,
    "oid4vciFormats": ["jwt_vc_json", "ldp_vc", "vc+sd-jwt"],
    "display": [{"name": "Course Badge", "locale": "en-US"}],
})
# The issuer's metadata now lists the schema once per format: <schema id>_<format>
metadata = get(f"{OID4VC}/.well-known/openid-credential-issuer")
print(sorted(metadata["credential_configurations_supported"]))
# endregion schema

step("2. Issue a credential to the wallet (jwt_vc_json)")
# region offer
offer_request = {
    "credential_configuration_id": schema_id,
    "format": "jwt_vc_json",
    "claims": {"name": "Asha Rao"},
}
offer = post(f"{OID4VC}/oid4vc/offer", offer_request, token=ISSUER_TOKEN)
print(offer["qr_data"])  # what a wallet scans

# The wallet fetches the offer from the address in qr_data
offer_id = offer["offer_id"]
fetched = get(f"{OID4VC}/oid4vc/offer/{offer_id}")
print(fetched["credential_configuration_ids"])
# endregion offer
# region token
# The grant type's name, from the OpenID4VCI spec; the offer lists its code under it
PRE_AUTHORIZED = "urn:ietf:params:oauth:grant-type:pre-authorized_code"
pre_auth_code = offer["credential_offer"]["grants"][PRE_AUTHORIZED]["pre-authorized_code"]

tokens = post(f"{OID4VC}/oid4vc/token", form={
    "grant_type": PRE_AUTHORIZED,
    "pre-authorized_code": pre_auth_code,
})
access_token = tokens["access_token"]
c_nonce = tokens["c_nonce"]
# endregion token
# region proof
# The proof: the holder's key signs the c_nonce, addressed (aud) to the issuer
proof_jwt = post(f"{IDENTITY}/utils/sign-jwt", {
    "DID": holder_did,
    "payload": {"aud": issuer_url, "nonce": c_nonce},
    "header": {"typ": "openid4vci-proof+jwt"},
})["jwt"]
# endregion proof
# region credential
credential_request = {"proof": {"proof_type": "jwt", "jwt": proof_jwt}}
issued = post(f"{OID4VC}/oid4vc/credential", credential_request, token=access_token)["credential"]


def verify(credential):
    """Verify a credential with the Credential Issuance service. Returns its response, failed checks included."""
    status, response, content_type = request("POST", f"{CREDENTIAL}/credentials/verify",
                                             body={"verifiableCredential": credential})
    return response


show(verify(issued)["checks"])
# endregion credential

step("3. Issuance failures")
# region issue-failures
reused_code = status_of("POST", f"{OID4VC}/oid4vc/token", form={
    "grant_type": PRE_AUTHORIZED,
    "pre-authorized_code": pre_auth_code,
})
check(reused_code, 400, "the code again")

# The offer request from section 2, with one field changed ({**a, ...} copies a dictionary)
unknown_schema = status_of("POST", f"{OID4VC}/oid4vc/offer", token=ISSUER_TOKEN,
                           body={**offer_request, "credential_configuration_id": "did:schema:unknown"})
check(unknown_schema, 404, "an unknown schema")

wrong_format = status_of("POST", f"{OID4VC}/oid4vc/offer", token=ISSUER_TOKEN,
                         body={**offer_request, "format": "mso_mdoc"})
check(wrong_format, 400, "a format the schema lacks")

unknown_offer = status_of("GET", f"{OID4VC}/oid4vc/offer/00000000-0000-0000-0000-000000000000")
check(unknown_offer, 404, "an unknown offer")

no_token = status_of("POST", f"{OID4VC}/oid4vc/credential", body=credential_request)
check(no_token, 401, "no access token")
# endregion issue-failures

step("4. Present it to a verifier (OpenID4VP)")
# region vp-request
query = {
    "dcql_query": {
        "credentials": [{
            "id": "course",
            "format": "jwt_vc_json",
            "claims": [{"path": ["credentialSubject", "name"]}],
        }],
    },
}
vp_request = post(f"{OID4VC}/vp/request", query, token=ISSUER_TOKEN)
transaction_id = vp_request["transaction_id"]

# The wallet fetches the request object: what to present, and the nonce and state to use
request_object = get(local(vp_request["request_uri"]))
print(request_object["client_id"], request_object["nonce"], request_object["state"])
# endregion vp-request
# region vp-response
def present(signer, request_object):
    """The response a wallet posts: a presentation of the credential, signed by signer, for this request."""
    vp_jwt = post(f"{IDENTITY}/utils/sign-jwt", {
        "DID": signer,
        "payload": {
            "aud": request_object["client_id"],
            "nonce": request_object["nonce"],
            "vp": {"verifiableCredential": [issued]},
        },
        "header": {"typ": "JWT"},
    })["jwt"]
    # vp_token is keyed by the id of the credential query it answers ("course" above)
    return {"state": request_object["state"], "vp_token": {"course": [vp_jwt]}}


presentation = present(holder_did, request_object)
show(post(f"{OID4VC}/vp/response", presentation))

result = get(f"{OID4VC}/vp/status/{transaction_id}", token=ISSUER_TOKEN)
show({"status": result["status"], "verified": result["verified"], "checks": result["checks"]})
# endregion vp-response

step("5. Presentation failures")
# region vp-failures
again = status_of("POST", f"{OID4VC}/vp/response", body=presentation)
check(again, 400, "the same presentation again")

unknown_state = status_of("POST", f"{OID4VC}/vp/response",
                          body={**presentation, "state": "no-such-state"})
check(unknown_state, 400, "an unknown state")

unknown_transaction = status_of("GET", f"{OID4VC}/vp/status/00000000-0000-0000-0000-000000000000",
                                token=ISSUER_TOKEN)
check(unknown_transaction, 404, "an unknown transaction")

# Someone else signs a presentation of the holder's credential, for a new request
impostor_did = new_did("oid4vc-impostor")
new_request = post(f"{OID4VC}/vp/request", query, token=ISSUER_TOKEN)
new_request_object = get(local(new_request["request_uri"]))
impostor = status_of("POST", f"{OID4VC}/vp/response",
                     body=present(impostor_did, new_request_object))
check(impostor, 403, "someone else's credential")
# endregion vp-failures

step("6. Other formats")
# region issue-function
def issue(schema_id, credential_format, claims):
    """Section 2's steps in one function: offer, token, proof and credential. Returns the credential."""
    offer = post(f"{OID4VC}/oid4vc/offer", {
        "credential_configuration_id": schema_id,
        "format": credential_format,
        "claims": claims,
    }, token=ISSUER_TOKEN)
    code = offer["credential_offer"]["grants"][PRE_AUTHORIZED]["pre-authorized_code"]
    tokens = post(f"{OID4VC}/oid4vc/token", form={
        "grant_type": PRE_AUTHORIZED,
        "pre-authorized_code": code,
    })
    proof = post(f"{IDENTITY}/utils/sign-jwt", {
        "DID": holder_did,
        "payload": {"aud": issuer_url, "nonce": tokens["c_nonce"]},
        "header": {"typ": "openid4vci-proof+jwt"},
    })["jwt"]
    response = post(f"{OID4VC}/oid4vc/credential", {"proof": {"proof_type": "jwt", "jwt": proof}},
                    token=tokens["access_token"])
    return response["credential"]
# endregion issue-function
# region sd-jwt
sd_jwt = issue(schema_id, "vc+sd-jwt", {"name": "Asha Rao", "age_over_18": True})

# An SD-JWT is the signed JWT, then one disclosure per claim, each ending in ~
jwt, *disclosures, _ = sd_jwt.split("~")
print(len(disclosures), "disclosures")
show(verify(sd_jwt)["checks"])
# endregion sd-jwt
# region mdoc
mdoc_issuer_did = new_did("oid4vc-mdoc-issuer", key_type="JsonWebKey2020")
mdoc_schema_id = new_schema(mdoc_issuer_did, {
    "oid4vciEnabled": True,
    "oid4vciFormats": ["mso_mdoc"],
    "display": [{"name": "Driving Licence", "locale": "en-US"}],
    "mdoc": {"docType": "org.iso.18013.5.1.mDL", "namespace": "org.iso.18013.5.1"},
})
mdoc = issue(mdoc_schema_id, "mso_mdoc", {"name": "Asha Rao"})

checked = verify(mdoc)
show({"checks": checked["checks"], "docType": checked["docType"]})

tampered = verify(mdoc + "AAAA")  # extra bytes: verification must fail
show(tampered.get("checks") or tampered.get("errors"))
# endregion mdoc
# region render
render_schema_id = new_schema(issuer_did, {
    "oid4vciEnabled": True,
    "oid4vciFormats": ["jwt_vc_json"],
    "display": [{"name": "Course Badge", "locale": "en-US"}],
    "renderMethod": {
        "type": "SvgRenderingTemplate",
        "name": "Badge",
        "svg": '<svg xmlns="http://www.w3.org/2000/svg" width="300" height="150">'
               '<text x="10" y="50">{{credentialSubject.name}}</text></svg>',
    },
})
rendered = issue(render_schema_id, "jwt_vc_json", {"name": "Asha Rao"})

# The credential links to the template; a verifier fetches it from there
payload = jwt_payload(rendered)
vc = payload.get("vc", payload)  # a JWT credential carries its data under "vc"
template_url = local(vc["renderMethod"][0]["id"])
status, template, content_type = request("GET", template_url)
print(status, content_type)
# endregion render

if checked["checks"][0]["proof"] != "OK" or "<svg" not in template:
    sys.exit("The mdoc or the rendering template isn't what the docs say")
print("\nDone: issued to a wallet, presented to a verifier, and checked the failures and the other formats.")
