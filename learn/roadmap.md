---
title: "Roadmap"
---

# Roadmap

What is released today, and what comes next, for each component (each has its own release line).

## Status labels

{{capability-statuses}}

Each capability's status: [Core capabilities](/learn/core-capabilities#capability-matrix).

## Current

* **Credentials v2.1.0.1**: a patch on v2.1.0 that runs with Registry v2.1.0. See the [release notes](/credentials/releases/v2.1.0.1).
* **Registry v2.1.0**: see the [release notes](/registry/releases/v2.1.0).

## Next

**Merged, not yet released.** On `sunbird-rc-core`'s main branch since v2.1.0.1, in no release yet, and not tested by these docs:

* **Status lists fixed:** allocating an entry no longer fails, so credentials get a revocation status entry; SD-JWT VCs carry `credentialStatus`; the list length is configurable (`STATUS_LIST_LENGTH`).
* **OpenID4VP:** DIF Presentation Exchange (`presentation_definition`) alongside DCQL.
* **Inji Wallet:** compatibility fixes for OpenID4VCI and OpenID4VP.
* **Tests:** test suites for the Credentials services, and a Postman collection for adopters.

**In development:**

* **Authority Service** (Registry + Credentials) {{status:authority-service}}: multi-tenant access control, configuration and record review. Target release to be confirmed. See [Authority Service](/learn/core-capabilities#authority-service).

## Later

Propose and follow items on [GitHub Discussions](https://github.com/orgs/Sunbird-RC/discussions).
