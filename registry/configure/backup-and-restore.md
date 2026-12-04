---
title: "Backup and restore"
---

# Backup and restore

The registry stores everything in PostgreSQL. In the [Docker Compose](/registry/install/docker-compose) and [Helm](/registry/install/helm) setups, that one database also holds Keycloak, the Claims service and the Credentials services' schemas (`identity`, `credential_schema`, `credentials`), so back it up as a whole.

If you issue signed credentials, also back up Vault: its storage, and its unseal or recovery keys, kept apart from it. Losing Vault loses the issuers' private keys.

::: warning
Also plan backups for Kafka, Elasticsearch and file storage (MinIO) if you use them.
:::

| Database | What it covers |
| --- | --- |
| [PostgreSQL](/registry/configure/backup-and-restore/postgresql) | SQL dump, file-system-level backup, and continuous archiving with PITR. |
| [Cassandra](/registry/configure/backup-and-restore/cassandra) | Snapshot and incremental backups, plus the two restore methods. Cassandra support is experimental. |

