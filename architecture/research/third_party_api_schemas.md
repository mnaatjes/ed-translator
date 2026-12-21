---
title: "Third-Party API Schemas & Payload Reference"
tags: ["research", "schemas", "eddn", "inara", "edsm", "spansh", "capi"]
created_at: "2026-12-21"
last_updated_at: "2026-12-21"
---

# Third-Party API Schemas & Payload Reference

Consolidated schema and payload reference for `ed-translator` (see `ed-transport/architecture/research/third_party_api_transport.md` for HTTP/auth/rate-limit mechanics).

| Provider | Schema Availability | Key Discriminators / Endpoints | Primary `ed-models` Targets |
| :--- | :--- | :--- | :--- |
| **EDDN** | Formal JSON Schemas (`$schemaRef`) | `journal/1`, `commodity/3`, `outfitting/2`, `shipyard/2`, `fssdiscoveryscan/1`, `fssallbodiesfound/1`, `scanbarycentre/1` | `JournalEvent` (`FSDJump`, `Docked`, `Scan`, `FSSDiscoveryScan`) |
| **Spansh** | Formal OpenAPI (`openapi.json`) + JSONL dumps | `/api/route`, `/api/riches/route`, `/api/bodies/search`, `/api/systems/search`, galaxy dumps | `System`, `Body`, `Exobiology` priors |
| **Inara** | Informal JSON (`events[]` batch) | `setCommanderInventory`, `setCommanderShip`, `addCommanderMission`, `getCommanderProfile` | `Loadout`, `Cargo`, `Mission`, `Location` |
| **EDSM** | Informal JSON | `/api-logs-v1/set-logs`, `/api-v1/sphere-systems`, `/api-v1/system`, `/api-system-v1/bodies` | `FSDJump`, `Location`, `Scan` |
| **Frontier CAPI** | Informal JSON | `/profile`, `/market`, `/shipyard`, `/fleetcarrier` | `Commander`, `Ship`, `Market`, `Carrier` |

## Source Lineage

* `ed-telemetry/architecture/research/` (`eddn/`, `frontier_companion_api_capi_specification.md`, `third_party_telemetry_schemas_and_payloads.md`)
* `ed-integration-smoke/architecture/notes/` (`0003`, `0008`, `0011`) and `data/spansh/openapi.json`
* `EDMarketConnector/plugins/` (`eddn.py`, `inara.py`, `edsm.py`, `spansh_core.py`)
