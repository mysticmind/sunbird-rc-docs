---
title: "Backup and Restore"
---

# Backup and Restore

Sunbird RC can connect to a range of data sources, as covered in [the High-Level Architecture page](/registry/architecture/high-level-architecture).

::: warning
Beyond the primary database, also plan backups for Kafka, ElasticSearch, and Filestore if you use them.
:::

|  |  |  |
| --- | --- | --- |
| **PostgreSQL** | SQL dump, file-system-level backup, and continuous archiving with PITR. | [Broken link](broken://pages/pNVtxcZ6eK1ynS7NtCxl) |
| **Cassandra** | Snapshot and incremental backups, plus the two restore methods. | [Broken link](broken://pages/oYUi2uPVJrcBn6onLvOd) |

