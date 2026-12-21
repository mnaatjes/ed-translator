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
| `ed-api-sync` | `verify`, `status` | Validates `rules/providers.yaml` and `.local/data/` staging hygiene (`INV-TOP-02`). |
| `ed-schema-infer` | `check`, `status` | Tracks `sample_infer` endpoints and verifies inferred schema/value-profile sync. |
| `ed-dto-compile` | `check`, `status` | Verifies parity between `schemas/` and compiled `_generated/dtos/` via `ed-schema`. |
| `ed-translation-compile` | `build`, `check`, `status` | Generates and drift-checks `docs/reference/derived/source_catalog.md` and `supported_apis.md`. |

## Common Workflows

```bash
# Verify staging hygiene
uv run ed-api-sync verify

# Regenerate derived catalogs
uv run ed-translation-compile build

# Run all offline CI & architecture gates
uv run python scripts/verify.py
```
