---
title: "SDD-001: Build-Time Tools & Derivation Pipelines"
status: "in-progress"
authors: ["@mnaatjes"]
reviewers: ["Systems Engineering Team"]
created_at: "2026-12-21"
last_updated_at: "2026-12-21"
related_adrs:
  - "architecture/adr/0002_build_time_tools_and_derivation_pipelines.md"
related_rfcs:
  - "architecture/rfcs/0002_build_time_tools_and_derivation_pipelines.md"
---

# SDD-001: Build-Time Tools & Derivation Pipelines

## 1. Introduction & Skeptic Justification

`ed-translator` must ingest heterogeneous third-party Elite Dangerous API specs (`EDDN`, `Spansh`) and raw JSON/HTML sources (`Inara`, `EDSM`, `Frontier CAPI`), infer missing JSON Schemas, compile vendor DTOs via `ed-schema`, and generate deterministic value-normalization tables. Ad-hoc scripts cannot enforce `INV-BND-01`/`03` (zero wheel leakage), `INV-TOP-02` (no unregistered staging files), or `INV-DET-01` (offline CI drift checks), justifying four isolated `tools/*` UV-workspace packages.

## 2. Structural & Dynamic Models

### 2.1 Structural Component Model

```mermaid
flowchart TD
    Providers["rules/providers.yaml"] --> Sync["tools/ed-api-sync/"]
    Sync -->|"manifest.json + .local/data/"| Infer["tools/ed-schema-infer/"]
    Infer -->|"schemas/<provider>/*.json"| DtoComp["tools/ed-dto-compiler/ (ed-schema)"]
    Infer -->|"value_profile.json"| TransComp["tools/ed-translation-compiler/"]
    DtoComp -->|"src/ed_translator/_generated/dtos/"| TransComp
    TransComp -->|"source_catalog.md + supported_apis.md"| Docs["docs/reference/derived/"]
```

### 2.2 Dynamic Pipeline Flow

```mermaid
sequenceDiagram
    participant Dev as Developer / CI
    participant Sync as ed-api-sync
    participant Infer as ed-schema-infer
    participant DTO as ed-dto-compiler
    Dev->>Sync: uv run ed-api-sync pull
    Sync-->>Dev: .local/data/snapshots/ + manifest.json
    Dev->>Infer: uv run ed-schema-infer build
    Infer-->>Dev: schemas/ + value_profile.json
    Dev->>DTO: uv run ed-dto-compiler build
    DTO-->>Dev: _generated/dtos/ + dto_manifest.json
    Dev->>DTO: uv run ed-dto-compiler check (CI)
```

## 3. Detailed Design

1. **`rules/providers.yaml`:** Source-down SSoT declaring `[sources.<provider>]`, `endpoints`, `adapter`, `acquisition_mode`, and `ed_models_target`.
2. **`tools/ed-api-sync/`:** `AcquisitionAdapterPort` with `http_json_schema`, `http_openapi_spec`, `http_stream_sample`, `http_doc_scrape`, and `capi_oauth_capture` adapters; enforces `INV-TOP-02`.
3. **`tools/ed-schema-infer/`:** Single-pass streaming over staged samples; skips `genson` when `formal_schema`/`openapi_extract` is set, emitting `schemas/` + `value_profile.json`.
4. **`tools/ed-dto-compiler/`:** Calls `ed_schema.create_schema_engine().compile_models()` and `verify_parity()` in `check` mode.
5. **`tools/ed-translation-compiler/`:** Validates `rules/mappings/*.yaml`, emits `docs/reference/derived/source_catalog.md` and `supported_apis.md`.

## 4. Phased PR Sequencing & Verification

### Phase 1: Workspace Guardrails, `providers.yaml`, & `ed-api-sync`
* Add `rules/providers.yaml`, `.importlinter` `runtime_tools_isolation`, `tests/architecture/test_derivation_invariants.py`, `test_wheel_isolation.py`, and `tools/ed-api-sync/`.
* **Verify:** `uv run python scripts/verify.py` + `uv run ed-api-sync verify`.

### Phase 2: `ed-schema-infer` & `ed-dto-compiler`
* Implement single-pass `ed-schema-infer` and `ed-dto-compiler` (wrapping `ed-schema`).
* **Verify:** `uv run ed-schema-infer check` and `uv run ed-dto-compiler check` pass offline.

### Phase 3: `ed-translation-compiler` & Derived Docs
* Implement `ed-translation-compiler` generating `source_catalog.md` and `supported_apis.md`.
* **Verify:** `uv run python scripts/verify.py` passes all boundary, drift, and unit gates.
