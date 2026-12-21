"""OpenAPI specification decomposition into per-component Draft-07 JSON Schemas."""

from __future__ import annotations

import re
from typing import Any

DRAFT07_URI = "http://json-schema.org/draft-07/schema#"
HTTP_METHODS = ("get", "post", "put", "patch", "delete")


def is_openapi_spec(doc: dict[str, Any]) -> bool:
    """Return True if `doc` appears to be an OpenAPI 3.x or Swagger 2.0 specification."""
    return isinstance(doc.get("openapi"), str) or isinstance(doc.get("swagger"), str)


def _sanitize_name(raw: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "_", raw).strip("_")
    return cleaned or "endpoint"


def _normalize_object_schema(name: str, schema: dict[str, Any]) -> dict[str, Any] | None:
    if schema.get("type") == "array" and isinstance(schema.get("items"), dict):
        schema = schema["items"]
    if schema.get("type") != "object" and "properties" not in schema:
        return None
    normalized = dict(schema)
    normalized.setdefault("$schema", DRAFT07_URI)
    normalized.setdefault("title", name)
    return normalized


def _resolve_response_obj(doc: dict[str, Any], resp: Any) -> dict[str, Any] | None:
    if not isinstance(resp, dict):
        return None
    ref = resp.get("$ref")
    if isinstance(ref, str) and ref.startswith("#/components/responses/"):
        key = ref.rsplit("/", 1)[-1]
        target = doc.get("components", {}).get("responses", {}).get(key)
        return target if isinstance(target, dict) else None
    return resp


def decompose_openapi_schemas(doc: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Extract `components.schemas` and inline `paths` schemas as Draft-07 objects."""
    decomposed: dict[str, dict[str, Any]] = {}

    raw_schemas: dict[str, Any] = {}
    components = doc.get("components")
    if isinstance(components, dict) and isinstance(components.get("schemas"), dict):
        raw_schemas = components["schemas"]
    elif isinstance(doc.get("definitions"), dict):
        raw_schemas = doc["definitions"]

    for name, schema in raw_schemas.items():
        if isinstance(schema, dict):
            normalized = dict(schema)
            normalized.setdefault("$schema", DRAFT07_URI)
            normalized.setdefault("title", str(name))
            decomposed[str(name)] = normalized

    paths = doc.get("paths")
    if not isinstance(paths, dict):
        return decomposed

    for route, path_item in paths.items():
        if not isinstance(path_item, dict):
            continue
        for method in HTTP_METHODS:
            op = path_item.get(method)
            if not isinstance(op, dict):
                continue
            base = _sanitize_name(op.get("operationId") or f"{method}_{route}")

            req_body = op.get("requestBody")
            if isinstance(req_body, dict):
                req_schema = req_body.get("content", {}).get("application/json", {}).get("schema")
                if isinstance(req_schema, dict):
                    norm = _normalize_object_schema(f"{base}_request", req_schema)
                    if norm is not None:
                        decomposed.setdefault(f"{base}_request", norm)

            responses = op.get("responses")
            if isinstance(responses, dict):
                for status_code, raw_resp in responses.items():
                    if not str(status_code).startswith("2"):
                        continue
                    resp = _resolve_response_obj(doc, raw_resp)
                    if not resp:
                        continue
                    resp_schema = resp.get("content", {}).get("application/json", {}).get("schema")
                    if isinstance(resp_schema, dict):
                        norm = _normalize_object_schema(f"{base}_response", resp_schema)
                        if norm is not None:
                            decomposed.setdefault(f"{base}_response", norm)

    return decomposed
