---
title: "Roadmap"
---

# Roadmap

What is released today, and what comes next, for each component (each has its own release line).

## Status labels

{{capability-statuses}}

Each capability's status: [Core capabilities](/learn/core-capabilities#capability-matrix).

## Current

* **v2.1.0** (Registry and Credentials): see the [Registry](/registry/releases/v2.1.0) and [Credentials](/credentials/releases/v2.1.0) release notes.

## Next

**v2.2.0, in development.** On `sunbird-rc-core`'s `v2.1.1` branch, not released yet, and not tested by these docs:

* **Status lists fixed:** allocating an entry no longer fails, so credentials get a revocation status entry; SD-JWT VCs carry `credentialStatus`; the list length is configurable (`STATUS_LIST_LENGTH`).
* **OpenID4VP:** DIF Presentation Exchange (`presentation_definition`) alongside DCQL.
* **Inji Wallet:** compatibility fixes for OpenID4VCI and OpenID4VP.
* **Tests:** test suites for the Credentials services, and a Postman collection for adopters.
* **Keys only for DIDs that sign:** credential, status list and schema ids get no DID document or key pair by default (`RESOLVABLE_CREDENTIAL_IDS` and `RESOLVABLE_SCHEMA_IDS` keep them resolvable), and `POST /did/generate` takes `withKey`.

**In development:**

* **Authority Service** (Registry + Credentials) {{status:authority-service}}: multi-tenant access control, configuration and record review. Target release to be confirmed. See [Authority Service](/learn/core-capabilities#authority-service).

## Later

Propose and follow items on [GitHub Discussions](https://github.com/orgs/Sunbird-RC/discussions).
