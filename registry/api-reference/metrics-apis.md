---
title: "Metrics APIs"
---

# Metrics APIs

The Metrics service counts the events the Registry emits (for example records added, read and deleted) and exposes two data APIs. It also has a `GET /health` endpoint, which returns `{"status": "UP"}`. The service listens on port `8070` by default. See [Metrics](/registry/configure/metrics) to set it up.

- [Get count](/registry/api-reference/metrics-apis/get-count)
- [Get aggregates](/registry/api-reference/metrics-apis/get-aggregates)
