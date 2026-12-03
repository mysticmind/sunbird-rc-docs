---
title: "Developer Guide"
---

# Developer Guide

Building on, configuring, and operating Sunbird RC.

| Guide | What it covers |
| --- | --- |
| [Working with Source Code](/registry/develop/source-code) | Compile and run the registry from `sunbird-rc-core`, and switch feature services on. |
| [Environment Variable Reference](/registry/configure/environment-variables) | Every registry-core and service environment variable, by service. |
| [Configuration Reference](/registry/configure/configuration-files) | Frontend, proxy, audit, notification and view-template config files. |
| [Schema Setup](/registry/schemas/introduction-to-schemas) | Define entities, write schemas, and configure `_osConfig`. |
| [Setup Backend](/registry/develop/backend) | Where the repos, deployment files and schema directory live. |
| [Setup Frontend](/registry/develop/frontend) | Run and configure the Angular registry UI. |
| [Backup and Restore](/registry/configure/backup-and-restore) | PostgreSQL backup methods and restore paths (and Cassandra, which is experimental). |
| [Generic IAM](/registry/identity/identity-providers) | Use any OAuth2-compliant identity layer, not just Keycloak. |
| [Metrics](/registry/configure/metrics) | Emit and aggregate registry events via Kafka or file. |
| [Custom Keycloak Build](/registry/identity/custom-keycloak-build) | Build the Sunbird RC Keycloak image with toggleable NONCE validation. |
| [VC Verification Module](/credentials/wallets/vc-verification-module) | Drop-in QR scanning and VC verification for Angular frontends. |

