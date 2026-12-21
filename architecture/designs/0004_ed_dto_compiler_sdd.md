---
title: "SDD-004: ed-dto-compiler & ed-schema Orchestration"
status: "in-progress"
authors: ["@mnaatjes"]
reviewers: ["Systems Engineering Team"]
created_at: "2026-12-21"
last_updated_at: "2026-12-21"
related_adrs:
  - "architecture/adr/0005_ed_dto_compiler_architecture.md"
related_rfcs:
  - "architecture/rfcs/0006_ed_dto_compiler_architecture.md"
---

# SDD-004: `ed-dto-compiler` & `ed-schema` Orchestration

## 1. Introduction & Skeptic Justification

`tools/ed-dto-compiler/` is currently a `check`/`status` stub. Without concrete `ed-schema` orchestration, OpenAPI decomposition, `INV-SCH-02` curation gating, and `dto_manifest.json` emission, approved schemas under `schemas/` cannot be compiled into runtime DTOs under `src/ed_translator/_generated/dtos/`.

## 2. Structural & Dynamic Models

### 2.1 Structural Component Model

```mermaid
flowchart LR
    Schemas["schemas/<provider>/<endpoint>.json"] --> Gate["Curation Gate (INV-SCH-02)"]
    Schemas --> OpenAPI["OpenAPIDecomposer (openapi.json)"]
    OpenAPI --> Gate
    Gate --> Engine["ed_schema.create_schema_engine()"]
    Engine --> DTOs["src/ed_translator/_generated/dtos/<provider>/"]
    Engine --> Parity["verify_parity()"]
    Gate --> Manifest["data/derived/ed_dto_compiler/dto_manifest.json"]
```

### 2.2 Dynamic Compilation Flow

```mermaid
sequenceDiagram
    participant CLI as ed-dto-compile build
    participant Comp as DtoCompiler
    participant Eng as ed_schema.SchemaEngine
    participant FS as _generated/dtos/
    CLI->>Comp: compile(provider, endpoint)
    Comp->>Comp: check x-ed-curated (INV-SCH-02)
    Comp->>Eng: compile_models(schemas, output_dir)
    Eng->>FS: emit frozen Python dataclasses
    Comp->>FS: ruff format + write dto_manifest.json
```

## 3. Detailed Design

1. **Curation Gate & Discovery (`compiler.py`):**
   * Scans `schemas/<provider>/<endpoint>.json` (ignoring `.inferred.json` / `.override.json`).
   * Enforces `INV-SCH-02` by requiring `"x-ed-curated": true` unless `--include-uncurated` is passed.
2. **OpenAPI Decomposition (`openapi.py`):**
   * Detects OpenAPI 3.x specs (`"openapi"` key) and extracts `components.schemas` / endpoint response schemas into normalized Draft-07 `SchemaKey` payloads for `ed-schema`.
3. **`ed-schema` Engine Integration (`compiler.py`):**
   * Calls `ed_schema.create_schema_engine()` -> `compile_models()` to generate frozen dataclasses under `src/ed_translator/_generated/dtos/<provider>/`.
   * Runs `ruff format` on generated files and writes `data/derived/ed_dto_compiler/dto_manifest.json`.
   * `ed-dto-compile check` invokes `verify_parity()` to detect drift between `schemas/` and `_generated/dtos/`.

## 4. Phased PR Sequencing & Verification

### Phase 1: `ed-schema` Integration, OpenAPI Decomposition, & `build` CLI
* Add `ed-schema` to `tools/ed-dto-compiler/pyproject.toml` (keeping `INV-BND-03` wheel isolation).
* Implement `compiler.py`, `openapi.py`, `ed-dto-compile build`, `check`, and `status`.
* Update `docs/reference/cli_commands.md`.
* **Verify:** Unit tests with mocked/fixture schemas + `tests/architecture/test_wheel_isolation.py` (`INV-BND-03`) + `scripts/verify.py`.
