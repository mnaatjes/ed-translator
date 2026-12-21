---
title: "Use-Case Specification: Runtime Bidirectional Translation (RFC 0003)"
tags: ["use-cases", "rup", "runtime", "ed-translator", "rfc-0003"]
created_at: "2026-12-21"
last_updated_at: "2026-12-21"
traceability:
  rfcs:
    - "../rfcs/0003_runtime_hexagonal_translation_requirements.md"
---

# Use-Case Specification: Runtime Bidirectional Translation

Derived from [RFC 0003](../rfcs/0003_runtime_hexagonal_translation_requirements.md).

## Actors

* **`ed-connectors`:** Orchestrates outbound submissions (`EDDN`, `Inara`, `Spansh`) and inbound API queries.
* **Analysis / Harvester Workers:** Stream bulk vendor dumps (for example, `Spansh` `galaxy_dump.jsonl`) into canonical `ed-models`.
* **Application Bootstrap:** Instantiates `EdTranslator` via `create_translator()`.

## UC-01: Outbound Translation (`ed-models` / `GameState` to Vendor DTO)

* **Primary Actor:** `ed-connectors`
* **Preconditions:** Caller holds a typed `ed-models` instance or `GameState` and targets a registered `(provider, endpoint)`.
* **Main Flow:**
  1. Caller invokes `TranslateToVendorPort` via `EdTranslator.to_vendor(source, provider, endpoint)`.
  2. Use case resolves the provider/endpoint mapper and runs pure domain normalizers.
  3. Use case constructs and returns the frozen vendor DTO from `_generated/dtos/<provider>/`.
* **Exception Flow:** Missing required fields, unknown `(provider, endpoint)`, or unmappable enums raise `TranslationError` (inheriting `DomainError`).

## UC-02: Inbound Translation (Vendor DTO / Payload to `ed-models`)

* **Primary Actor:** `ed-connectors` or Analysis / Harvester Workers
* **Preconditions:** Caller holds a vendor DTO (from `_generated/dtos/<provider>/`) or parsed single-record payload.
* **Main Flow:**
  1. Caller invokes `TranslateFromVendorPort` via `EdTranslator.from_vendor(payload, provider, endpoint)`.
  2. Use case normalizes vendor fields, enums, and units into canonical `ed-models` types.
  3. Use case returns a single hydrated `ed-models` object without retaining state across records.
* **Exception Flow:** Malformed payloads or missing required fields raise `TranslationError`.

## UC-03: Pure Enum & Unit Normalization

* **Primary Actor:** `core/use_cases/` (internal)
* **Main Flow:** Pure functions in `core/domain/` bidirectionally normalize star classes, body types, station services, coordinates, and timestamps with zero network I/O or external framework imports.

## UC-04: Fail-Loud Contract Enforcement

* **Primary Actor:** `ed-connectors`
* **Main Flow:** `EdTranslator` never silently drops required fields or performs HTTP calls (`ed-transport`) or pre-flight HTTP header validation (`ed-schema`). Any contract violation raises `TranslationError` with field-level context.
