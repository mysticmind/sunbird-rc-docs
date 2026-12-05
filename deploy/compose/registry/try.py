#!/usr/bin/env python3
"""A first flow against the Registry in docker-compose.yml.

The steps, each explained on the docs page registry/install/docker-compose.md:

  1. Get an administrator token.
  2. Invite a learner, which also creates their sign-in.
  3. The learner signs in and reads their own record.
  4. The administrator reads the record and searches.
  5. With signing on (SIGNATURE_ENABLED=true and the credentials profile): create a record and get its signed
     credential.
  6. Verify the credential, revoke it, and verify it again.

Run it from this folder with `python3 try.py`. It needs Python 3.9 or later and nothing else, and reads the
settings it needs from .env (or from the environment, which wins). It prints each step's result, and stops at the
first request that fails.

In production, set the public addresses: REGISTRY=https://<PUBLIC_HOST>/registry AUTH=https://<PUBLIC_HOST>
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

os.chdir(os.path.dirname(os.path.abspath(__file__)))


# Helpers: settings, HTTP requests and printing. The steps below use only these.

def setting(name, default=None):
    """A setting from the environment, else from .env, else the default."""
    if name in os.environ:
        return os.environ[name]
    if os.path.exists(".env"):
        for line in open(".env"):
            key, sep, value = line.strip().partition("=")
            if sep and key == name and not line.startswith("#"):
                return value
    return default


def request(method, url, body=None, form=None, token=None, headers=None, resolve=None):
    """Send a request and return (status, response). The response is parsed JSON, or text.

    body is sent as JSON, form as a form; token goes in the Authorization header. resolve connects to another
    address while keeping the URL's host name in the Host header, like curl's --resolve.
    """
    headers = dict(headers or {})
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    if form is not None:
        data = urllib.parse.urlencode(form).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if resolve:
        parts = urllib.parse.urlsplit(url)
        headers["Host"] = parts.netloc
        url = parts._replace(netloc=f"{resolve}:{parts.port}").geturl()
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


def call(method, url, **options):
    """Send a request and return its response; stop the script if it fails."""
    status, response = request(method, url, **options)
    if status >= 400:
        sys.exit(f"{method} {url} failed with {status}: {response}")
    return response


def get(url, **options):
    return call("GET", url, **options)


def post(url, body=None, **options):
    return call("POST", url, body=body, **options)


def show(data):
    print(json.dumps(data, indent=2))


def step(title):
    print(f"\n== {title}")


# region setup
REGISTRY = setting("REGISTRY", "http://localhost:8081")
AUTH = setting("AUTH")

if AUTH:
    TOKEN_URL = f"{AUTH}/auth/realms/sunbird-rc/protocol/openid-connect/token"
    RESOLVE = None
else:
    TOKEN_URL = "http://keycloak:8080/auth/realms/sunbird-rc/protocol/openid-connect/token"
    RESOLVE = "127.0.0.1"


def token(**form):
    """A token from Keycloak, for the given grant."""
    return post(TOKEN_URL, form=form, resolve=RESOLVE)["access_token"]
# endregion setup


step("1. Get an administrator token")
# region admin-token
admin_token = token(
    grant_type="client_credentials",
    client_id="admin-api",
    client_secret=setting("KEYCLOAK_SECRET"),
)
# endregion admin-token
print(admin_token[:24] + "...")

step("2. Invite a learner")
# region invite
email = f"asha.{time.time_ns()}@example.org"  # unique, so the flow can run again

invited = post(f"{REGISTRY}/api/v1/Learner/invite", token=admin_token, body={
    "name": "Asha Rao",
    "email": email,
    "phone": "9000000001",
    "course": "Data Literacy",
    "grade": "A",
})
learner_id = invited["result"]["Learner"]["osid"]
print("Invited:", learner_id)
# endregion invite

step("3. The learner signs in and reads their own record")
# region owner
learner_token = token(
    grant_type="password",
    client_id="registry-frontend",
    username=email,
    password=setting("KEYCLOAK_DEFAULT_USER_PASSWORD"),
)
own_records = get(f"{REGISTRY}/api/v1/Learner", token=learner_token)
show(own_records["data"][0])
# endregion owner

step("4. The administrator reads the record and searches")
# region admin-read
show(get(f"{REGISTRY}/api/v1/Learner/{learner_id}", token=admin_token))

found = post(f"{REGISTRY}/api/v1/Learner/search", token=admin_token, body={
    "filters": {"course": {"eq": "Data Literacy"}},
})
show(found["data"])
# endregion admin-read

if setting("SIGNATURE_ENABLED") == "true":
    step("5. Create a record directly, and get its signed credential (credentials profile)")
    # region signed
    created = post(f"{REGISTRY}/api/v1/Learner", token=admin_token, body={
        "name": "Bala Iyer",
        "email": f"bala.{time.time_ns()}@example.org",
        "course": "Data Literacy",
        "grade": "B",
    })
    signed_id = created["result"]["Learner"]["osid"]

    credential = get(f"{REGISTRY}/api/v1/Learner/{signed_id}", token=admin_token,
                     headers={"Accept": "application/vc+ld+json"})
    show(credential)
    # endregion signed
    if credential["proof"]["type"] != "Ed25519Signature2020":
        sys.exit("The credential isn't signed with Ed25519Signature2020")

    step("6. Verify the credential, revoke it, and verify again")
    # region verify-revoke
    record = get(f"{REGISTRY}/api/v1/Learner/{signed_id}", token=admin_token)
    credential_id = record["_osCredentialId"]  # the signed credential's id, kept on the record
    verify_request = {"signedCredentials": credential_id}

    print("Valid:", post(f"{REGISTRY}/api/v1/verify", verify_request))

    revoked = post(f"{REGISTRY}/api/v1/Learner/{signed_id}/revoke", token=admin_token)
    print("Revoke:", revoked["params"]["status"])

    valid_after = post(f"{REGISTRY}/api/v1/verify", verify_request)
    print("Valid after revoking:", valid_after)
    # endregion verify-revoke
    if valid_after is not False:
        sys.exit("The revoked credential still verifies")

print(f"\nDone: invited, signed in and found learner {learner_id}")
