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

1. **Source-Down SSoT:** `rules/providers.yaml` must be the single declarative starting point for all third-party sources, endpoints, and schemas.
2. **Single-Pass Sampling:** Read each staged sample file once to produce both its JSON Schema and its value/enum profile, avoiding duplicate file scans.
3. **Formal Schema vs. Sample-Inferred Normalization:** The pipeline must explicitly distinguish when a formal JSON Schema already exists versus when structure must be inferred.
4. **Strict Staging & Wheel Isolation:** Unregistered files must fail (`INV-TOP-02`), and `tools/*` must never leak into `src/ed_translator/` (`INV-BND-01`, `INV-BND-03`).
5. **Deterministic Schema Catalog:** Maintain a formal, deterministic catalog of derived source schemas (`data/derived/ed_dto_compiler/dto_manifest.json`) instead of ad-hoc schema discovery.

## 3. Relational Metadata Model (`rules/providers.yaml`)

```yaml
sources:
  <provider>:                                # Provider metadata (name, docs_url)
    endpoints:
      <endpoint>:                            # kind: api_endpoint | data_dump, acquisition_mode, url
        schemas:
          - schema_id: "..."                 # Maps 1-to-1 to ed-schema SchemaKey & manifest.json
            discriminator_field: "..."
            discriminator_value: "..."
            schema_path: "schemas/<provider>/<endpoint>.json"
            ed_models_target: "..."
```

## 4. Decision: How Formal JSON Schemas Change Normalization

* **When a formal JSON Schema exists (`formal_schema` / `openapi_extract`):** `ed-schema-infer` **skips `genson` structural inference** because exact field names and types are already known. Normalization focuses strictly on **value/enum frequency profiling** (e.g., star classes, species names) and **field-to-`ed-models` correspondence**.
* **When no formal JSON Schema exists (`sample_infer`):** `ed-schema-infer` runs a **single streaming pass** over the staged sample slice to emit both the structural JSON Schema (`schemas/<provider>/<endpoint>.json` via `genson`) and the value/enum profile (`data/derived/ed_schema_infer/<provider>_value_profile.json`).

## 5. Validation & Touchpoints

* `rules/providers.yaml` & `tools/ed-api-sync/` (`INV-TOP-02` staging gate)
* `tools/ed-schema-infer/`, `tools/ed-dto-compiler/`, `tools/ed-translation-compiler/`
* `docs/reference/derived/supported_apis.md`

## 6. Directory & Output Topology

```text
ed-translator/
├── rules/
│   ├── providers.yaml                  # Source-down SSoT (provider -> endpoint -> schemas)
│   └── mappings/                       # HITL curated field & enum mappings (*.yaml)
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

## 7. Provenance & Traceability Methodology

1. **Staging Attribution (`.local/data/manifest.json`):** `ed-api-sync` records `snapshot_id`, `provider`, `endpoint`, `origin_uri`, `sha256`, and `pulled_at_utc` for every staged spec or sample slice.
2. **Derived Artifact Envelope (`data/derived/*/*.json`):** Every derived JSON file wraps its `payload` in `schema_version`, `pipeline_name`, `upstream_versions`, `input_fingerprints` (`sha256:` digests of `rules/providers.yaml`, staged snapshots, and `schemas/*.json`), and `source_evidence` attributing each schema to its `provider.endpoint` and `snapshot_id`.
3. **Zero Local Leaks (`INV-DET-03`):** Committed `data/derived/` artifacts strip host-local paths (`origin_uri`, `pulled_at_utc`) while preserving `snapshot_id` and `sha256` digests for full auditability.

## 8. Acquisition Adapters & Execution Routing (`ed-api-sync`)

`rules/providers.yaml` declares `adapter` (routing `ed-api-sync` via `AcquisitionAdapterPort`) and `acquisition_mode` (routing `ed-schema-infer`):

| Provider | `adapter` | `acquisition_mode` | Programmatic Acquisition |
| :--- | :--- | :--- | :--- |
| **EDDN** | `http_json_schema` | `formal_schema` | HTTP GET `https://eddn.edcd.io/schemas/<name>/<version>` directly into `schemas/eddn/`. |
| **Spansh** | `http_openapi_spec` + `http_stream_sample` | `openapi_extract` + `value_profile` | HTTP GET `openapi.json` for schemas + bounded `.jsonl`/`.json.gz` stream for value profiles. |
| **Inara** | `http_doc_scrape` (or `captured_fixture`) | `sample_infer` | Parse `https://inara.cz/inara-api/` HTML docs programmatically (or stage captured JSON). |
| **EDSM** | `http_doc_scrape` (or `captured_fixture`) | `sample_infer` | Parse `https://www.edsm.net/en/api-v1` HTML docs programmatically (or stage captured JSON). |
| **Frontier CAPI** | `captured_fixture` | `sample_infer` | Stage sanitized OAuth2 JSON snapshots from `ed-integration-smoke` / `EDMarketConnector`. |
