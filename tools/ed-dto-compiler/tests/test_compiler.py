"""Tests for ed-dto-compiler OpenAPI decomposition, curation gate, and ed-schema integration."""

from __future__ import annotations

import json
from pathlib import Path

import yaml
from ed_dto_compiler.cli import main
from ed_dto_compiler.compiler import compile_provider
from ed_dto_compiler.openapi import decompose_openapi_schemas, is_openapi_spec


def _setup_repo(tmp_path: Path) -> Path:
    (tmp_path / "rules").mkdir(parents=True)
    (tmp_path / "rules" / "providers.yaml").write_text(
        yaml.safe_dump({"sources": {"spansh": {"endpoints": {"galaxy_dump": {}}}}}),
        encoding="utf-8",
    )
    return tmp_path


def test_openapi_decomposition() -> None:
    spec = {
        "openapi": "3.0.3",
        "components": {
            "schemas": {
                "System": {
                    "type": "object",
                    "properties": {"name": {"type": "string"}},
                }
            }
        },
    }
    assert is_openapi_spec(spec) is True
    decomposed = decompose_openapi_schemas(spec)
    assert "System" in decomposed
    assert decomposed["System"]["$schema"] == "http://json-schema.org/draft-07/schema#"
    assert decomposed["System"]["title"] == "System"


def test_openapi_inline_paths_decomposition() -> None:
    spec = {
        "openapi": "3.0.3",
        "components": {},
        "paths": {
            "/body/{id64}": {
                "get": {
                    "responses": {
                        "200": {
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {"id64": {"type": "integer"}},
                                    }
                                }
                            }
                        }
                    }
                }
            }
        },
    }
    decomposed = decompose_openapi_schemas(spec)
    assert "get_body_id64_response" in decomposed
    assert decomposed["get_body_id64_response"]["title"] == "get_body_id64_response"


def test_compile_provider_enforces_curated_gate_and_generates_dtos(tmp_path: Path) -> None:
    repo = _setup_repo(tmp_path)
    schema_dir = repo / "schemas" / "spansh"
    schema_dir.mkdir(parents=True)
    schema_file = schema_dir / "galaxy_dump.json"
    schema_doc = {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "title": "GalaxyDump",
        "type": "object",
        "properties": {"name": {"type": "string"}, "id64": {"type": "integer"}},
        "required": ["name"],
    }
    schema_file.write_text(json.dumps(schema_doc), encoding="utf-8")

    # Without x-ed-curated, INV-SCH-02 skips compilation
    res_skipped = compile_provider(repo, "spansh")
    assert res_skipped.schemas_compiled == []
    assert res_skipped.skipped_uncurated == ["galaxy_dump"]

    # With x-ed-curated=True, ed-schema compiles frozen dataclasses
    schema_doc["x-ed-curated"] = True
    schema_file.write_text(json.dumps(schema_doc), encoding="utf-8")
    res_compiled = compile_provider(repo, "spansh")
    assert res_compiled.schemas_compiled == ["galaxy_dump"]
    assert len(res_compiled.generated_files) >= 1
    assert all(p.exists() for p in res_compiled.generated_files)


def test_cli_build_check_status(tmp_path: Path, monkeypatch) -> None:
    repo = _setup_repo(tmp_path)
    schema_dir = repo / "schemas" / "spansh"
    schema_dir.mkdir(parents=True)
    (schema_dir / "galaxy_dump.json").write_text(
        json.dumps(
            {
                "$schema": "http://json-schema.org/draft-07/schema#",
                "title": "GalaxyDump",
                "type": "object",
                "x-ed-curated": True,
                "properties": {"name": {"type": "string"}},
            }
        ),
        encoding="utf-8",
    )

    monkeypatch.setattr("ed_dto_compiler.cli._find_repo_root", lambda: repo)
    assert main(["status"]) == 0
    assert main(["build", "--provider", "spansh"]) == 0
    assert (repo / "data" / "derived" / "ed_dto_compiler" / "dto_manifest.json").exists()
    assert main(["check"]) == 0
