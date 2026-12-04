---
title: "Metrics APIs"
description: "The Metrics service's count and aggregates APIs."
---

# Metrics APIs

<ApiVersion spec="metrics-api" />

The Metrics service counts the events the Registry emits (for example records added, read and deleted) and exposes two data APIs. It also has a `GET /health` endpoint, which returns `{"status": "UP"}`. The service listens on port `8070` by default. See [Metrics](/registry/configure/metrics) to set it up.

## Get count

Returns, for each entity type, the number of events recorded per operation since the Metrics service started collecting.

<ApiOperation spec="metrics-api" path="/v1/metrics" method="get" />

## Get aggregates

Returns, for each entity type, the number of events per operation over the last `SCHEDULE_INTERVAL` days (default `7`). A job recomputes the figures every `SCHEDULE_INTERVAL` days at `SCHEDULE_TIME` (default `00:00`) and keeps them in Redis, so the response can be up to one interval old.

<ApiOperation spec="metrics-api" path="/v1/aggregates" method="get" />
