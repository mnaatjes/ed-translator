---
title: "RFC 0007: Remaining Provider, EDDN Schema, & Typing Coverage Gaps"
tags: ["rfc", "gaps", "eddn", "edsm", "capi", "typing", "ed-translator"]
created_at: "2026-12-21"
last_updated_at: "2026-12-21"
status: "draft"
---

# RFC 0007: Remaining Provider, EDDN Schema, & Typing Coverage Gaps

## 1. Context & Problem Statement

`ed-translator` (`v0.5.0`) implements the full build-time derivation pipeline and runtime `EdTranslator` facade for `eddn.journal`, `inara.inapi_v1`, and `spansh.*`. To reach full EDMC feature parity across the `ed-*` fleet, four scoped gaps remain inside `ed-translator`.

## 2. Identified Gaps

1. **Additional `EDDN` Schemas & Mappers:**
   * Currently only `eddn.journal` is staged, curated, compiled, and mapped.
   * **Missing:** `commodity` (`Market.json`), `outfitting` (`Outfitting.json`), `shipyard` (`Shipyard.json`), `navroute`, `fssdiscoveryscan`, and `fssbodysignals` — each registered in `rules/providers.yaml`, staged via `ed-api-sync`, curated, compiled via `ed-dto-compile`, and wired into `core/domain/mappers/eddn.py`.
2. **`EDSM` (`edsm.api_v1`) Curated Schema & Mapper:**
   * Registered in `rules/providers.yaml` (`local_html_scrape`), but not yet staged, inferred, compiled into `_generated/dtos/edsm/`, or mapped in `core/domain/mappers/`.
3. **`Frontier CAPI` (`capi.profile`, `capi.market`, `capi.shipyard`) Curated Schemas & Mappers:**
   * Registered in `rules/providers.yaml` (`capi_oauth_capture`), pending sanitized OAuth2 snapshot capture, schema inference, DTO compilation, and runtime mappers.
4. **PEP 561 `py.typed` Marker:**
   * Add `src/ed_translator/py.typed` so downstream consumers (`ed-connector`) receive strict `mypy` type checking without `# type: ignore[import-untyped]`.
