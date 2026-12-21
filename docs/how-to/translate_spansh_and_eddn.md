---
title: "How to Translate EDDN, Inara, and Spansh Payloads"
tags: ["how-to", "eddn", "inara", "spansh", "ed-translator"]
created_at: "2026-12-21"
last_updated_at: "2026-12-21"
---

# How to Translate EDDN, Inara, and Spansh Payloads

## Stream `Spansh` `galaxy_dump` Records

`EdTranslator.from_vendor()` is stateless per record, so you can stream multi-GB `.jsonl` dumps line by line without retaining records in memory:

```python
import orjson
from ed_translator import create_translator

translator = create_translator()

with open(".local/data/snapshots/spansh/galaxy_dump.jsonl", "rb") as fh:
    for line in fh:
        raw = orjson.loads(line)
        system = translator.from_vendor(raw, "spansh", "galaxy_dump")
```

## Prepare an `Inara` `inapi_v1` Event

```python
event = translator.to_vendor(
    {
        "eventName": "setCommanderRank",
        "eventTimestamp": "2026-12-21T18:00:00Z",
        "eventData": {"rankName": "combat", "rankValue": 5},
    },
    provider="inara",
    endpoint="inapi_v1",
)
```
