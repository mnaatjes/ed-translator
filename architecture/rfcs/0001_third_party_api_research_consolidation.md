---
title: "RFC 0001: Consolidation of Third-Party API Research & Endpoint Catalog"
tags: ["rfc", "architecture", "research", "ed-translator", "ed-transport", "edmc"]
created_at: "2026-12-21"
last_updated_at: "2026-12-21"
status: "accepted"
---

# RFC 0001: Consolidation of Third-Party API Research & Endpoint Catalog

## 1. Context & Problem Statement

Research on third-party *Elite Dangerous* APIs is currently scattered across `ed-telemetry/architecture/research/` (`eddn/`, `frontier_companion_api_capi_specification.md`, `third_party_telemetry_schemas_and_payloads.md`), `ed-integration-smoke/architecture/notes/` (`0003`, `0008`, `0011`), and `EDMarketConnector/plugins/` (`eddn.py`, `inara.py`, `edsm.py`, `spansh_core.py`).

## 2. Existing Third-Party Connections (EDMC Baseline)

| Provider | Direction | Primary Use Cases |
| :--- | :--- | :--- |
| **EDDN** | Outbound | Journal, commodity, outfitting, shipyard, and scan schema submissions. |
| **Inara** | Bidirectional | Commander/ship/mission/inventory updates and station/system queries. |
| **EDSM** | Bidirectional | Flight log submissions and system/sphere/body queries. |
| **Spansh** | Inbound / Query | Galaxy dumps, exobiology/neutron/trade route queries (`openapi.json`). |
| **Frontier CAPI** | Inbound | Commander profile, market, shipyard, and fleet carrier snapshots. |

## 3. Consolidation Strategy

1. **Transport & HTTP Mechanics -> `ed-transport`:** Base URLs, rate limits, backoff, and auth/header mechanics live in `ed-transport/architecture/research/`.
2. **Schemas & Field Mappings -> `ed-translator`:** Payload layouts, `SchemaKey` discriminators, and `ed-models` <-> vendor field mappings live in `ed-translator/architecture/research/` and `ed-translator/rules/providers.toml`.
3. **Low-Cognitive-Load Index:** Maintain one concise summary per provider (`docs/reference/derived/supported_apis.md`) rather than sprawling multi-file notes.
