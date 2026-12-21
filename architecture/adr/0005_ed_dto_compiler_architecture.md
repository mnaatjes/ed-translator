---
title: "ADR 0005: ed-dto-compiler & ed-schema Integration, OpenAPI Decomposition, & Zero Wheel Leakage"
status: "Accepted"
tags: ["adr", "architecture", "ed-dto-compiler", "ed-schema", "codegen", "ed-translator", "rfc-0006"]
created_at: "2026-12-21"
last_updated_at: "2026-12-21"
traceability:
  rfcs:
    - "../rfcs/0006_ed_dto_compiler_architecture.md"
  adrs:
    - "0002_build_time_tools_and_derivation_pipelines.md"
    - "0004_ed_schema_infer_architecture.md"
---

# ADR 0005: `ed-dto-compiler` & `ed-schema` Integration, OpenAPI Decomposition, & Zero Wheel Leakage

## 1. Context and Problem Statement

`tools/ed-dto-compiler/` (`ed-dto-compile`) must compile formal and inferred JSON Schemas (`schemas/<provider>/<endpoint>.json`) into frozen Python dataclasses under `src/ed_translator/_generated/dtos/<provider>/`, emit `data/derived/ed_dto_compiler/dto_manifest.json`, and enforce offline parity in CI. Per [RFC 0006](../rfcs/0006_ed_dto_compiler_architecture.md), `ed-translator` must delegate all dataclass generation and AST parity verification to `ed-schema` while keeping `ed-schema` strictly out of the runtime wheel (`INV-BND-03`).

## 2. Decision Drivers

1. **Delegate Codegen & Parity to `ed-schema`:** Use `ed_schema.create_schema_engine()` (`compile_models()` and `verify_parity()`) rather than reimplementing JSON Schema-to-dataclass codegen.
2. **HITL Approval Gate (`INV-SCH-02`):** Only compile schemas that have been reviewed/approved (`"x-ed-curated": true` or explicit `--include-uncurated` override).
3. **OpenAPI Decomposition (`components.schemas` + Inline `paths`):** Decompose composite OpenAPI specs (`schemas/<provider>/openapi.json`) into per-endpoint Draft-07 schemas by extracting both `components.schemas` (or `definitions`) and inline `paths.*.(requestBody|responses).content["application/json"].schema` (required for specs like Spansh that define endpoint schemas inline under `paths`).
4. **Zero Wheel Leakage (`INV-BND-03`):** Keep `ed-schema` scoped to `tools/ed-dto-compiler/pyproject.toml` (never in root `pyproject.toml` runtime dependencies).
5. **Formatting & CI Hygiene:** Run `ruff format` on generated `_generated/dtos/` modules and verify parity via `ed-dto-compile check`.

## 3. Decision Outcome

* **Adopt `ed-schema` (`SchemaEngine`)** in `tools/ed-dto-compiler/` for AST-verified dataclass generation and offline parity checks.
* **Decompose Both Component & Inline OpenAPI Schemas:** `openapi.py` extracts `components.schemas` and inline `paths` `application/json` request/response object schemas into Draft-07 schemas for `ed-schema`, enabling typed DTOs for live REST endpoints (`spansh.openapi`) alongside bulk dump DTOs (`spansh.galaxy_dump`).
* **Enforce `INV-SCH-02` & `INV-BND-03`:** `ed-dto-compile build` gates on `"x-ed-curated": true` by default, and `tests/architecture/test_wheel_isolation.py` verifies `ed-schema` never enters the runtime wheel.
* **Emit `dto_manifest.json`** at `data/derived/ed_dto_compiler/dto_manifest.json` recording compiled providers, endpoints, schema SHA-256 hashes, and generated module paths.

## 4. Validation & Touchpoints

* `tools/ed-dto-compiler/` (`pyproject.toml`, `compiler.py`, `openapi.py`, `cli.py`)
* `src/ed_translator/_generated/dtos/<provider>/`
* `data/derived/ed_dto_compiler/dto_manifest.json`
* `docs/reference/cli_commands.md`
* `tests/architecture/test_wheel_isolation.py` (`INV-BND-03`)
