---
title: "ADR 0004: ed-schema-infer Streaming Schema Inference, Saturation, Value-Profiling Gate, & HITL Checkpoint"
status: "Accepted"
tags: ["adr", "architecture", "ed-schema-infer", "genson", "json-schema", "hitl", "ed-translator", "rfc-0005"]
created_at: "2026-12-21"
last_updated_at: "2026-12-21"
traceability:
  rfcs:
    - "../rfcs/0005_ed_schema_infer_architecture.md"
  adrs:
    - "0002_build_time_tools_and_derivation_pipelines.md"
    - "0003_ed_api_sync_architecture.md"
---

# ADR 0004: `ed-schema-infer` Streaming Schema Inference, Saturation, Value-Profiling Gate, & HITL Checkpoint

## 1. Context and Problem Statement

`tools/ed-schema-infer/` converts staged third-party snapshots (`.local/data/snapshots/<provider>/*.json|*.jsonl`) into formal Draft-07 JSON Schemas (`schemas/<provider>/<endpoint>.json`) and value/enum frequency profiles (`data/derived/ed_schema_infer/<provider>_value_profile.json`). As established in [RFC 0005](../rfcs/0005_ed_schema_infer_architecture.md), `ed-schema` only *consumes* valid schemas and does not infer them. We need deterministic streaming inference, structural saturation checks, a gate to suppress misleading value profiles on descriptive docs, a mandatory Human-in-the-Loop (HITL) review checkpoint, and clear CLI/Diataxis operator guidance.

## 2. Decision Drivers

1. **Single-Pass Streaming:** Parse each staged `.json`/`.jsonl` file once using `orjson` to emit both structural schema (when `acquisition_mode == "sample_infer"`) and value profiles.
2. **Draft-07 Dialect & Meta-Validation (`INV-SCH-01`):** Pin emitted schemas to `http://json-schema.org/draft-07/schema#` via `genson` and validate every output with `jsonschema.Draft7Validator.check_schema()`.
3. **Structural Saturation Check:** Track unique flattened JSON paths and `rows_since_new_path` to confirm object trees are saturated (`rows_since_new_path >= W`, default `W = 200`), or warn if `max_rows`/EOF is reached early.
4. **Descriptive-Doc Value-Profiling Gate:** Skip `value_profile.json` emission when `providers.yaml` sets `value_profile: false`, `adapter == "local_html_scrape"`, or `row_count < min_sample_rows` (default `20`).
5. **Mandatory HITL Checkpoint (`INV-SCH-02`, `INV-DET-06`):** Halt between `ed-schema-infer build` and `ed-dto-compiler build` for human review/curation, never overwriting curated overrides on re-run.
6. **Progressive CLI UX & Diataxis Docs:** Display a `rich` progressive stage checklist (with non-TTY fallback) and a HITL Review Panel, backed by Diataxis guides in `docs/`.

## 3. Decision Outcome

* **Adopt `genson` + `jsonschema` (`Draft7Validator`) + `orjson`** for streaming schema inference and Draft-07 meta-validation (verified in `scratch/test_schema_infer.py`).
* **Enforce Saturation & Value-Profile Gates** per `providers.yaml` metadata and `row_count` thresholds, surfacing saturation status and warnings in the inference report.
* **Enforce `INV-SCH-01`, `INV-SCH-02`, and `INV-DET-06`** at the HITL boundary before `ed-dto-compiler` consumes schemas.
* **Deliver CLI Progressive Checklist (`rich`) & Diataxis Documentation** covering `ed-schema-infer` CLI commands (`docs/reference/cli_commands.md`) and the HITL review workflow (`docs/how-to/review_inferred_schemas.md`).

## 4. Validation & Touchpoints

* `tools/ed-schema-infer/` (`pyproject.toml`, `infer.py`, `profiler.py`, `cli.py`)
* `schemas/<provider>/<endpoint>.json` and `data/derived/ed_schema_infer/<provider>_value_profile.json`
* `docs/reference/cli_commands.md` and `docs/how-to/review_inferred_schemas.md`
* `tests/` (unit tests for saturation, value-profile gate, `INV-SCH-01`, `INV-DET-06`, and non-TTY checklist output)
