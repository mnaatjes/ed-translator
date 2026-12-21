---
title: "RFC 0003: Runtime Hexagonal Translation Requirements & Roles"
tags: ["rfc", "architecture", "hexagonal", "runtime", "ed-translator", "ed-models"]
created_at: "2026-12-21"
last_updated_at: "2026-12-21"
status: "draft"
---

# RFC 0003: Runtime Hexagonal Translation Requirements & Roles

## 1. Context & Problem Statement

At runtime, `ed-connectors` and downstream applications need a pure, deterministic, zero-I/O library to translate between canonical `ed-models` / `ed-state-client` types and vendor-specific wire DTOs.

## 2. Runtime Layer Roles (`src/ed_translator/`)

1. **`core/domain/`:** Pure bidirectional mapping functions, unit/enum normalizers (e.g., star classes, body types, station services), and `TranslationError` (inheriting `DomainError`). Zero network I/O or framework imports.
2. **`core/ports/driving/`:**
   * `TranslateToVendorPort`: `(source: EdModelOrState, provider: str, endpoint: str) -> VendorDto`
   * `TranslateFromVendorPort`: `(payload: VendorDto, provider: str, endpoint: str) -> EdModel`
3. **`core/use_cases/`:** Stateless translation interactors orchestrating mapping lookup and strict validation.
4. **`_generated/dtos/`:** Build-time compiled vendor dataclasses produced by `tools/ed-dto-compiler/`.
5. **`adapters/driving/` & `bootstrap/`:** Public `EdTranslator` facade (`create_translator()`).

## 3. Consumer Contract

* Callers pass typed `ed-models` / `GameState` or validated vendor DTOs; unmapped required fields raise `TranslationError` loudly.
* `ed-translator` never performs HTTP calls (`ed-transport`) or pre-flight HTTP header validation (`ed-schema`).
