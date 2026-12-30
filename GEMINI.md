# Context & Developer Guide: `ed-translator`

Bidirectional schema translation and normalization between ed-models and third-party Elite Dangerous APIs

## Tooling & Verification Commands

```bash
.venv/bin/ruff check .
.venv/bin/mypy src/ scripts/ tests/
.venv/bin/lint-imports
.venv/bin/pytest
```

## Public Surfaces & Availability

* **Python Interpreter:** `.venv/bin/python` (`Python >=3.13`)
* **Facade (`__all__`):** 4 exports (`EdTranslator, TranslationError, __version__, create_translator`)
* **CLI:** None
* **MCP:** None

## Key Documentation Paths

* `docs/explanation/normalization_and_error_model.md`
* `docs/how-to/add_provider_source.md`
* `docs/how-to/review_inferred_schemas.md`
* `docs/how-to/translate_spansh_and_eddn.md`
* `docs/reference/cli_commands.md`
* `architecture/adr/0002_build_time_tools_and_derivation_pipelines.md`
* `architecture/adr/0003_ed_api_sync_architecture.md`
* `architecture/adr/0004_ed_schema_infer_architecture.md`
* `architecture/adr/0005_ed_dto_compiler_architecture.md`
* `architecture/adr/0006_runtime_hexagonal_translation_architecture.md`
