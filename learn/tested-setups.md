---
title: "Tested setups"
description: "Which Sunbird RC setups these docs were tested on, what each test checked, and what wasn't tested."
---

# Tested setups

Every setup these docs describe was run end to end by following the published pages from scratch, in a clean folder, as a new user would, with nothing from the docs' own source. Each problem found was fixed in the docs, the example files or the Helm chart, and then the setup was run again.

Tested with **Registry {{version:registry}}** and **Credentials {{version:credentials}}**, on Docker Compose and on a single-node Kubernetes cluster. The tests are repeated for each release.

## What was tested

**Tested with the trial settings** means the Helm chart's [trial](/use/kubernetes#try-it), on a single-node cluster: Postgres and a dev-mode Vault inside the release, one replica of each service, no Ingress (the services reached with `kubectl port-forward`), and the trial's known secrets. The production settings and high availability rows were tested on top of it, each changing what it describes: your own Secret, your own certificate authority, more replicas, Vault as a separate cluster.

| Setup | Docker Compose | Kubernetes (Helm) |
| --- | --- | --- |
| Registry only | Tested | Tested with the trial settings |
| Credentials only | Tested | Tested with the trial settings |
| Registry and Credentials, with signed credentials | Tested | Tested with the trial settings |
| Wallets: the OID4VC service (OpenID4VCI and OpenID4VP) | Tested | Tested |
| Production settings | Tested on one machine: nginx with HTTPS, Vault as a server | Tested: your own Secret, your own certificate authority |
| High availability | n/a | Tested: Keycloak with two replicas; Vault with three servers and Transit auto-unseal |
| Adding or changing a schema | Tested | Tested |

## What each test checked

**Registry**
* The services start healthy, and the example script runs: an administrator invites a learner, the learner signs in and reads their own record, the administrator reads and searches, and search leaves out the private fields.
* A new schema is picked up after a restart (Docker Compose) or an upgrade (Helm).
* Tokens are accepted only from the address the Registry trusts.

**Signed credentials and revocation**
* A record created with signing on gets a credential with an `Ed25519Signature2020` proof.
* Verifying the credential, or its id, returns `true`; a tampered copy returns `false`.
* After revoking, verifying by id returns `false`; revoking again is refused. Verifying the whole credential document doesn't see a revocation, as [Revocation and status](/learn/standards-and-interoperability#revocation-and-status) explains.

**Credentials on their own**
* Issuer DID, credential schema, issuing in `ldp_vc`, `jwt_vc_json` and `vc+sd-jwt`, verifying, searching and revoking, as in [Issue credentials from your own system](/credentials/guides/issue-from-your-system).

**Wallets (OID4VC service)**
* The [OID4VC Service API](/credentials/api-reference/oid4vc-service-api) walkthrough, with its Python script standing in for a wallet: discovery, an offer, the token, proof of possession and the credential; a presentation request, response and status; `mso_mdoc` and `vc+sd-jwt`; and the failure cases (a reused code, an unknown schema, an impostor's presentation).
* With the Registry, creating offers and presentation requests needs a token from its Keycloak: no token or a bad one gets 401.
* The public gateway refuses creating offers and presentation requests (403), and serves the wallet-facing paths and the documents credentials link to.

**Production and high availability**
* Docker Compose production on one machine: Vault initialised and unsealed, the services using a limited Vault token, nginx with HTTPS, the routes it lists, and the Registry trusting your own certificate authority.
* Kubernetes: the services reading their secrets from your own Secret; your own certificate authority added to the Registry's truststore (the trial has no HTTPS, so its use is tested on Docker Compose); Keycloak with two replicas, where deleting one pod kept everyone signed in; Vault with three servers, where issuing kept working with the active server deleted, and with Transit auto-unseal a deleted server came back unsealed on its own.

## What wasn't tested

These need things a test machine doesn't have, so they are documented but weren't run end to end:

* **A real wallet app** scanning a QR code: the wallet's side was played by a script (curl, then the walkthrough's Python script), not a wallet app.
* **Public DNS and certificates**: Let's Encrypt, and HTTPS through a Kubernetes ingress controller.
* **Cloud KMS auto-unseal** for Vault (AWS, Google Cloud, Azure); Transit auto-unseal was tested.
* **An external PostgreSQL** (with TLS) and **Redis**: the chart's settings were checked, not run against a real server.
* **Kubernetes across several nodes**: the tests used one node, so the HA pods shared it.
* **amd64 hardware**: the images are built for `linux/amd64`; the tests ran them under emulation on an arm64 machine.

## Known problems found while testing

Some problems are in Sunbird RC itself, not the docs. The docs state them where they apply, and fixes are being prepared for the project:

* The revocation status list doesn't work in Credentials {{version:credentials}}: see [Revocation and status](/learn/standards-and-interoperability#revocation-and-status).
* The Registry's own wallet-offer setting doesn't give holders a usable offer: see [Wallets](/registry/install/docker-compose#wallets-openid4vci-and-openid4vp).
* Credentials issued through OpenID4VCI list the service's internal address in their `@context`: see [Wallet integration](/credentials/wallets/wallet-integration).

**Next:** [Get started](/use/getting-started), or [Requirements](/use/requirements) for sizing. Other reading paths: [Where to start](/learn/where-to-start).
