---
title: "How to Review & Curate Inferred Schemas (HITL Checkpoint)"
tags: ["how-to", "hitl", "ed-schema-infer", "schemas", "ed-translator"]
created_at: "2026-12-21"
last_updated_at: "2026-12-21"
---

# How to Review & Curate Inferred Schemas (HITL Checkpoint)

`ed-schema-infer` stops at a mandatory Human-in-the-Loop (HITL) checkpoint between `ed-schema-infer build` and `ed-dto-compile build` (`INV-SCH-02`).

## 1. Run Schema Inference

Stage a snapshot with `ed-api-sync pull` and run `ed-schema-infer build`:

```bash
uv run ed-schema-infer build --provider spansh --endpoint galaxy_dump
```

Inspect the **HITL Review Panel** printed at the end of the run:

* **Saturated (`yes` / `no`):** Confirms whether `rows_since_new_path >= W` (default `200`). If `no`, pull more rows with `ed-api-sync pull --max-rows ...` or verify nested trees manually.
* **Value Profile:** Shows the path under `data/derived/ed_schema_infer/` or the gate reason if skipped (for example, `local_html_scrape` or `< min_sample_rows`).

## 2. Inspect & Curate the Emitted Schema

Open `schemas/<provider>/<endpoint>.json`:

1. Verify `required` fields — `genson` marks fields present in every sampled row as `required`, which can be overly strict on sparse doc samples.
2. Verify nullable/union types (for example, `["string", "null"]`).
3. Verify nested array item schemas (`items.properties`).

## 3. Lock Curated Edits (`INV-DET-06`)

Protect manual edits from being overwritten by future `ed-schema-infer build` runs using any of these options:

* Answer `y` (approve as-is) or `e` (open `$EDITOR`, re-validate, and lock) at the interactive `ed-schema-infer build` prompt.
* Run `uv run ed-schema-infer approve --provider <provider> --endpoint <endpoint>` after manual edits.
* Or create a sidecar `schemas/<provider>/<endpoint>.override.json`.

When protected (`"x-ed-curated": true` or `.override.json`), re-running `ed-schema-infer build` writes new inference output to `<endpoint>.inferred.json` without modifying your curated schema (unless `--force` is passed).

## 4. Validate & Promote

Run the offline validation gate before compiling DTOs (`INV-SCH-01`, `INV-SCH-02`):

```bash
uv run ed-schema-infer check
uv run ed-dto-compile build
```
