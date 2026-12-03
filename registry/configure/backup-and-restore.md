---
title: "Backup and Restore"
---

# Backup and Restore

Sunbird RC can connect to a range of data sources, as covered in [the High-Level Architecture page](/registry/architecture/high-level-architecture).

::: warning
Beyond the primary database, also plan backups for Kafka, ElasticSearch, and Filestore if you use them.
:::

| Database | What it covers |
| --- | --- |
| [PostgreSQL](/registry/configure/backup-and-restore/postgresql) | SQL dump, file-system-level backup, and continuous archiving with PITR. |
| [Cassandra](/registry/configure/backup-and-restore/cassandra) | Snapshot and incremental backups, plus the two restore methods. Cassandra support is experimental. |

