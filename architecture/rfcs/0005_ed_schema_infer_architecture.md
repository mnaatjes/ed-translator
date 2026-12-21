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

## 4. Saturation, Value-Profiling Gate, HITL Checkpoint, & Prototype Results

### 4.1 Data Dump Saturation Check

Streaming inference must verify that the sampled slice captures all structural object trees and properties before declaring a schema complete:

- **Path Saturation Tracking:** During streaming `SchemaBuilder.add_object()`, track every unique flattened JSON path seen and count `rows_since_new_path` (consecutive records that introduce zero new JSON paths).
- **Early Saturation vs. Exhaustion Warning:** Declare structural saturation when `rows_since_new_path >= W` (default `W = 200`, configurable per provider). If the staged slice hits `max_rows` (or EOF) while `rows_since_new_path < W`, emit a saturation warning in the inference report indicating more sample rows may be needed.

### 4.2 Value-Profiling Gate for Descriptive Docs

Descriptive API documentation sources (such as Inara `local_html_scrape` snapshots) contain field descriptions or synthetic examples rather than production value distributions:

- **Provider Configuration Gate:** Skip `value_profile.json` emission when `providers.yaml` sets `value_profile: false` OR when `adapter == "local_html_scrape"`.
- **Minimum Sample Guard:** Also skip value-profiling when `row_count < min_sample_rows` (default `min_sample_rows = 20`) unless explicitly overridden, preventing misleading enum/frequency profiles from single-record or doc-derived fixtures.

### 4.3 HITL Checkpoint Parameters & Invariants

`ed-schema-infer` stops at a mandatory Human-in-the-Loop (HITL) checkpoint between `ed-schema-infer build` and `ed-dto-compiler build`:

- **Workflow Position:** `ed-api-sync` -> `ed-schema-infer build` -> **HITL Review & Curation** -> `ed-dto-compiler build`.
- **Parameters & Artifacts:** Emits `schemas/<provider>/<endpoint>.json` (Draft-07), `data/derived/ed_schema_infer/<provider>_value_profile.json` (when gated on), and an inference summary report (row count, unique paths, `rows_since_new_path`, saturation status, warnings).
- **Invariants:**
  - `INV-SCH-01`: Every emitted schema must pass `jsonschema.Draft7Validator.check_schema()` before exiting.
  - `INV-SCH-02`: `ed-dto-compiler` only compiles schemas marked reviewed/approved (or cleanly committed after HITL inspection).
  - `INV-DET-06`: Re-running `ed-schema-infer build` never silently overwrites curated override files or manual schema annotations.

### 4.4 Prototype Verification (`scratch/test_schema_infer.py`)

Verified `genson`, `jsonschema` (`Draft7Validator`), and `orjson` via `uv run --with genson --with jsonschema --with orjson python scratch/test_schema_infer.py`:

- **`galaxy_dump.jsonl`:** `rows=10`, `paths=116`, `rows_since_new_path=2`, `draft7_valid=True`, `top_keys=['allegiance', 'bodies', 'bodyCount', 'controllingFaction', 'coords', 'date']`.
- **`inapi_v1.jsonl`:** `rows=91`, `paths=181`, `rows_since_new_path=1`, `draft7_valid=True`, `top_keys=['eventCustomID', 'eventData', 'eventName', 'eventStatus', 'eventTimestamp', 'events']`.

## 5. CLI UX & Documentation Requirements

1. **Progressive Checklist Status Display (`rich`):** `ed-schema-infer build` renders a live terminal stage checklist (`rich.live.Live` / `rich.console.Console` with TTY fallback to plain log lines) showing:
   - Completed stages greyed/dimmed with a checkmark (`[dim green]✓[/] [dim]...[/]`),
   - Active stage highlighted with a spinner (`⠋ ...`),
   - Pending stages queued below (`[ ] ...`).
2. **HITL Terminal Prompt & Instructions:** When `ed-schema-infer build` completes, it prints a structured HITL Review Panel listing generated schema paths, saturation status, any warnings, and exact step-by-step instructions for inspecting/curating schemas before running `ed-dto-compiler build`.
3. **Diataxis Documentation:** The ADR and implementation must include dedicated `docs/` guides (reference + how-to) covering both the `ed-schema-infer` CLI and the HITL review/curation workflow.
