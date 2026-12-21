# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-12-21

### Added

- Scaffolded `ed-translator` from `python-hexagonal-template` (`v0.1.6`) with UP Governance (`architecture/`) and Diátaxis (`docs/`) taxonomy.
- Consolidated third-party API schema and payload research (`EDDN`, `Spansh`, `Inara`, `EDSM`, `Frontier CAPI`) into `architecture/research/third_party_api_schemas.md` ([RFC 0001](architecture/rfcs/0001_third_party_api_research_consolidation.md), [ADR 0001](architecture/adr/0001_third_party_api_research_consolidation.md), `#2`).
- Designed and scaffolded build-time `tools/` UV-workspace pipelines (`ed-api-sync`, `ed-schema-infer`, `ed-dto-compiler`, `ed-translation-compiler`), `rules/providers.yaml`, `.importlinter` `runtime_tools_isolation`, and `INV-BND-03` wheel isolation ([RFC 0002](architecture/rfcs/0002_build_time_tools_and_derivation_pipelines.md), [ADR 0002](architecture/adr/0002_build_time_tools_and_derivation_pipelines.md), [SDD 001](architecture/designs/0001_build_time_tools_and_derivation_pipelines_sdd.md), `#3`).
- Generated `docs/reference/derived/source_catalog.md` and `supported_apis.md`, plus Diátaxis guides (`docs/how-to/add_provider_source.md`, `docs/reference/cli_commands.md`) (`#3`).
