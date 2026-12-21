---
title: "Risk Register: Runtime Hexagonal Translation (RFC 0003)"
tags: ["risk", "boehm-up", "runtime", "ed-translator", "rfc-0003"]
created_at: "2026-12-21"
last_updated_at: "2026-12-21"
traceability:
  rfcs:
    - "../rfcs/0003_runtime_hexagonal_translation_requirements.md"
---

# Risk Register: Runtime Hexagonal Translation

Risk Exposure is scored using Boehm-UP ($RE = P \times I$, where Probability $P \in [0.1, 1.0]$ and Impact $I \in [1, 10]$).

| ID | Risk Description | $P$ | $I$ | $RE$ | Mitigation Strategy |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **RISK-01** | **Vendor-to-`ed-models` Semantic & Enum Drift:** Doc-scraped schemas (Inara) or small dump samples omit rare enum values or nullable fields, causing runtime `TranslationError` on live payloads. | 0.6 | 8 | **4.8** | Gate DTOs via HITL curation (`INV-SCH-02`), enrich enums from `ValueProfiler` outputs, and test mappers against golden live-capture fixtures. |
| **RISK-02** | **Unbounded Memory on Bulk Dump Traversal:** Loading multi-GB `Spansh` dumps into DTO lists during analysis exhausts memory. | 0.5 | 8 | **4.0** | Keep `TranslateFromVendorPort` strictly stateless per single record so callers stream line-by-line via `orjson`. |
| **RISK-03** | **`ed-models` / `ed-state-client` Coupling & Layer Leakage:** Importing transport/schema tools into `core/` breaks hexagonal boundaries or leaks into the runtime wheel (`INV-BND-03`). | 0.3 | 9 | **2.7** | Enforce `.importlinter` contracts, `tests/architecture/test_boundaries.py`, and `test_wheel_isolation.py` in CI (`scripts/verify.py`). |
| **RISK-04** | **Silent Data Loss on Unmapped Fields:** Optional vendor fields or `EDDN` disallowed fields get silently dropped or mis-mapped. | 0.4 | 7 | **2.8** | Raise `TranslationError` loudly for missing required fields and add explicit round-trip / disallowed-field unit tests. |
| **RISK-05** | **Generated DTO Drift:** `schemas/` is updated without regenerating `_generated/dtos/`. | 0.3 | 6 | **1.8** | Enforce `uv run ed-dto-compile check` parity verification in CI before merge. |
