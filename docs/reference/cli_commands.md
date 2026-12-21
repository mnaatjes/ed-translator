---
title: "CLI Commands Reference"
tags: ["reference", "cli", "tools", "ed-translator"]
created_at: "2026-12-21"
last_updated_at: "2026-12-21"
---

# CLI Commands Reference

All build-time pipelines in `tools/` expose formal CLIs operated via `uv run`:

| CLI | Subcommands | Purpose |
| :--- | :--- | :--- |
| `ed-api-sync` | `pull`, `verify`, `status` | Acquires schemas/samples into `.local/data/snapshots/` (`0o444`, `.json`/`.jsonl`), updates `manifest.json`, and enforces `INV-TOP-02` / `INV-STG-06`. |
| `ed-schema-infer` | `check`, `status` | Tracks `sample_infer` endpoints and verifies inferred schema/value-profile sync. |
| `ed-dto-compile` | `check`, `status` | Verifies parity between `schemas/` and compiled `_generated/dtos/` via `ed-schema`. |
| `ed-translation-compile` | `build`, `check`, `status` | Generates and drift-checks `docs/reference/derived/source_catalog.md` and `supported_apis.md`. |

## `ed-api-sync` Options & Adapters

* `ed-api-sync pull --provider <provider> --endpoint <endpoint> [--max-rows 1000]`
  * `http_json_schema` / `http_openapi_spec`: Fetches formal `.json` schemas or OpenAPI specs.
  * `http_stream_sample`: Streams up to `--max-rows` from `.json.gz`/`.jsonl` into `.jsonl`.
  * `local_html_scrape`: Parses browser-saved `.html` from `.local/data/raw/<provider>/` into `.jsonl`.
  * `capi_oauth_capture`: Uses `ED_CAPI_TOKEN` or stages sanitized `.json` from `.local/data/raw/<provider>/`.
* `ed-api-sync verify`: Enforces `INV-TOP-02` (registered providers only) and `INV-STG-06` (`.json`/`.jsonl` only in `snapshots/`).
* `ed-api-sync status`: Prints registered provider and endpoint counts from `rules/providers.yaml`.

## Common Workflows

```bash
# Stage an endpoint sample or formal schema
uv run ed-api-sync pull --provider eddn --endpoint journal
uv run ed-api-sync pull --provider spansh --endpoint galaxy_dump --max-rows 100

# Verify staging hygiene (INV-TOP-02, INV-STG-06)
uv run ed-api-sync verify

# Regenerate derived catalogs
uv run ed-translation-compile build

# Run all offline CI & architecture gates
uv run python scripts/verify.py
```
