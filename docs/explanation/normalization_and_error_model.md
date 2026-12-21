---
title: "Normalization & Fail-Loud Error Model"
tags: ["explanation", "normalization", "errors", "ed-translator"]
created_at: "2026-12-21"
last_updated_at: "2026-12-21"
---

# Normalization & Fail-Loud Error Model

## Pure Domain Normalizers

All enum, coordinate, and timestamp conversions live in `ed_translator.core.domain.normalizers` as pure functions with zero network or filesystem I/O:

* **Coordinates:** Accepts `[x, y, z]` sequences or `{"x": ..., "y": ..., "z": ...}` mappings and normalizes to `[float, float, float]` (or vendor-specific dict form on outbound `spansh.galaxy_dump`).
* **Timestamps:** Normalizes ISO-8601 strings to UTC `YYYY-MM-DDTHH:MM:SSZ`.
* **Enums:** Normalizes star classes (`normalize_star_class`) and body types (`normalize_body_type`) across vendor casing and aliases.

## Fail-Loud `TranslationError`

`EdTranslator` never silently drops required fields or coerces unknown targets. Any missing required field, invalid coordinate/timestamp, or unsupported `(provider, endpoint)` raises `TranslationError` with `provider`, `endpoint`, and `field` metadata.
