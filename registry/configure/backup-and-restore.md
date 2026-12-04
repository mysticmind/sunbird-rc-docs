---
title: "Backup and restore"
---

# Backup and restore

The registry stores everything in PostgreSQL. In the [Docker Compose](/registry/install/docker-compose) and [Helm](/use/kubernetes) setups, that one database also holds Keycloak, the Claims service and the Credentials services' schemas (`identity`, `credential_schema`, `credentials`), so back it up as a whole.

If you issue signed credentials, also back up Vault: its storage, and its unseal or recovery keys, kept apart from it. Losing Vault loses the issuers' private keys.

::: warning
Also plan backups for Kafka, Elasticsearch and file storage (MinIO) if you use them.
:::

This page covers [PostgreSQL](#postgresql) (SQL dump, file-system-level backup, and continuous archiving with PITR) and [Cassandra](#cassandra) (experimental).

## PostgreSQL

Three backup methods, each with different tradeoffs.

| Method                      | Server downtime | Selective restore       | Portable across versions |
| --------------------------- | --------------- | ----------------------- | ------------------------ |
| SQL dump                    | No              | Yes (custom format)     | Yes                      |
| File-system-level           | Yes (full stop) | No (whole cluster only) | No                       |
| Continuous archiving (PITR) | No              | Point-in-time           | No                       |

::::: tabs
== Docker Compose

In the [Docker Compose setup](/registry/install/docker-compose), Postgres runs in the `db` service (database `registry`, user `postgres`, data in the `db-data` volume at `/var/lib/postgresql/data`). A custom-format dump and restore:

```bash
docker compose exec -T db pg_dump -U postgres -Fc registry > registry.dump
docker compose exec -T db pg_restore -U postgres -d registry --clean --if-exists < registry.dump
```

With a managed PostgreSQL (the Helm setup in production), use your provider's backups and point-in-time recovery.

== SQL Dump

To back up, then to restore:

```bash
pg_dump dbname > dumpfile
```

```bash
psql dbname < dumpfile
```

`pg_dump` produces an internally-consistent snapshot and can be restored into the same or a newer PostgreSQL version, on any architecture; it can run against a remote host with read access to the tables being backed up.

For restore, create the target database and ensure the relevant users exist first. `psql` continues past SQL errors by default; set `ON_ERROR_STOP` to change that:

```bash
psql --set ON_ERROR_STOP=on dbname < dumpfile
```

Pipe directly between servers:

```bash
pg_dump -h host1 dbname | psql -h host2 dbname
```

== File System Level

```bash
tar -cf backup.tar /usr/local/pgsql/data
```

::: warning
Limitations versus `pg_dump`: the server must be fully stopped for a usable backup (not just disallowing new connections), and you can't selectively restore individual tables (it's whole-cluster only), and the commit log files (`pg_xact/*`) must travel with the data files.
:::

An alternative is a filesystem-level consistent snapshot (if your filesystem supports it): snapshot the volume, copy the data directory out, release the snapshot. This allows backing up while the server runs, but starting from that backup triggers WAL replay as if the server had crashed, so the WAL files must be included (and a `CHECKPOINT` beforehand shortens recovery). `rsync` is another option: sync while running, then a brief `rsync --checksum` during a short shutdown window minimizes downtime.

File-system backups tend to be larger than `pg_dump` output (which excludes index contents) but can be faster to take.

== Continuous Archiving (PITR)

Combining a file-system backup with archived WAL files (from `pg_wal/`) lets you recover to any point since the base backup: restore the file-system backup, then replay the archived WAL.

Benefits: the base backup doesn't need to be perfectly consistent (WAL replay fixes it), backups can be continuous rather than periodic full dumps, and a warm standby is achievable by continuously streaming WAL to another machine.

::: info
`pg_dump`/`pg_dumpall` can't participate in this scheme: they don't produce file-system-level backups with the metadata WAL replay needs.
:::
:::::

## Cassandra

::: warning Experimental
Cassandra support in the registry is experimental, and as shipped in v2.1.0 it is unlikely to start: it is configured for the JanusGraph `cql` backend, whose driver isn't in the build. Use PostgreSQL unless you build and test Cassandra support yourself. See [What databases can be used for Registry?](/help/faqs#what-databases-can-be-used-for-registry)
:::

SSTables live under the keyspace directory (default `/var/lib/cassandra/data/`), per the path in `cassandra.yaml`.

### Backup

::::: tabs
== Snapshot-based

Via `nodetool snapshot`, which flushes memtables and hard-links SSTables.

All keyspaces, one keyspace (with a name for the snapshot), or one table:

```bash
nodetool snapshot
```

```bash
nodetool snapshot -t 2026.12.04 registry_db
```

```bash
nodetool snapshot --table <table> registry_db
```

Transfer snapshots off-box (S3, GCS, Azure) afterward. `nodetool clearsnapshot` removes them locally.

::: warning
Snapshots don't back up the schema; do that separately.
:::

* *Advantages*: simple, easy to manage.
* *Disadvantages*: daily full-keyspace snapshots don't scale well for large datasets; transfer to cold storage can get expensive.

== Incremental

Set `incremental_backups: true` in `cassandra.yaml`. Cassandra then hard-links newly-flushed SSTables into a backup directory as they're written, on top of the last full snapshot.

* *Advantages*: lower disk usage, lower transfer cost.
* *Disadvantages*: Cassandra doesn't clean these up automatically (you need your own pruning script); produces many small files; can't selectively back up individual column families.
:::::

### Restore

:::: tabs
== nodetool refresh

Loads newly-placed SSTables without a restart.

1. Create the schema if missing
2. Truncate the table if needed
3. Copy the snapshot's SSTable directory into place
4. Run `nodetool refresh`

== sstableloader

Loads a set of SSTables into a running cluster. It works for external data, existing SSTables, or snapshot restores:

```bash
sstableloader -d <ip> /home/data
```

Create the schema and truncate the table first if needed.
::::
