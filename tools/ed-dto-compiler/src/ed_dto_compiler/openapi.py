"""OpenAPI specification decomposition into per-component Draft-07 JSON Schemas."""

from __future__ import annotations

from typing import Any

DRAFT07_URI = "http://json-schema.org/draft-07/schema#"


def is_openapi_spec(doc: dict[str, Any]) -> bool:
    """Return True if `doc` appears to be an OpenAPI 3.x or Swagger 2.0 specification."""
    return isinstance(doc.get("openapi"), str) or isinstance(doc.get("swagger"), str)


def decompose_openapi_schemas(doc: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Extract component schemas from an OpenAPI spec as Draft-07 JSON Schema objects."""
    raw_schemas: dict[str, Any] = {}
    components = doc.get("components")
    if isinstance(components, dict) and isinstance(components.get("schemas"), dict):
        raw_schemas = components["schemas"]
    elif isinstance(doc.get("definitions"), dict):
        raw_schemas = doc["definitions"]

    decomposed: dict[str, dict[str, Any]] = {}
    for name, schema in raw_schemas.items():
        if not isinstance(schema, dict):
            continue
        normalized = dict(schema)
        normalized.setdefault("$schema", DRAFT07_URI)
        normalized.setdefault("title", str(name))
        decomposed[str(name)] = normalized
    return decomposed
