---
title: "ADR 0003: ed-api-sync Acquisition Adapters, Raw Retention, & Snapshot Format Purity"
status: "Accepted"
tags: ["adr", "architecture", "ed-api-sync", "staging", "invariants", "ed-translator", "rfc-0004"]
created_at: "2026-12-21"
last_updated_at: "2026-12-21"
traceability:
  rfcs:
    - "../rfcs/0004_ed_api_sync_architecture.md"
  adrs:
    - "0002_build_time_tools_and_derivation_pipelines.md"
---

# ADR 0003: `ed-api-sync` Acquisition Adapters, Raw Retention, & Snapshot Format Purity

## 1. Context and Problem Statement

`tools/ed-api-sync/` must acquire formal JSON Schemas (`EDDN`), OpenAPI specs (`Spansh`), bounded `.json.gz`/`.jsonl` dump slices (`Spansh`), browser-saved HTML documentation (`Inara`, `EDSM`), and OAuth2 snapshots (`Frontier CAPI`). Live probing in [RFC 0004](../rfcs/0004_ed_api_sync_architecture.md) confirmed that Inara (`503`) and EDSM (`403`) block automated scraping, requiring offline HTML parsing (`local_html_scrape`), raw capture retention, and strict snapshot format guarantees.

## 2. Decision Drivers

1. **Pluggable Acquisition (`AcquisitionAdapterPort`):** Support `http_json_schema`, `http_openapi_spec`, `http_stream_sample`, `http_doc_scrape`, `local_html_scrape`, and `capi_oauth_capture` behind one port.
2. **Standardized Staged Formats (`INV-STG-06`):** Downstream `ed-schema-infer` and `ed-dto-compiler` must consume only `.json` (single schemas/payloads) and `.jsonl` (multi-record streams) from `.local/data/snapshots/<provider>/`.
3. **Raw Capture Retention:** Retain non-JSON source captures (`.html`, `.json.gz`) in gitignored `.local/data/raw/<provider>/` (`0o444`, SHA-256 tracked) for offline re-parsing.
4. **Raw Data Inventory:** Track every staged raw and normalized artifact in `.local/data/manifest.json` (`INV-TOP-02`).

## 3. Decision Outcome

* **Adopt `AcquisitionAdapterPort` + 6 Adapters** using `httpx`, `tenacity`, `beautifulsoup4` + `lxml`, `gzip`/`zlib`, and `orjson`.
* **Enforce `INV-STG-06` (Staged Snapshot Format Purity):** `.local/data/snapshots/<provider>/` may contain **only** `.json` and `.jsonl` files (`0o444`), verified by `ed-api-sync verify` and `tests/architecture/test_staging_invariants.py`.
* **Isolate Raw Captures:** Store raw `.html` / `.json.gz` files strictly under `.local/data/raw/<provider>/` (`0o444`) and record both raw and normalized artifacts in `.local/data/manifest.json`.

## 4. Validation & Touchpoints

* `tools/ed-api-sync/` (`adapters.py`, `controller.py`, `cli.py`)
* `.local/data/raw/<provider>/`, `.local/data/snapshots/<provider>/`, `.local/data/manifest.json`
* `tests/architecture/test_staging_invariants.py` (`INV-TOP-02`, `INV-STG-06`)
