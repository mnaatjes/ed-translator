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

## Schema Acquisition URLs & Methods

| Provider | Formal Schema / Spec URL | Acquisition Method |
| :--- | :--- | :--- |
| **EDDN** | `https://eddn.edcd.io/schemas/<name>/<version>` (e.g., `journal/1`, `commodity/3`, `outfitting/3`, `shipyard/2`, `navroute/1`, `fssdiscoveryscan/1`, `fssbodysignals/1`, `fssallbodiesfound/1`, `fsssignaldiscovered/1`, `codexentry/1`, `approachsettlement/1`, `dockinggranted/1`, `dockingdenied/1`, `fcmaterials_journal/1`, `fcmaterials_capi/1`) | Direct HTTP GET of formal JSON Schema files (or `EDCD/EDDN` GitHub `schemas/`). |
| **Spansh** | `https://docs.spansh.co.uk/` (static HTML docs, `200 OK`) + `https://downloads.spansh.co.uk/galaxy_1day.json.gz` | `http_doc_scrape` on `docs.spansh.co.uk` + bounded `http_stream_sample` on JSONL dumps (`/api/openapi.json` is `404`). |
| **Inara** | `https://inara.cz/inara-api/` (docs); endpoint `https://inara.cz/inapi/v1/` | Bot-gated (`503` to `httpx`); use governed manual capture (`.gemini/rules/manual_schema_acquisition.md`) -> `genson` + HITL. |
| **EDSM** | `https://www.edsm.net/en/api-v1` (docs); endpoints `https://www.edsm.net/api-journal-v1/`, `https://www.edsm.net/api-v1/`, `https://www.edsm.net/api-system-v1/` | Cloudflare-gated (`403` to `httpx`); use governed manual capture (`.gemini/rules/manual_schema_acquisition.md`) -> `genson` + HITL. |
| **Frontier CAPI** | `https://companion.orerve.net/` (`/profile`, `/market`, `/shipyard`, `/fleetcarrier`); auth `https://auth.frontierstore.net/` | No formal JSON Schema; capture authenticated JSON snapshots and infer via `genson` + HITL curation. |

## Source Lineage

* `ed-telemetry/architecture/research/` (`eddn/`, `frontier_companion_api_capi_specification.md`, `third_party_telemetry_schemas_and_payloads.md`)
* `ed-integration-smoke/architecture/notes/` (`0003`, `0008`, `0011`) and `data/spansh/openapi.json`
* `EDMarketConnector/plugins/` (`eddn.py`, `inara.py`, `edsm.py`, `spansh_core.py`)
