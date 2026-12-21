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
  * `to_vendor(source: Dataclass | Mapping[str, Any], provider: str, endpoint: str) -> dict[str, Any]`: Translates an `ed-models` / `GameState` dataclass or `Mapping` into a vendor payload.
  * `from_vendor(payload: Dataclass | Mapping[str, Any], provider: str, endpoint: str) -> dict[str, Any]`: Translates a compiled `_generated/dtos/` dataclass or parsed `Mapping` into canonical form.
  * `supported_targets() -> tuple[tuple[str, str], ...]`: Returns sorted `(provider, endpoint)` pairs.
* **Parameter Constraints:** Raw JSON `str`/`bytes` are **not** accepted; parse wire JSON with `orjson.loads()` or `response.json()` before calling `from_vendor()`. Passing unsupported types or unknown `(provider, endpoint)` pairs raises `TranslationError`.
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
