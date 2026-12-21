---
title: "EdTranslator Runtime API Reference"
tags: ["reference", "api", "ed-translator", "diataxis"]
created_at: "2026-12-21"
last_updated_at: "2026-12-21"
---

# `EdTranslator` Runtime API Reference

## Public Exports (`ed_translator`)

* `create_translator() -> EdTranslator`: Wires the stateless translation use case and returns the driving facade.
* `EdTranslator`:
  * `to_vendor(source: Any, provider: str, endpoint: str) -> Any`: Translates canonical `ed-models` / `GameState` / mapping into a vendor payload.
  * `from_vendor(payload: Any, provider: str, endpoint: str) -> Any`: Translates a vendor DTO or payload into canonical form.
  * `supported_targets() -> tuple[tuple[str, str], ...]`: Returns sorted `(provider, endpoint)` pairs.
* `TranslationError(DomainError)`:
  * Attributes: `provider: str`, `endpoint: str`, `field: str | None`, `reason: str`.

## Supported Targets

* `("eddn", "journal")`
* `("inara", "inapi_v1")`
* `("spansh", "galaxy_dump")`
* `("spansh", "get_body_id64_response")`
* `("spansh", "get_system_id64_response")`
* `("spansh", "post_exobiology_route_response")`
* `("spansh", "post_route_response")`
