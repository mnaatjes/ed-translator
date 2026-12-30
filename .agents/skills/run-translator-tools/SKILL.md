---
name: run-translator-tools
description: Run internal ed-translator API sync, schema inference, DTO compiler, and translation compiler tools under tools/.
---

# Run Translator Tools

Use the internal `tools/` CLIs to sync upstream schemas, infer models, and compile translators:

## Available Tools

* `ed-api-sync` (`tools/ed-api-sync/src/ed_api_sync/cli.py`)
* `ed-schema-infer` (`tools/ed-schema-infer/src/ed_schema_infer/cli.py`)
* `ed-dto-compile` (`tools/ed-dto-compiler/src/ed_dto_compiler/cli.py`)
* `ed-translation-compile` (`tools/ed-translation-compiler/src/ed_translation_compiler/cli.py`)

## Reference

See `docs/how-to/add_provider_source.md` and `docs/how-to/review_inferred_schemas.md`, then run `verify-all`.
