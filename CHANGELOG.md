# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.5.2] - 2026-12-30

## [0.5.2] - 2026-12-30

### Added
- Aligned Agent & LLM context (`GEMINI.md`, `AGENTS.md`, `.agents/skills/verify-all/SKILL.md`, `run-translator-tools`, and `review-inferred-schemas`) per `RFC 0032` (`#12`, `#13`).

## [0.5.1] - 2026-12-30

### Added

- Added `tests/architecture/test_facade_invariants.py` enforcing `FAC-01` (`__version__` in `__all__`, sorted `__all__`) and `FAC-10` (`#11`).

### Removed

- Deleted unused `src/ed_translator/adapters/driving/cli_health.py` stub and `Container.build_cli_health_adapter()` (`FAC-10`, `#11`).

## [0.5.0] - 2026-12-21

### Added

- Added repository-root [AGENTS.md](AGENTS.md) capability manifest documenting the `EdTranslator` runtime facade, build-time CLIs, verification commands, and architectural invariants (`#9`).

## [0.4.0] - 2026-12-21

### Added

- Committed 26 compiled vendor DTOs under `src/ed_translator/_generated/dtos/` (`eddn`, `inara`, `spansh`) and `data/derived/ed_dto_compiler/dto_manifest.json` (`#7`).
- Implemented runtime hexagonal translation engine (`EdTranslator` facade, `create_translator()`, `TranslationError`, pure domain normalizers, `eddn`/`inara`/`spansh` mappers, `TranslateToVendorPort`/`TranslateFromVendorPort`, `ExecuteTranslationUseCase`), unit tests, and end-user Diátaxis documentation ([ADR 0006](architecture/adr/0006_runtime_hexagonal_translation_architecture.md), [SDD 005](architecture/designs/0005_runtime_hexagonal_translation_sdd.md), `#8`).

## [0.3.0] - 2026-12-21

## [0.2.0] - 2026-12-21

### Added

- Implemented `ed-api-sync` (`pull`, `verify`, `status`) with pluggable acquisition adapters (`http_json_schema`, `http_openapi_spec`, `http_stream_sample`, `local_html_scrape`, `capi_oauth_capture`), `.local/data/raw/` retention, and `INV-TOP-02` / `INV-STG-06` staging invariants ([RFC 0004](architecture/rfcs/0004_ed_api_sync_architecture.md), [ADR 0003](architecture/adr/0003_ed_api_sync_architecture.md), [SDD 002](architecture/designs/0002_ed_api_sync_sdd.md), `#4`).
- Implemented `ed-schema-infer` (`build`, `approve`, `check`, `status`) with `orjson` + `genson` Draft-07 streaming inference, path-saturation tracking, descriptive-doc value-profiling gates, `rich` progressive checklist UI, interactive HITL approval (`INV-SCH-01`, `INV-SCH-02`, `INV-DET-06`), and curated schemas for `EDDN`, `Inara`, and `Spansh` ([RFC 0005](architecture/rfcs/0005_ed_schema_infer_architecture.md), [ADR 0004](architecture/adr/0004_ed_schema_infer_architecture.md), [SDD 003](architecture/designs/0003_ed_schema_infer_sdd.md), `#5`).
- Implemented `ed-dto-compiler` (`build`, `check`, `status`) wrapping `ed-schema` (`SchemaEngine`) for AST-verified dataclass generation, `components.schemas` + inline `paths` OpenAPI decomposition, `INV-SCH-02` curation gating, and `dto_manifest.json` emission ([RFC 0006](architecture/rfcs/0006_ed_dto_compiler_architecture.md), [ADR 0005](architecture/adr/0005_ed_dto_compiler_architecture.md), [SDD 004](architecture/designs/0004_ed_dto_compiler_sdd.md), `#6`).

## [0.1.0] - 2026-12-21

### Added

- Scaffolded `ed-translator` from `python-hexagonal-template` (`v0.1.6`) with UP Governance (`architecture/`) and Diátaxis (`docs/`) taxonomy.
- Consolidated third-party API schema and payload research (`EDDN`, `Spansh`, `Inara`, `EDSM`, `Frontier CAPI`) into `architecture/research/third_party_api_schemas.md` ([RFC 0001](architecture/rfcs/0001_third_party_api_research_consolidation.md), [ADR 0001](architecture/adr/0001_third_party_api_research_consolidation.md), `#2`).
- Designed and scaffolded build-time `tools/` UV-workspace pipelines (`ed-api-sync`, `ed-schema-infer`, `ed-dto-compiler`, `ed-translation-compiler`), `rules/providers.yaml`, `.importlinter` `runtime_tools_isolation`, and `INV-BND-03` wheel isolation ([RFC 0002](architecture/rfcs/0002_build_time_tools_and_derivation_pipelines.md), [ADR 0002](architecture/adr/0002_build_time_tools_and_derivation_pipelines.md), [SDD 001](architecture/designs/0001_build_time_tools_and_derivation_pipelines_sdd.md), `#3`).
- Generated `docs/reference/derived/source_catalog.md` and `supported_apis.md`, plus Diátaxis guides (`docs/how-to/add_provider_source.md`, `docs/reference/cli_commands.md`) (`#3`).
