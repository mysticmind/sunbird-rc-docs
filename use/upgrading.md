---
title: "Upgrading"
description: "What changed, what stays compatible, and how to upgrade an existing Sunbird RC deployment."
---

# Upgrading

What changed, what stays compatible, and how to upgrade an existing Sunbird RC deployment.

Already running Sunbird RC? This page brings together what you need before moving to a newer release: what changed, what stays compatible, and how to upgrade.

::: info
**One detail is still being confirmed:** whether credentials issued under Signature V1 can still be verified after switching to V2 (marked **Being confirmed** below). Check the release notes and ask on [GitHub Discussions](https://github.com/orgs/Sunbird-RC/discussions) before relying on it.
:::

## Before you upgrade

[What's new](/use/releases) summarises each release. Two changes in the current releases affect an upgrade:

* **Credentials v2.1.0.1** creates credential, status list and schema ids without DID documents by default. If
  anything resolves those ids, set `RESOLVABLE_CREDENTIAL_IDS` and `RESOLVABLE_SCHEMA_IDS` (see the
  [v2.1.0.1 release notes](/credentials/releases/v2.1.0.1)).
* **v2.1.0** adds the OID4VC service. It is **opt-in**: it only runs when you enable the `oid4vc` profile, so an
  existing deployment keeps working as before until you turn it on (see
  [Enable the OID4VC service](#optional-enable-the-oid4vc-service) below).

## What changed from v1 to v2

The biggest change between major versions is how the Registry signs credentials. From v2, the Registry can use either the legacy signer (Signature V1) or the Credentials services (Signature V2). You choose with the `signature_provider` setting.

|                      | Signature V1 (legacy; registry default)                                         | Signature V2                                                                                                                    |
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
:::: step
### Read the release notes

Check the release notes for every version between yours and the one you're moving to. See [Previous versions](#previous-versions) below.
::::

:::: step
### Back up your data

Back up your databases before upgrading. See [Backup and Restore](/registry/configure/backup-and-restore).
::::

:::: step
### Get the new release's compose file

The [Docker Compose setup](/registry/install/docker-compose)'s `docker-compose.yml` has the image of every service at the version that goes with Registry {{version:registry}} and Credentials {{version:credentials}}, so there is nothing to pin. In the folder you cloned, pull the new release's files and see what changed:

```bash
git pull
git diff 'HEAD@{1}' -- docker-compose.yml .env.example
```

Git keeps your `.env` and certificates. If you changed `docker-compose.yml` yourself, commit your change before pulling (or, better, keep it in a `docker-compose.override.yml`, which Compose reads on top). Add any new settings from [`.env.example`]({{repo-url}}/deploy/compose/registry/.env.example) to your `.env`. If you run the full `sunbird-rc-core` file instead, see [what this setup leaves out](/registry/install/docker-compose#not-included).

Then pull the new images and restart:

```bash
docker compose pull
docker compose up -d --wait
```

::: info
Credentials `{{version:credentials}}` creates credential, status list and schema ids without DID documents by default; see the [release notes](/credentials/releases/{{version:credentials}}) to keep them resolvable.
:::
::::

:::: step
### Optional: enable the OID4VC service

```bash
docker compose --profile credentials --profile oid4vc up -d --wait
```

See [Wallet integration](/credentials/wallets/wallet-integration) for the settings it needs. The Registry's own wallet-offer hook (`OID4VC_ENABLED=true`) doesn't give holders a usable offer in v2.1.0: see [Wallets](/registry/install/docker-compose#wallets-openid4vci-and-openid4vp).
::::

:::: step
### Optional: switch from Signature V1 to V2

Set `DID_ENABLED=true` and `SIGNATURE_ENABLED=true` in `.env`, then start the Credentials services:

```bash
docker compose --profile credentials up -d --wait
```

This brings up Vault and the Credentials services, and restarts the Registry with signing and DIDs on. See [Signed credentials](/registry/install/docker-compose#signed-credentials-signature-v2).

::: warning
Switching changes how new credentials are signed and which DIDs they use. Check the impact on credentials you have already issued before switching.
:::
::::
:::::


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
