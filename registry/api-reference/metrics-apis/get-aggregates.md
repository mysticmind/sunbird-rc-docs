---
title: "Get aggregates"
---

# Get aggregates

<ApiVersion spec="metrics-api" />

Returns, for each entity type, the number of events per operation over the last `SCHEDULE_INTERVAL` days (default `7`). A job recomputes the figures every `SCHEDULE_INTERVAL` days at `SCHEDULE_TIME` (default `00:00`) and keeps them in Redis, so the response can be up to one interval old.

<ApiOperation spec="metrics-api" path="/v1/aggregates" method="get" />
