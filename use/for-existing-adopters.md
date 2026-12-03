---
title: "For existing adopters"
description: "What's new, what changed, and how to upgrade an existing Sunbird RC deployment."
---

# For existing adopters

What's new, what changed, and how to upgrade an existing Sunbird RC deployment.

Already running Sunbird RC? This page brings together what you need before moving to a newer release: what's new, what changed, what stays compatible, and how to upgrade.

::: info
**This page is being completed.** Some compatibility details are still being confirmed with the RC team. Rows marked **Being confirmed** are incomplete — check the release notes and ask on [GitHub Discussions](https://github.com/orgs/Sunbird-RC/discussions) before relying on them.
:::

## What's new

**Credentials v2.1.0.1** is a patch for the Credentials services, and runs with Registry v2.1.0. The identity service
creates keys only for DIDs that sign, and credential, status list and schema ids are created without DID documents by
default. If anything resolves those ids, set `RESOLVABLE_CREDENTIAL_IDS` and `RESOLVABLE_SCHEMA_IDS` (see the
[v2.1.0.1 release notes](/credentials/releases/v2.1.0.1)).

**v2.1.0** adds the **OID4VC service**, which lets standards-based wallets receive credentials through OpenID4VCI (pre-authorized code flow) and present them through OpenID4VP (DCQL queries). The service is **opt-in**: it only runs when you enable the `oid4vc` profile, so an existing deployment keeps working as before until you turn it on.

The release also:

* adds support for the W3C Verifiable Credentials Data Model 2.0
* adds status list support in the credentials service, turned off by default (`STATUS_LIST_ENABLED=false`)
* adds EC P-256 (`JsonWebKey2020`) keys in the identity service, used to sign `mso_mdoc` credentials
* fixes known CVEs and updates the runtime and dependencies of every service in the repository

* [Credentials v2.1.0 release notes](/credentials/releases/v2.1.0)
* [Registry v2.1.0 release notes](/registry/releases/v2.1.0)
* [Wallet Integration](/credentials/wallets/wallet-integration) — how the OID4VC service works with wallets

## What changed from v1 to v2

The biggest change between major versions is how the Registry signs credentials. From v2, the Registry can use either the legacy signer (Signature V1) or the Credentials services (Signature V2). You choose with the `signature_provider` setting.

|                      | Signature V1 (v1 and older)                                                     | Signature V2                                                                                                                    |
| -------------------- | ------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| **Signing keys**     | Created manually and placed in a config file before deploying                   | Created by the identity service when an issuer is created; the private key is held in HashiCorp Vault                           |
| **Adding a key**     | Add it to the file manually and redeploy                                        | Keys are created as needed                                                                                                      |
| **Signature suites** | `RsaSignature2018`                                                              | `Ed25519Signature2020`, `Ed25519Signature2018` and `RsaSignature2018` for JSON-LD proofs; from v2.1.0, ES256 with EC P-256 keys (`JsonWebKey2020`) for `jwt_vc_json`, `vc+sd-jwt` and `mso_mdoc`           |
| **Services needed**  | certificate-signer, certificate-api                                             | identity, credential-schema, credentials, Vault                                                                                 |
| **Setting**          | `signature_provider=dev.sunbirdrc.registry.service.impl.SignatureV1ServiceImpl` | `signature_provider=dev.sunbirdrc.registry.service.impl.SignatureV2ServiceImpl`, plus the `did_*` and `signature_v2_*` settings |

For more on each option, see [Signature V1 or V2](/registry/develop/source-code#signature-v1-or-v2).

## Compatibility

| Area                           | What changes                                                                                                                                            | Status          |
| ------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------- |
| **Registry APIs**              | From v2, the list-entity and search APIs are paginated and return a different response structure from v1. Update any client that reads these responses. | Documented      |
| **Registry schemas**           | Schema versioning isn't supported. Adding or removing fields has to be managed outside Sunbird RC.                                                      | Documented      |
| **Keys and DIDs**              | After switching from Signature V1 to V2, new credentials are signed with keys held in Vault and use V2 DIDs.                                            | Documented      |
| **Credentials already issued** | Whether credentials issued under V1 can still be verified after switching to V2.                                                                        | Being confirmed |
| **Data**                       | v2.0.3 to v2.1.0: no registry data migration. The credential-schema and credentials services add database columns through additive migrations, which run automatically when their containers start. Existing credentials keep working and are treated as `ldp_vc`. | Documented      |
| **Credential schemas**         | v2.0.3 to v2.1.0: existing credential schemas need no changes. A schema only needs the new, optional OID4VCI settings if you want to issue it to wallets. | Documented      |
| **Deployment configuration**   | v2.0.3 to v2.1.0: `docker-compose.yml` adds the optional `oid4vc-service` (with its `OID4VC_*` and `OID4VP_*` settings), a `STATUS_LIST_ENABLED` setting for the credentials service (default `false`) and a mount for `nginx/nginx.conf`. `nginx/nginx.conf` adds routes for the OID4VC service. The Registry adds `oid4vc_enabled` (default `false`) and `oid4vc_offer_url`, which are not set in `docker-compose.yml`. | Documented      |

## Upgrade steps (Docker Compose)

::::: steps
::: step
### Read the release notes

Check the release notes for every version between yours and the one you're moving to. See [Previous versions](#previous-versions) below.
:::

::: step
### Back up your data

Back up your databases before upgrading. See [Backup and Restore](/registry/configure/backup-and-restore).
:::

::: step
### Update your compose files

Bring your `docker-compose.yml` and `nginx/nginx.conf` up to the new release. Either check out the release tag in your `sunbird-rc-core` folder (for example `git checkout v2.1.0`), or merge the changes into your own copies of those files if you have customised them. Without the v2.1.0 `docker-compose.yml`, the `oid4vc-service` doesn't exist.

The repository also has a `docker-compose.override.yml` for local development, which swaps in locally built images. Docker Compose loads it automatically unless `COMPOSE_FILE` names the files to use, so for a release deployment set `COMPOSE_FILE` as in the next step.
:::

:::: step
### Update the release version and pins

In your `.env` file, set `RELEASE_VERSION` to the new release tag, for example `{{version:registry}}`.

Some images that go with this release have their own versions: three Registry services have no `{{version:registry}}` image, and the recommended Credentials release is the `{{version:credentials}}` patch. Pin them in a `docker-compose.pins.yml` next to `docker-compose.yml`, replacing the one from your previous release if you have it:

```yaml [docker-compose.pins.yml]
services:
  # Registry services with no {{version:registry}} image
  notification-ms:
    image: ghcr.io/sunbird-rc/sunbird-rc-notification-service:{{version:registry:sunbird-rc-notification-service}}
  id-gen-service:
    image: ghcr.io/sunbird-rc/id-gen-service:{{version:registry:id-gen-service}}
  encryption-service:
    image: ghcr.io/sunbird-rc/encryption-service:{{version:registry:encryption-service}}
  # Credentials {{version:credentials}}
  identity:
    image: ghcr.io/sunbird-rc/sunbird-rc-identity-service:{{version:credentials:sunbird-rc-identity-service}}
  credential-schema:
    image: ghcr.io/sunbird-rc/sunbird-rc-credential-schema:{{version:credentials:sunbird-rc-credential-schema}}
  credential:
    image: ghcr.io/sunbird-rc/sunbird-rc-credentials-service:{{version:credentials:sunbird-rc-credentials-service}}
  oid4vc-service:
    image: ghcr.io/sunbird-rc/sunbird-rc-oid4vc-service:{{version:credentials:sunbird-rc-oid4vc-service}}
```

Make sure your `.env` also has this line, so every `docker compose` command uses both files:

```bash [.env]
COMPOSE_FILE=docker-compose.yml:docker-compose.pins.yml
```

Then pull the new images and restart:

```bash
docker compose pull
docker compose up -d
```

::: info
Credentials `{{version:credentials}}` creates credential, status list and schema ids without DID documents by default; see the [release notes](/credentials/releases/{{version:credentials}}) to keep them resolvable. To stay on Credentials `v2.1.0`, leave out the four Credentials entries.
:::
::::

::: step
### Optional: enable the OID4VC service

```bash
docker compose --profile oid4vc up -d oid4vc-service
```

See [Wallet Integration](/credentials/wallets/wallet-integration) for the settings it needs. For the Registry to create wallet offers when it issues a credential, also set `oid4vc_enabled=true` and `oid4vc_offer_url` on the Registry. `docker-compose.yml` doesn't pass these settings to the Registry, so add them to its environment yourself.
:::

:::: step
### Optional: switch from Signature V1 to V2

From the `sunbird-rc-core` folder, run:

```bash
bash enable-v2.sh
```

This brings up Vault, identity, credential-schema, credentials and claim-ms, and restarts the Registry with signing, DIDs and claims turned on.

::: warning
Switching changes how new credentials are signed and which DIDs they use. Check the impact on credentials you have already issued before switching.
:::
::::
:::::

::: info
**Upgrading a Helm deployment?** Helm upgrade steps are being confirmed and will be added here.
:::

## Previous versions

**Registry**

* [v2.1.0](/registry/releases/v2.1.0)
* [v2.0.3](/registry/releases/v2.0.3)
* [v1.0.0](/registry/releases/v1.0.0)

**Credentials**

* [v2.1.0.1](/credentials/releases/v2.1.0.1)
* [v2.1.0](/credentials/releases/v2.1.0)
* [v2.0.3](/credentials/releases/v2.0.3)
* [v2.0.0](/credentials/releases/v2.0.0)

Notes for older releases not listed here are on [GitHub](https://github.com/Sunbird-RC/sunbird-rc-core/releases).
