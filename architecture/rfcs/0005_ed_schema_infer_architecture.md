---
title: "RFC 0005: ed-schema-infer Streaming Schema & Value Profiler Architecture"
tags: ["rfc", "architecture", "ed-schema-infer", "genson", "json-schema", "ed-translator"]
created_at: "2026-12-21"
last_updated_at: "2026-12-21"
status: "draft"
traceability:
  rfcs:
    - "0002_build_time_tools_and_derivation_pipelines.md"
  adrs:
    - "../adr/0002_build_time_tools_and_derivation_pipelines.md"
---

# RFC 0005: `ed-schema-infer` Streaming Schema & Value Profiler Architecture

## 1. Context & Problem Statement

`tools/ed-schema-infer/` converts staged third-party samples (`.local/data/snapshots/`) into formal JSON Schemas (`schemas/<provider>/<endpoint>.json`) and value/enum frequency profiles (`data/derived/ed_schema_infer/<provider>_value_profile.json`) in a single streaming pass.

## 2. Decision Drivers

1. **Single-Pass Streaming:** Read each staged sample file once to emit both structural JSON Schema (when `acquisition_mode == "sample_infer"`) and value/enum profiles.
2. **Dialect Pinning:** Pin emitted schemas to JSON Schema Draft-07 (`http://json-schema.org/draft-07/schema#`) or 2020-12 and meta-validate every output.
3. **Formal Schema Fast-Path:** Skip `genson` when `acquisition_mode` is `formal_schema` or `openapi_extract`, running only value/enum profiling.

## 3. Recommended Tooling

| Concern | Recommended Tool | Rationale |
| :--- | :--- | :--- |
| **Schema Inference** | `genson` | Streaming incremental `SchemaBuilder.add_object()` over JSONL/JSON records. |
| **Dialect Meta-Validation** | `jsonschema` | Validates emitted schemas against Draft-07 / 2020-12 meta-schemas. |
| **Fast JSON Parsing** | `orjson` | Low-memory, high-throughput streaming parse of staged slices. |
