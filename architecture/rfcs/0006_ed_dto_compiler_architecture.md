---
title: "RFC 0006: ed-dto-compiler & ed-schema Integration Architecture"
tags: ["rfc", "architecture", "ed-dto-compiler", "ed-schema", "codegen", "ed-translator"]
created_at: "2026-12-21"
last_updated_at: "2026-12-21"
status: "draft"
traceability:
  rfcs:
    - "0002_build_time_tools_and_derivation_pipelines.md"
  adrs:
    - "../adr/0002_build_time_tools_and_derivation_pipelines.md"
---

# RFC 0006: `ed-dto-compiler` & `ed-schema` Integration Architecture

## 1. Context & Problem Statement

`tools/ed-dto-compiler/` (`ed-dto-compile`) orchestrates `ed-schema` at build time to compile formal and inferred JSON Schemas (`schemas/<provider>/<endpoint>.json`) into frozen Python dataclasses under `src/ed_translator/_generated/dtos/<provider>/`, emit `data/derived/ed_dto_compiler/dto_manifest.json`, and enforce offline parity in CI.

## 2. Decision Drivers

1. **Delegate Codegen & Parity to `ed-schema`:** Never reimplement dataclass generation or AST parity checks inside `ed-translator`; call `ed_schema.create_schema_engine()`.
2. **Seed-to-Endpoint Decomposition:** Decompose composite OpenAPI specs (`openapi.json` paths) into per-endpoint `SchemaKey` entries before compilation.
3. **Zero Wheel Leakage (`INV-BND-03`):** `ed-schema` is a dev/tool dependency of `tools/ed-dto-compiler/`, never a runtime dependency of `ed-translator`.

## 3. Recommended Tooling

| Concern | Recommended Tool | Rationale |
| :--- | :--- | :--- |
| **DTO Codegen & Parity** | `ed-schema` (`SchemaEngine`) | `compile_models()` + `verify_parity()` provide AST-verified dataclass generation. |
| **OpenAPI Decomposition** | `openapi-pydantic` / `json` | Extracts per-endpoint component schemas from `openapi.json` into `schemas/<provider>/`. |
| **Formatting** | `ruff format` | Ensures generated `_generated/dtos/` files pass pre-commit and CI formatting gates. |
