---
title: "SDD-003: ed-schema-infer Streaming Schema & Value Profiler"
status: "in-progress"
authors: ["@mnaatjes"]
reviewers: ["Systems Engineering Team"]
created_at: "2026-12-21"
last_updated_at: "2026-12-21"
related_adrs:
  - "architecture/adr/0004_ed_schema_infer_architecture.md"
related_rfcs:
  - "architecture/rfcs/0005_ed_schema_infer_architecture.md"
---

# SDD-003: `ed-schema-infer` Streaming Schema & Value Profiler

## 1. Introduction & Skeptic Justification

`tools/ed-schema-infer/` is currently a stub. Without streaming Draft-07 schema inference, path-saturation tracking, descriptive-doc value-profiling gates, HITL review reporting, and progressive CLI feedback, staged snapshots from `ed-api-sync` cannot be promoted into validated JSON Schemas for `ed-dto-compiler`.

## 2. Structural & Dynamic Models

### 2.1 Structural Component Model

```mermaid
flowchart LR
    Snap[".local/data/snapshots/<provider>/"] --> Stream["StreamingReader (orjson)"]
    Providers["rules/providers.yaml"] --> Gate["Mode & Value-Profile Gate"]
    Stream --> Infer["SchemaInferencer (genson Draft-07)"]
    Stream --> Sat["SaturationTracker (rows_since_new_path)"]
    Stream --> Prof["ValueProfiler (gated)"]
    Gate --> Infer
    Gate --> Prof
    Infer --> Val["Draft7Validator.check_schema()"]
    Val --> Out["schemas/<provider>/<endpoint>.json"]
    Prof --> OutProf["data/derived/ed_schema_infer/<provider>_value_profile.json"]
    Sat --> HITL["HITL Review Panel & Summary"]
```

### 2.2 Dynamic Build & HITL Flow

```mermaid
sequenceDiagram
    participant CLI as ed-schema-infer build
    participant UI as RichChecklistUI
    participant Inf as SchemaInferencer
    participant Val as Draft7Validator
    CLI->>UI: start live stage checklist
    CLI->>Inf: stream .json/.jsonl via orjson
    Inf->>Inf: update SchemaBuilder + path saturation + gated value profile
    Inf->>Val: check_schema(emitted_schema)
    Val-->>CLI: valid Draft-07 schema
    CLI->>UI: mark stages complete (dimmed) + print HITL Review Panel
```

## 3. Detailed Design

1. **Streaming Reader & Mode Dispatch (`infer.py`):**
   * Reads `.local/data/snapshots/<provider>/*.json|*.jsonl` using `orjson.loads`.
   * If `acquisition_mode` is `formal_schema` or `openapi_extract`, skips `genson` and validates/copies the formal schema; if `sample_infer`, builds Draft-07 schema via `genson.SchemaBuilder(schema_uri="http://json-schema.org/draft-07/schema#")`.
   * Runs `jsonschema.Draft7Validator.check_schema()` (`INV-SCH-01`) before writing output.
   * Respects curated override files (`INV-DET-06`), never overwriting manual annotations on re-run.
2. **Saturation Tracker (`saturation.py`):**
   * Extracts flattened dot-notation paths for each streamed object.
   * Tracks `rows_since_new_path`; marks `saturated = True` when `rows_since_new_path >= W` (default `W = 200`), or emits a saturation warning if EOF is reached earlier.
3. **Gated Value Profiler (`profiler.py`):**
   * Skips `value_profile.json` emission when `providers.yaml` sets `value_profile: false`, `adapter == "local_html_scrape"`, or `row_count < min_sample_rows` (default `20`).
   * Otherwise records per-path null rates, distinct value counts, and bounded top-K enum examples.
4. **Progressive CLI Checklist & HITL Panel (`cli.py`, `ui.py`):**
   * `rich.live.Live` renders a progressive stage checklist (dimmed `✓` for completed stages, spinner for active stage, `[ ]` for pending stages), falling back to plain log lines when stdout is not a TTY.
   * Prints a **HITL Review Panel** at completion detailing generated schema paths, saturation status, warnings, and exact review/curation instructions prior to `ed-dto-compiler build` (`INV-SCH-02`).

## 4. Phased PR Sequencing & Verification

### Phase 1: Core Inference, Saturation, & Gated Profiling
* Add `genson`, `jsonschema`, `orjson`, `rich` to `tools/ed-schema-infer/pyproject.toml`.
* Implement streaming `SchemaInferencer`, `SaturationTracker`, gated `ValueProfiler`, `ed-schema-infer build`, and `ed-schema-infer check` (`INV-SCH-01`, `INV-DET-06`).
* **Verify:** Unit tests on `galaxy_dump.jsonl` and `inapi_v1.jsonl` fixtures + saturation and descriptive-doc gate assertions.

### Phase 2: Progressive Checklist UI, HITL Panel, & Diataxis Docs
* Implement `RichChecklistUI` (with non-TTY fallback) and post-build HITL Review Panel.
* Update `docs/reference/cli_commands.md` (`ed-schema-infer` CLI) and create `docs/how-to/review_inferred_schemas.md` (HITL touchpoint guide).
* **Verify:** CLI smoke test (TTY + non-TTY capture) and `pytest` full suite pass.
