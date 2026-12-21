---
title: "SDD-002: ed-api-sync Acquisition & Staging Controller"
status: "in-progress"
authors: ["@mnaatjes"]
reviewers: ["Systems Engineering Team"]
created_at: "2026-12-21"
last_updated_at: "2026-12-21"
related_adrs:
  - "architecture/adr/0003_ed_api_sync_architecture.md"
related_rfcs:
  - "architecture/rfcs/0004_ed_api_sync_architecture.md"
---

# SDD-002: `ed-api-sync` Acquisition & Staging Controller

## 1. Introduction & Skeptic Justification

`ed-api-sync` is currently a `verify`/`status` stub. Without concrete adapters, bounded streaming, `.local/data/raw/` retention, and `INV-STG-06` format enforcement, `ed-schema-infer` and `ed-dto-compiler` have no staged inputs to process.

## 2. Structural & Dynamic Models

### 2.1 Structural Component Model

```mermaid
flowchart LR
    Providers["rules/providers.yaml"] --> Ctrl["StagingController"]
    Ctrl --> Port["AcquisitionAdapterPort"]
    Port --> HttpSchema["HttpJsonSchemaAdapter"]
    Port --> HttpStream["HttpStreamSampleAdapter"]
    Port --> LocalHtml["LocalHtmlScrapeAdapter"]
    LocalHtml --> Raw[".local/data/raw/<provider>/"]
    Ctrl --> Snap[".local/data/snapshots/<provider>/ (.json / .jsonl)"]
    Ctrl --> Manifest[".local/data/manifest.json"]
```

### 2.2 Dynamic Acquisition Flow

```mermaid
sequenceDiagram
    participant CLI as ed-api-sync pull
    participant Ctrl as StagingController
    participant Adp as AcquisitionAdapter
    participant FS as .local/data/
    CLI->>Ctrl: pull(provider, endpoint, max_rows)
    Ctrl->>Adp: fetch(spec, max_rows)
    Adp-->>Ctrl: StagedPayload (.json / .jsonl)
    Ctrl->>FS: write .tmp -> chmod 0o444 -> atomic rename
    Ctrl->>FS: update manifest.json (sha256, row_count)
```

## 3. Detailed Design

1. **`AcquisitionAdapterPort` (`ports.py`):** Defines `fetch(spec: EndpointSpec, raw_dir: Path, *, max_rows: int) -> StagedPayload`.
2. **Adapters (`adapters.py`):**
   * `HttpJsonSchemaAdapter` (`httpx` + `tenacity`): fetches formal JSON Schemas -> `.json`.
   * `HttpStreamSampleAdapter` (`httpx.stream` + `zlib` + `orjson`): streams `max_rows` records -> `.jsonl`.
   * `LocalHtmlScrapeAdapter` (`beautifulsoup4` + `lxml`): reads raw `.html` from `.local/data/raw/<provider>/` -> `.json` / `.jsonl`.
3. **Staging Controller (`controller.py`):** Enforces `.local/` gitignore check, `0o444` permissions, `.tmp` atomic rename, `INV-TOP-02`, and `INV-STG-06`.

## 4. Phased PR Sequencing & Verification

### Phase 1: Port, Adapters, & `pull` CLI
* Add `httpx`, `tenacity`, `beautifulsoup4`, `lxml`, `orjson` to `tools/ed-api-sync/pyproject.toml`.
* Implement `AcquisitionAdapterPort`, `HttpJsonSchemaAdapter`, `HttpStreamSampleAdapter`, `LocalHtmlScrapeAdapter`, `manifest.json` writer, and `ed-api-sync pull`.
* **Verify:** Unit tests with mocked HTTP/HTML fixtures + `INV-STG-06` test in `tests/architecture/test_staging_invariants.py`.
