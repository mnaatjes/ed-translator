---
name: review-inferred-schemas
description: Guided workflow for reviewing and curating inferred provider schemas before compiling DTOs in ed-translator.
---

# Review Inferred Schemas

Follow `docs/how-to/review_inferred_schemas.md`:

```bash
uv run ed-schema-infer build --provider spansh --endpoint galaxy_dump
uv run ed-schema-infer check
uv run ed-dto-compile build
```

Run `verify-all` after regenerating DTOs.
