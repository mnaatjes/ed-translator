---
title: "Getting Started with EdTranslator"
tags: ["tutorial", "ed-translator", "quickstart", "diataxis"]
created_at: "2026-12-21"
last_updated_at: "2026-12-21"
---

# Getting Started with `EdTranslator`

This tutorial walks through instantiating `EdTranslator`, translating payloads outbound and inbound, and handling `TranslationError`.

## 1. Create a Translator Instance

```python
from ed_translator import TranslationError, create_translator

translator = create_translator()
print(translator.supported_targets())
```

`create_translator()` performs zero network or disk I/O and returns a stateless, thread-safe `EdTranslator` facade.

## 2. Translate Outbound (`to_vendor`)

```python
payload = translator.to_vendor(
    {
        "event": "FSDJump",
        "timestamp": "2026-12-21T18:00:00+00:00",
        "StarSystem": "Sol",
        "StarPos": [0, 0, 0],
    },
    provider="eddn",
    endpoint="journal",
)
```

## 3. Translate Inbound (`from_vendor`)

```python
canonical = translator.from_vendor(
    {"message": payload},
    provider="eddn",
    endpoint="journal",
)
```

## 4. Handle `TranslationError`

```python
try:
    translator.to_vendor({"event": "FSDJump"}, "eddn", "journal")
except TranslationError as exc:
    print(f"Failed on {exc.provider}.{exc.endpoint} ({exc.field}): {exc.reason}")
```
