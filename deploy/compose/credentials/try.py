#!/usr/bin/env python3
"""Issues, verifies and revokes a credential with Sunbird RC Credentials on its own.

The steps, each explained in the guide credentials/guides/issue-from-your-system.md:

  1. Create the issuer's DID.
  2. Create a credential schema, with the issuer as author.
  3. Issue a credential to a learner.
  4. Verify it, by id and as a document.
  5. Issue the same credential as an SD-JWT.
  6. Find the learner's credentials.
  7. Revoke the credential, and verify it again.

Run it with `python3 try.py`, against docker-compose.yml or any deployment (set IDENTITY, SCHEMA and CREDENTIAL).
It needs Python 3.9 or later and nothing else. It prints each step's result, and stops at the first request that
fails.
"""
import copy
import json
import os
import sys
import urllib.error
import urllib.request


# Helpers: HTTP requests and printing. The steps below use only these.

def request(method, url, body=None):
    """Send a request, with an optional JSON body, and return (status, response as parsed JSON or text)."""
    data = json.dumps(body).encode() if body is not None else None
    headers = {"Content-Type": "application/json"} if body is not None else {}
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data, headers, method=method)) as response:
            return response.status, parse(response.read())
    except urllib.error.HTTPError as error:
        return error.code, parse(error.read())
    except urllib.error.URLError as error:
        sys.exit(f"Can't reach {url}: {error.reason}. Is the service running?")


def parse(raw):
    text = raw.decode()
    try:
        return json.loads(text)
    except ValueError:
        return text


def call(method, url, body=None):
    """Send a request and return its response; stop the script if it fails."""
    status, response = request(method, url, body)
    if status >= 400:
        sys.exit(f"{method} {url} failed with {status}: {response}")
    return response


def get(url):
    return call("GET", url)


def post(url, body):
    return call("POST", url, body)


def delete(url):
    return call("DELETE", url)


def show(data):
    print(json.dumps(data, indent=2))


def step(title):
    print(f"\n== {title}")


# region setup
IDENTITY = os.environ.get("IDENTITY", "http://localhost:3332")
SCHEMA = os.environ.get("SCHEMA", "http://localhost:3333")
CREDENTIAL = os.environ.get("CREDENTIAL", "http://localhost:3000")
# endregion setup

step("1. Create the issuer DID")
# region issuer
dids = post(f"{IDENTITY}/did/generate", {
    "content": [{"method": "rcw", "alsoKnownAs": ["example-university"], "services": []}],
})
issuer_did = dids[0]["id"]
# endregion issuer
print(issuer_did)

step("2. Create a credential schema")
# region schema
created = post(f"{SCHEMA}/credential-schema", {
    "schema": {
        "type": "https://w3c-ccg.github.io/vc-json-schemas/",
        "version": "1.0.0",
        "name": "Course Completion",
        "author": issuer_did,
        "authored": "2026-12-01T00:00:00Z",
        "schema": {
            "$id": "Course-Completion-1.0",
            "$schema": "https://json-schema.org/draft/2019-09/schema",
            "description": "A learner completed a course",
            "type": "object",
            "properties": {
                "id": {"type": "string"},
                "name": {"type": "string"},
                "course": {"type": "string"},
                "grade": {"type": "string"},
            },
            "required": ["name", "course"],
            "additionalProperties": False,
        },
    },
    "tags": ["example"],
    "status": "PUBLISHED",
})
schema_id = created["schema"]["id"]
# endregion schema
print(schema_id)

step("3. Issue a credential")
# region issue
issue_request = {
    "credential": {
        "@context": ["https://www.w3.org/2018/credentials/v1", {"@vocab": "https://example.org/terms#"}],
        "type": ["VerifiableCredential", "CourseCompletion"],
        "issuer": issuer_did,
        "issuanceDate": "2026-12-01T00:00:00Z",
        "expirationDate": "2030-12-31T00:00:00Z",
        "credentialSubject": {
            "id": "did:example:learner-42",
            "name": "Asha Rao",
            "course": "Data Literacy",
            "grade": "A",
        },
    },
    "credentialSchemaId": schema_id,
    "credentialSchemaVersion": "1.0.0",
    "tags": ["example"],
}
issued = post(f"{CREDENTIAL}/credentials/issue", issue_request)
credential_id = issued["credential"]["id"]
# endregion issue
show(issued["credential"])

step("4. Verify it, by id and as a document")
# region verify
show(get(f"{CREDENTIAL}/credentials/{credential_id}/verify"))
show(post(f"{CREDENTIAL}/credentials/verify", {"verifiableCredential": issued["credential"]}))
# endregion verify

step("5. Issue the same credential as an SD-JWT")
# region sd-jwt
sd_jwt_request = copy.deepcopy(issue_request)
sd_jwt_request["format"] = "dc+sd-jwt"
del sd_jwt_request["credential"]["expirationDate"]

sd_jwt = post(f"{CREDENTIAL}/credentials/issue", sd_jwt_request)["credential"]
print(sd_jwt)
# endregion sd-jwt

step("6. Find the learner's credentials")
# region search
found = post(f"{CREDENTIAL}/credentials/search", {"subject": {"id": "did:example:learner-42"}})
for credential in found:
    print(credential["id"])
# endregion search

step("7. Revoke the credential, then verify it again")
# region revoke
revoked = post(f"{CREDENTIAL}/credentials/{credential_id}/revoke", {"reasonCode": "ISSUED_IN_ERROR"})
print(revoked["status"])

after = get(f"{CREDENTIAL}/credentials/{credential_id}/verify")
show(after)
# endregion revoke

if after["checks"][0]["revoked"] != "NOK":
    sys.exit("The revoked credential still verifies")
print(f"\nDone: issued, verified and revoked {credential_id}")
