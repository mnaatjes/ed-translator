---
title: "How-To: Add a Provider or Data Source to rules/providers.yaml"
tags: ["how-to", "providers", "schemas", "ed-translator"]
created_at: "2026-12-21"
last_updated_at: "2026-12-21"
---

# How-To: Add a Provider or Data Source

## 1. Supported vs. Unsupported Sources

| Supported (`adapter`) | Source Format | Unsupported |
| :--- | :--- | :--- |
| `http_json_schema` | Formal JSON Schema (`.json`) | Proprietary binary formats |
| `http_openapi_spec` | OpenAPI 3.x / Swagger JSON (`openapi.json`) | Unstructured PDFs |
| `http_stream_sample` | `.json`, `.jsonl`, `.json.gz` data dumps | Interactive-only / CAPTCHA-gated portals |
| `http_doc_scrape` | Structured HTML API documentation | — |
| `capi_oauth_capture` | OAuth2-authenticated JSON endpoints | — |

## 2. Add an Entry to `rules/providers.yaml`

1. Under `sources.<provider>.endpoints.<endpoint>`, declare `kind` (`api_endpoint` or `data_dump`), `adapter`, `acquisition_mode` (`formal_schema`, `openapi_extract`, `value_profile`, or `sample_infer`), `url`, and `ed_models_target`.
2. Run `uv run ed-api-sync verify` to validate `rules/providers.yaml` (`INV-TOP-02`).
3. Run `uv run ed-translation-compile build` to regenerate `docs/reference/derived/source_catalog.md` and `supported_apis.md`.
4. Run `uv run python scripts/verify.py` before committing.
