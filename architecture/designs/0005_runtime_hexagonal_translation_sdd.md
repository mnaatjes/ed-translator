---
title: "SDD-005: Runtime Hexagonal Translation Engine & EdTranslator Facade"
status: "in-progress"
authors: ["@mnaatjes"]
reviewers: ["Systems Engineering Team"]
created_at: "2026-12-21"
last_updated_at: "2026-12-21"
related_adrs:
  - "architecture/adr/0006_runtime_hexagonal_translation_architecture.md"
related_rfcs:
  - "architecture/rfcs/0003_runtime_hexagonal_translation_requirements.md"
---

# SDD-005: Runtime Hexagonal Translation Engine & `EdTranslator` Facade

## 1. Introduction & Skeptic Justification

`src/ed_translator/` currently contains only template health-check scaffolding plus compiled `_generated/dtos/`. Without the domain normalizers, provider mappers, driving ports, `TranslateUseCase`, `EdTranslator` facade, and end-user Diátaxis documentation specified in [ADR 0006](../adr/0006_runtime_hexagonal_translation_architecture.md), `ed-connectors` and analysis workers cannot translate between `ed-models` and vendor DTOs.

## 2. Structural & Dynamic Models

### 2.1 Structural Component Model

```mermaid
flowchart LR
    Caller["ed-connectors / Workers"] --> Facade["EdTranslator (adapters/driving/translator.py)"]
    Boot["create_translator() (bootstrap/container.py)"] --> Facade
    Facade --> Ports["TranslateToVendorPort / TranslateFromVendorPort"]
    Ports --> UC["TranslateUseCase (core/use_cases/translate.py)"]
    UC --> Mappers["Provider Mappers (eddn / inara / spansh)"]
    Mappers --> Norm["Pure Normalizers (core/domain/normalizers.py)"]
    Mappers --> DTOs["_generated/dtos/<provider>/"]
    UC --> Err["TranslationError (core/domain/exceptions.py)"]
```

### 2.2 Dynamic Translation Flow

```mermaid
sequenceDiagram
    participant C as Caller
    participant F as EdTranslator
    participant UC as TranslateUseCase
    participant M as ProviderMapper
    participant N as Normalizers
    C->>F: to_vendor(source, provider, endpoint)
    F->>UC: translate_to_vendor(source, provider, endpoint)
    UC->>M: map_outbound(source)
    M->>N: normalize_enum / normalize_coords / normalize_timestamp
    N-->>M: normalized values
    M-->>UC: frozen VendorDto (or raises TranslationError)
    UC-->>F: VendorDto
    F-->>C: VendorDto
```

## 3. Detailed Design

1. **Domain Exceptions (`core/domain/exceptions.py`):**
   * Add `TranslationError(DomainError)` storing `provider: str`, `endpoint: str`, `field: str | None`, and `reason: str`.
2. **Pure Normalizers (`core/domain/normalizers.py`):**
   * Stateless bidirectional helpers: `normalize_star_class()`, `normalize_body_type()`, `normalize_coords()`, `normalize_timestamp()`, and `require_field()`.
3. **Provider Mappers (`core/domain/mappers/`):**
   * `eddn.py`: `eddn.journal` (`EddnJournalMessageDTO`) <-> canonical `JournalEvent` / dict.
   * `inara.py`: `inara.inapi_v1` (`InaraInapi_v1DTO`) <-> canonical `Commander` / event dict.
   * `spansh.py`: `spansh.galaxy_dump` (`SpanshGalaxy_dumpDTO`) and `spansh` REST DTOs (`get_body_id64_response`, `get_system_id64_response`, `post_exobiology_route_response`, etc.) <-> canonical `System` / `Body` / route models.
4. **Ports & Use Case (`core/ports/driving/translator_port.py`, `core/use_cases/translate.py`):**
   * `TranslateToVendorPort`, `TranslateFromVendorPort`, and stateless `TranslateUseCase` dispatching by `(provider, endpoint)` and raising `TranslationError` on unknown targets or invalid payloads.
5. **Driving Facade & Bootstrap (`adapters/driving/translator.py`, `bootstrap/container.py`, `__init__.py`):**
   * `EdTranslator` exposes `to_vendor()`, `from_vendor()`, and `supported_targets()`.
   * `create_translator()` wires `Container` and returns `EdTranslator`.

## 4. Phased Implementation Plan & Verification

### Phase 1: Core Domain, Ports, Use Case, Facade, & Mappers
* Implement `TranslationError`, `normalizers.py`, `eddn`/`inara`/`spansh` mappers, `translator_port.py`, `TranslateUseCase`, `EdTranslator`, and `create_translator()`.
* Add unit and golden-fixture round-trip tests in `tests/unit/test_translator.py`.
* **Verify:** `uv run python scripts/verify.py` (`pre-commit`, `lint-imports` 6+ kept / 0 broken, `mypy src/`, `pytest tests/`).

### Phase 2: End-User Diátaxis Documentation
* Author `docs/tutorials/getting_started_translator.md`, `docs/how-to/translate_spansh_and_eddn.md`, `docs/reference/translator_api.md`, and `docs/explanation/normalization_and_error_model.md`.
* **Verify:** Markdown hygiene + `scripts/verify.py` full pass.
