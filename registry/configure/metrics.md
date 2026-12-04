---
title: "Metrics and events"
---

# Metrics and events {{status:registry-analytics}}

Sunbird RC can emit `ADD`/`UPDATE`/`DELETE`/`READ` events from the registry, in the Sunbird telemetry event format. Enable with `event_enabled=true`, set `event_topic`, and set `event_providerName` to one of the providers below.

Sample event:

```json
{
  "eid": "ADD", "ets": 1678958110872, "ver": "3.1", "mid": "abc-123",
  "actor": { "id": "123", "type": "User" },
  "context": { "channel": "sunbird-rc-core", "env": "dev" },
  "object": { "id": "xyz-123", "type": "Student" },
  "edata": { "...": "entity fields, masked per the schema's privateFields/internalFields config" }
}
```

:::: tabs
== Kafka-based

`event_providerName=dev.sunbirdrc.registry.service.impl.KafkaEventService`

The registry publishes to the configured topic (default `events`); the metrics service consumes it and stores it in ClickHouse. The metrics service's own topic setting, `KAFKA_METRICS_TOPIC`, defaults to `metrics`, so set it to `events` (or set `event_topic` to match). Entity data is masked per the schema's `privateFields`/`internalFields` config.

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

It exposes two APIs: an event-count API (across all tables) and an aggregates API. A cron job computes aggregates and caches them in Redis, served from there. Configure the cron with `CRON_ENABLE`, `SCHEDULE_INTERVAL` (days), `SCHEDULE_TIME` (GMT); see the [Metrics Service settings](/registry/configure/environment-variables#metrics-service).
