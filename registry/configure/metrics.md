---
title: "Metrics and events"
---

# Metrics and events {{status:registry-analytics}}

The Registry can emit an event for each `ADD`, `UPDATE`, `DELETE` and `READ` of a record (not searches), in the Sunbird telemetry format. Turn it on with `event_enabled=true`; `event_providerName` picks where events go (Kafka by default), and `event_topic` the Kafka topic (default `events`).

Sample event:

```json
{
  "eid": "ADD", "ets": 1678958110872, "ver": "3.1", "mid": "abc-123",
  "actor": { "id": "123", "type": "USER" },
  "object": { "id": "xyz-123", "type": "Student" },
  "edata": { "...": "the record's fields, private and internal ones as the schema's privateFieldConfig and internalFieldConfig say" }
}
```

:::: tabs
== Kafka-based

`event_providerName=dev.sunbirdrc.registry.service.impl.KafkaEventService`

The Registry publishes to `event_topic`; the Metrics service reads it into ClickHouse. The Metrics service's `KAFKA_METRICS_TOPIC` defaults to `metrics`, not `events`: set one to match the other. Private and internal fields are dropped by default, or masked or hashed (`privateFieldConfig`, `internalFieldConfig`; see [Schema configuration](/registry/schemas/schema-configuration)).

== File-based

`event_providerName=dev.sunbirdrc.registry.service.impl.FileEventService`

Events are appended to `metrics_log/metrics.log`, with a 30 MB rolling policy.
::::

## Metrics Service

The Kafka consumer, storing events in ClickHouse. It creates one table per schema type (the entity name, lower-cased) on first use:

```sql
CREATE TABLE IF NOT EXISTS <table_name> (
  operationType String,
  entity        String,
  createdAt     Date,
  id            String
) ENGINE = MergeTree() ORDER BY createdAt
```

It serves two APIs: event counts (across all tables), and weekly aggregates, which a scheduled job computes and keeps in Redis (see [Metrics APIs](/registry/api-reference/metrics-apis)). Configure the cron with `CRON_ENABLE`, `SCHEDULE_INTERVAL` (days), `SCHEDULE_TIME` (GMT); see the [Metrics Service settings](/registry/configure/environment-variables#metrics-service).
