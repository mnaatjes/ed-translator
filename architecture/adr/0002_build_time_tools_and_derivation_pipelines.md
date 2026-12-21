---
title: "ADR 0002: Build-Time Tools, Source-Down Registry, & Schema-Driven Normalization"
status: "Accepted"
tags: ["adr", "architecture", "tools", "derivation-pipeline", "ed-schema", "ed-translator", "rfc-0002"]
created_at: "2026-12-21"
last_updated_at: "2026-12-21"
traceability:
  rfcs:
    - "../rfcs/0002_build_time_tools_and_derivation_pipelines.md"
  adrs:
    - "0001_third_party_api_research_consolidation.md"
---

# ADR 0002: Build-Time Tools, Source-Down Registry, & Schema-Driven Normalization

## 1. Context and Problem Statement

`ed-translator` must acquire both formal third-party API schemas (`EDDN`, `Spansh`) and raw JSON/JSONL data dumps (`Inara`, `EDSM`, `Frontier CAPI`), infer schemas where missing, compile vendor DTOs via `ed-schema`, and derive value-normalization tables — without leaking build-time tooling into the runtime wheel.

## 2. Decision Drivers

1. **Source-Down SSoT:** `rules/providers.toml` must be the single declarative starting point for all third-party sources, endpoints, and schemas.
2. **Zero Redundant Streaming:** Sample-based schema inference and value/enum profiling must share one streaming pass over staged `.local/data/` slices.
3. **Formal Schema vs. Sample-Inferred Normalization:** The pipeline must explicitly distinguish when a formal JSON Schema already exists versus when structure must be inferred.
4. **Strict Staging & Wheel Isolation:** Unregistered files must fail (`INV-TOP-02`), and `tools/*` must never leak into `src/ed_translator/` (`INV-BND-01`, `INV-BND-03`).

## 3. Relational Metadata Model (`rules/providers.toml`)

```toml
[sources.<provider>]                          # Provider metadata (name, docs_url)
[sources.<provider>.endpoints.<endpoint>]      # kind = "api_endpoint" | "data_dump", acquisition_mode, url
[[sources.<provider>.endpoints.<endpoint>.schemas]] # schema_id, discriminator_field, discriminator_value, schema_path, ed_models_target
```

Each `[[...schemas]]` entry maps 1-to-1 to `ed-schema`'s 4-tuple `SchemaKey` and `manifest.json` provenance.

## 4. Decision: How Formal JSON Schemas Change Normalization

* **When a formal JSON Schema exists (`formal_schema` / `openapi_extract`):** `ed-schema-infer` **skips `genson` structural inference** because exact field names and types are already known. Normalization focuses strictly on **value/enum frequency profiling** (e.g., star classes, species names) and **field-to-`ed-models` correspondence**.
* **When no formal JSON Schema exists (`sample_infer`):** `ed-schema-infer` runs a **single streaming pass** over the staged sample slice to emit both the structural JSON Schema (`schemas/<provider>/<endpoint>.json` via `genson`) and the value/enum profile (`data/derived/ed_schema_infer/<provider>_value_profile.json`).

## 5. Validation & Touchpoints

* `rules/providers.toml` & `tools/ed-api-sync/` (`INV-TOP-02` staging gate)
* `tools/ed-schema-infer/`, `tools/ed-dto-compiler/`, `tools/ed-translation-compiler/`
* `docs/reference/derived/supported_apis.md`

## 6. Directory & Output Topology

```text
ed-translator/
├── rules/
│   ├── providers.toml                  # Source-down SSoT (provider -> endpoint -> schemas)
│   └── mappings/                       # HITL curated field & enum mappings (*.toml)
├── schemas/
│   └── <provider>/<endpoint>.json      # Formal or inferred+curated JSON Schemas
├── tools/                              # Build-time UV workspace packages (never in wheel)
│   ├── ed-api-sync/                    # Stage schemas & bounded .json/.json.gz slices
│   ├── ed-schema-infer/                # Single-pass genson schema + value/enum profiler
│   ├── ed-dto-compiler/                # Calls ed-schema compile_models() & verify_parity()
│   └── ed-translation-compiler/        # Compiles mapping tables & supported_apis.md
├── data/derived/                       # Canonical Tier-2 JSON (provenance-enveloped)
│   ├── ed_schema_infer/<provider>_value_profile.json
│   └── ed_dto_compiler/dto_manifest.json
├── docs/reference/derived/
│   └── supported_apis.md               # Generated API & endpoint catalog
├── src/ed_translator/_generated/dtos/
│   └── <provider>/                     # Compiled vendor dataclasses (shipped in wheel)
└── .local/data/                        # Gitignored staging snapshots (0o444 + manifest.json)
```
