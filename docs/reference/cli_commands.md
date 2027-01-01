---
title: "CLI Commands Reference"
tags: ["reference", "cli", "tools", "ed-translator"]
created_at: "2026-12-21"
last_updated_at: "2027-01-01"
---

# CLI Commands Reference

All build-time pipelines in `tools/` expose formal CLIs operated via `uv run` and support `-V` / `--version` and `--json` (`RFC 0031`):

| CLI | Subcommands | Purpose |
| :--- | :--- | :--- |
| `ed-api-sync` | `pull`, `verify`, `status` | Acquires schemas/samples into `.local/data/snapshots/` (`0o444`, `.json`/`.jsonl`), updates `manifest.json`, and enforces `INV-TOP-02` / `INV-STG-06`. |
| `ed-schema-infer` | `build`, `approve`, `check`, `status` | Infers Draft-07 JSON Schemas into `schemas/`, prompts for HITL approval (`x-ed-curated: true`), and emits gated value profiles (`INV-SCH-01`, `INV-DET-06`). |
| `ed-dto-compile` | `build`, `check`, `status` | Compiles approved `schemas/` into frozen Python DTOs under `src/ed_translator/_generated/dtos/` via `ed-schema` and verifies parity (`INV-SCH-02`, `INV-BND-03`). |
| `ed-translation-compile` | `build`, `check`, `status` | Validates `rules/providers.yaml` via `gate.py` (`ENF-SDD-11`) and generates/drift-checks `docs/reference/derived/source_catalog.md` and `supported_apis.md`. |

## `ed-api-sync` Options & Adapters

* `ed-api-sync pull --provider <provider> --endpoint <endpoint> [--max-rows 1000]`
  * `http_json_schema` / `http_openapi_spec`: Fetches formal `.json` schemas or OpenAPI specs.
  * `http_stream_sample`: Streams up to `--max-rows` from `.json.gz`/`.jsonl` into `.jsonl`.
  * `local_html_scrape`: Parses browser-saved `.html` from `.local/data/raw/<provider>/` into `.jsonl`.
  * `capi_oauth_capture`: Uses `ED_CAPI_TOKEN` or stages sanitized `.json` from `.local/data/raw/<provider>/`.
* `ed-api-sync verify`: Enforces `INV-TOP-02` (registered providers only) and `INV-STG-06` (`.json`/`.jsonl` only in `snapshots/`).
* `ed-api-sync status`: Prints registered provider and endpoint counts from `rules/providers.yaml`.

## `ed-schema-infer` Options & Gates

* `ed-schema-infer build [--provider <provider>] [--endpoint <endpoint>] [--saturation-window 200] [--min-sample-rows 20] [--force] [--non-interactive]`
  * Streams staged `.json`/`.jsonl` snapshots via `orjson` and builds Draft-07 schemas via `genson` (skipping `genson` on `formal_schema` / `openapi_extract`).
  * Tracks path saturation (`rows_since_new_path >= --saturation-window`) and skips value-profiling on `local_html_scrape`, `value_profile: false`, or `< --min-sample-rows`.
  * Validates every schema with `Draft7Validator.check_schema()` (`INV-SCH-01`) and preserves curated schemas marked `"x-ed-curated": true` (`INV-DET-06`).
  * Displays a live progressive checklist (`rich`), prints a **HITL Review Panel**, and interactively prompts (`[y/n/e]`) in a TTY to approve/edit/defer unless `--non-interactive` is set.
* `ed-schema-infer approve --provider <provider> --endpoint <endpoint>`: Validates an inferred schema and stamps `"x-ed-curated": true` (`INV-SCH-02`).
* `ed-schema-infer check`: Meta-validates all schemas under `schemas/` and verifies `rules/providers.yaml` sync.
* `ed-schema-infer status`: Lists staged snapshots available for inference.

## `ed-dto-compile` Options & Gates

* `ed-dto-compile build [--provider <provider>] [--include-uncurated]`
  * Compiles schemas marked `"x-ed-curated": true` (`INV-SCH-02`) into frozen dataclasses under `src/ed_translator/_generated/dtos/<provider>/` using `ed-schema`.
  * Decomposes OpenAPI `components.schemas` into Draft-07 component schemas before compilation.
  * Emits `data/derived/ed_dto_compiler/dto_manifest.json`.
* `ed-dto-compile check [--include-uncurated]`: Verifies AST parity between `schemas/` and `_generated/dtos/` via `ed-schema`.
* `ed-dto-compile status`: Lists provider directories under `schemas/`.

## Common Workflows

```bash
# Stage an endpoint sample or formal schema
uv run ed-api-sync pull --provider eddn --endpoint journal
uv run ed-api-sync pull --provider spansh --endpoint galaxy_dump --max-rows 100

# Verify staging hygiene (INV-TOP-02, INV-STG-06)
uv run ed-api-sync verify

# Infer Draft-07 schemas and gated value profiles (stops for HITL review)
uv run ed-schema-infer build --provider spansh --endpoint galaxy_dump
uv run ed-schema-infer check

# Compile approved schemas into frozen Python DTOs
uv run ed-dto-compile build
uv run ed-dto-compile check

# Regenerate derived catalogs
uv run ed-translation-compile build

# Run all offline CI & architecture gates
uv run python scripts/verify.py
```
