---
title: "ADR 0006: Runtime Hexagonal Translation Architecture, Package Facade, & End-User Documentation"
status: "Accepted"
tags: ["adr", "architecture", "hexagonal", "runtime", "facade", "diataxis", "ed-translator", "rfc-0003"]
created_at: "2026-12-21"
last_updated_at: "2026-12-21"
traceability:
  rfcs:
    - "../rfcs/0003_runtime_hexagonal_translation_requirements.md"
  use_cases:
    - "../use-cases/0001_runtime_translation_use_cases.md"
  risks:
    - "../risk/0001_runtime_translation_risks.md"
  adrs:
    - "0005_ed_dto_compiler_architecture.md"
---

# ADR 0006: Runtime Hexagonal Translation Architecture, Package Facade, & End-User Documentation

## 1. Context and Problem Statement

With build-time schema inference (`ed-schema-infer`) and DTO compilation (`ed-dto-compiler`) complete (`v0.3.0`), `src/ed_translator/` requires a runtime hexagonal architecture to translate bidirectionally between canonical `ed-models` / `GameState` types and compiled `_generated/dtos/` dataclasses. This decision synthesizes [RFC 0003](../rfcs/0003_runtime_hexagonal_translation_requirements.md), [UC-01 through UC-04](../use-cases/0001_runtime_translation_use_cases.md), and [RISK-01 through RISK-05](../risk/0001_runtime_translation_risks.md).

## 2. Decision Drivers

1. **Zero-I/O Hexagonal Isolation (`INV-BND-03`, RISK-03):** `core/` must contain pure mapping and normalization logic with zero network I/O (`ed-transport`) and zero build-tool leakage (`ed-schema`).
2. **Stateless Single-Record Streaming (UC-02, RISK-02):** Inbound and outbound translation must operate on one record at a time with no mutable session state so bulk `Spansh` dump traversals stream safely in constant memory.
3. **Pure Enum & Unit Normalization (UC-03, RISK-01):** Centralize star class, body type, station service, coordinate, and timestamp normalizers in `core/domain/`, backed by curated schemas (`INV-SCH-02`) and `ValueProfiler` empirical distributions.
4. **Fail-Loud Contract Enforcement (UC-04, RISK-04):** Missing required fields, unknown `(provider, endpoint)` pairs, or unmappable values must raise `TranslationError` (inheriting `DomainError`) rather than silently dropping data.

## 3. Package Facade Specification (`EdTranslator`)

Consumers interact exclusively through the driving facade exported from `ed_translator` (`src/ed_translator/__init__.py`) and wired by `bootstrap/container.py`:

* **Factory:** `create_translator() -> EdTranslator`
  * Assembles the stateless mapper registry and driving facade with zero I/O side effects.
* **Facade Class:** `EdTranslator` (`adapters/driving/translator.py`)
  * `to_vendor(source: Any, provider: str, endpoint: str) -> Any`: Translates an `ed-models` instance or `GameState` into a frozen vendor DTO (`_generated/dtos/<provider>/`).
  * `from_vendor(payload: Any, provider: str, endpoint: str) -> Any`: Translates a frozen vendor DTO (or `dict` payload) into a canonical `ed-models` instance.
  * `supported_targets() -> tuple[tuple[str, str], ...]`: Returns all registered `(provider, endpoint)` translation pairs.
* **Behavioral Guarantees:**
  * **Stateless & Thread-Safe:** Every call is pure and deterministic; safe for concurrent workers and streaming loops.
  * **Fail-Loud Errors:** Raises `TranslationError(provider=..., endpoint=..., field=..., reason=...)` on unknown targets, missing required fields, or unmappable enum/unit values.

## 4. Complementary Diátaxis End-User Documentation

Implementation of the runtime facade must be accompanied by end-user Diátaxis documentation under `docs/`:

| Quadrant | Target Path | Purpose |
| :--- | :--- | :--- |
| **Tutorial** | `docs/tutorials/getting_started_translator.md` | Step-by-step walkthrough: `create_translator()`, `to_vendor()`, `from_vendor()`, and catching `TranslationError`. |
| **How-To** | `docs/how-to/translate_spansh_and_eddn.md` | Recipes for `EDDN` journal messages, `Inara` events, and streaming `Spansh` `galaxy_dump` records. |
| **Reference** | `docs/reference/translator_api.md` | Complete API contract for `EdTranslator`, `create_translator()`, `TranslationError`, and supported `(provider, endpoint)` pairs. |
| **Explanation** | `docs/explanation/normalization_and_error_model.md` | Explains pure enum/unit normalization, stateless single-record design, and fail-loud error semantics. |

## 5. Validation & Touchpoints

* `src/ed_translator/core/domain/` (`exceptions.py`, `normalizers.py`)
* `src/ed_translator/core/ports/driving/translator_port.py`
* `src/ed_translator/core/use_cases/translate.py`
* `src/ed_translator/adapters/driving/translator.py` & `src/ed_translator/bootstrap/container.py`
* `tests/` (golden round-trip fixtures, `TranslationError` tests, `.importlinter`, and `test_wheel_isolation.py`)
