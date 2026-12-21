---
title: "RFC 0002: Build-Time Tools & Derivation Pipelines"
tags: ["rfc", "architecture", "tools", "derivation-pipeline", "ed-schema", "ed-translator"]
created_at: "2026-12-21"
last_updated_at: "2026-12-21"
status: "accepted"
traceability:
  rfcs:
    - "0001_third_party_api_research_consolidation.md"
  adrs:
    - "../adr/0001_third_party_api_research_consolidation.md"
---

# RFC 0002: Build-Time Tools & Derivation Pipelines

## 1. Context & Problem Statement

`ed-translator` requires deterministic build-time tooling to stage vendor API specs/samples, infer formal JSON Schemas where none exist, compile vendor DTOs via `ed-schema`, and validate translation mappings — without leaking build-time dependencies (`genson`, `ed-schema`, HTTP clients) into the shipped runtime wheel.

## 2. Source-Down Registry (`rules/providers.toml`)

All pipeline logic operates from a declared `<provider>.<endpoint>` registry (`rules/providers.toml`), mapping directly to `ed-schema`'s `SchemaKey`:

* **Formal Spec Sources (`formal_schema` / `openapi_extract`):** **EDDN** (`https://eddn.edcd.io/schemas/<name>/<version>`) and **Spansh** (`https://spansh.co.uk/api/openapi.json`).
* **Sample-Inferred Sources (`sample_infer`):** **Inara**, **EDSM**, and **Frontier CAPI** (captured JSON samples -> `genson` + HITL curation).

## 3. Pipeline Topology (`tools/`)

Following `ed-state-client`'s `tools/` UV-workspace pattern (`INV-BND-01`, `INV-BND-03`, `INV-DET-01`, `INV-TOP-02`):

1. **`tools/ed-api-sync/`:** Stages registered vendor specs/samples into gitignored `.local/data/`. Rejects unregistered/orphan files (`INV-TOP-02`).
2. **`tools/ed-schema-infer/`:** Converts staged JSON samples into draft JSON Schemas (via `genson`) for HITL curation into `schemas/<provider>/<endpoint>.json`.
3. **`tools/ed-dto-compiler/`:** Invokes `ed_schema.create_schema_engine().compile_models()` to emit `src/ed_translator/_generated/dtos/<provider>/` and runs `verify_parity()` in CI `check` mode.
4. **`tools/ed-translation-compiler/`:** Validates curated `rules/mappings/*.toml` against `ed-models` and `_generated/dtos/`, emitting `docs/reference/derived/supported_apis.md`.

## 4. Testing & Validation Boundaries

* **`ed-translator` (Offline `pytest`):** Validates JSON Schema syntax, `ed-schema` `verify_parity()`, `ed-models` <-> DTO round-trips, and recorded golden-sample fixtures (zero live network calls).
* **`ed-connectors` / `ed-integration-smoke` (Live Endpoints):** Owns live HTTP contract tests against real endpoints (e.g., EDDN `/test`, Inara, EDSM, Spansh, CAPI) using `ed-transport`.

## 5. Invariants

* Every `tools/*` package exposes `build`, `check`, and `status` CLIs.
* `src/ed_translator/` never imports `tools/*` (`import-linter` enforced).
* Unregistered source files in `.local/data/` or `schemas/` fail `verify` / CI (`INV-TOP-02`).
* CI runs `<cli> check` 100% offline with zero `.local/data/` dependencies.
