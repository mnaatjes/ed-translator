---
title: "RFC 0004: ed-api-sync Acquisition & Staging Controller Architecture"
tags: ["rfc", "architecture", "ed-api-sync", "staging", "manifest", "ed-translator"]
created_at: "2026-12-21"
last_updated_at: "2026-12-21"
status: "accepted"
traceability:
  rfcs:
    - "0002_build_time_tools_and_derivation_pipelines.md"
  adrs:
    - "../adr/0002_build_time_tools_and_derivation_pipelines.md"
---

# RFC 0004: `ed-api-sync` Acquisition & Staging Controller Architecture

## 1. Context & Problem Statement

`tools/ed-api-sync/` is the sole build-time acquisition controller for `ed-translator`. It must fetch formal JSON Schemas (`EDDN`), OpenAPI specs (`Spansh`), bounded `.json.gz`/`.jsonl` dump slices (`Spansh`), HTML API documentation (`Inara`, `EDSM`), and OAuth2 snapshots (`Frontier CAPI`), staging them read-only (`0o444`) into `.local/data/snapshots/<provider>/` with full `manifest.json` provenance (`INV-TOP-02`).

---

## 2. Decision Drivers

1. **Adapter Isolation:** Acquisition mechanics must be decoupled behind `AcquisitionAdapterPort` so adding a provider requires zero changes to the staging controller or manifest writer.
2. **Bounded & Safe Staging:** Large dumps (e.g., `galaxy_1day.json.gz`) must be streamed with a strict row/byte cap (`--max-rows`), written atomically via `.tmp`, and locked to `0o444`.
3. **Zero Unregistered Data (`INV-TOP-02`):** Every staged file must map to a declared `<provider>.<endpoint>` in `rules/providers.yaml`.

---

## 3. Recommended Tooling

| Concern | Recommended Tool | Rationale |
| :--- | :--- | :--- |
| **HTTP Client & Streaming** | `httpx` | Sync/async streaming (`client.stream("GET", ...)`), HTTP/2, clean timeout/redirect handling. |
| **Retries & Backoff** | `tenacity` | Declarative exponential backoff on HTTP 429 / 5xx without custom retry loops. |
| **HTML Doc Scraping** | `beautifulsoup4` + `lxml` | Fast, resilient HTML table/endpoint extraction for `Inara` and `EDSM` docs. |
| **Compressed JSONL Streaming** | stdlib `gzip` + `orjson` | Bounded line-by-line streaming of `.json.gz` / `.jsonl` without loading multi-GB files into RAM. |
| **Hashing & Provenance** | stdlib `hashlib` (`sha256`) | Deterministic fingerprinting for `manifest.json` and `INV-DET-03`. |

---

## 4. Adapter & Controller Architecture

1. **`AcquisitionAdapterPort`:** `fetch(endpoint_spec, dest_dir, *, max_rows: int) -> StagedArtifact`
2. **Concrete Adapters:** `HttpJsonSchemaAdapter` (`http_json_schema`), `HttpOpenApiAdapter` (`http_openapi_spec`), `HttpStreamSampleAdapter` (`http_stream_sample`), `HttpDocScrapeAdapter` (`http_doc_scrape`), `LocalHtmlScrapeAdapter` (`local_html_scrape` — parses browser-saved HTML from `.local/data/snapshots/<provider>/` via `beautifulsoup4` + `lxml`), and `CapiOAuthCaptureAdapter` (`capi_oauth_capture`).
3. **Staging Controller:** Reads `rules/providers.yaml`, verifies `.local/` is gitignored, dispatches by `adapter`, writes `.tmp` -> `0o444` -> atomic rename, and updates `.local/data/manifest.json`.

## 5. Prototype Findings (`scratch/probe_acquisition.py`)

Live probing against all 5 target classes revealed:

| Source | Probe Result | Architectural Impact |
| :--- | :--- | :--- |
| **EDDN (`journal-v1.0.json`)** | `200 OK` (`6,437` bytes, Draft-04) | `http_json_schema` works directly via `EDCD/EDDN` GitHub raw URLs. |
| **Spansh (`galaxy_1day.json.gz`)** | `200 OK` (`3` rows sampled incrementally) | `http_stream_sample` (`httpx.stream` + `zlib`) works cleanly with bounded memory. |
| **Spansh (`docs.spansh.co.uk`)** | `200 OK` (`358,160` bytes, static HTML) | `http_doc_scrape` works directly (`/api/openapi.json` is `404`). |
| **Inara (`inara-api-docs`)** | `503` live; saved HTML has `53` tables & `109` JSON `<pre>` blocks | Use `local_html_scrape` (`LocalHtmlScrapeAdapter`) in `providers.yaml` to parse browser-saved HTML offline. |
| **EDSM (`api-v1`)** | `403` (`Just a moment...`) | Cloudflare-gated; `http_doc_scrape` blocked. Use governed manual capture (`.gemini/rules/manual_schema_acquisition.md`). |
