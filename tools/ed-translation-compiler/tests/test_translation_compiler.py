"""Unit tests for ed-translation-compiler gate and CLI."""

from __future__ import annotations

from pathlib import Path

import pytest
from ed_translation_compiler.cli import main
from ed_translation_compiler.gate import TranslationGateError, load_and_validate_sources


def test_gate_validates_providers_yaml_and_cli_check_passes(
    tmp_path: Path, monkeypatch: object
) -> None:
    rules = tmp_path / "rules" / "providers.yaml"
    rules.parent.mkdir(parents=True)
    rules.write_text(
        "sources:\n"
        "  eddn:\n"
        "    name: EDDN\n"
        "    docs_url: https://eddn.edcd.io\n"
        "    endpoints:\n"
        "      journal:\n"
        "        kind: event\n"
        "        adapter: eddn\n"
        "        acquisition_mode: stream\n",
        encoding="utf-8",
    )
    sources = load_and_validate_sources(tmp_path)
    assert "eddn" in sources

    monkeypatch.setattr("ed_translation_compiler.cli._find_repo_root", lambda: tmp_path)  # type: ignore[attr-defined]
    assert main(["build", "--json"]) == 0
    assert main(["check", "--json"]) == 0
    assert main(["status", "--json"]) == 0


def test_gate_rejects_missing_endpoint_keys(tmp_path: Path) -> None:
    rules = tmp_path / "rules" / "providers.yaml"
    rules.parent.mkdir(parents=True)
    rules.write_text(
        "sources:\n  eddn:\n    endpoints:\n      journal:\n        kind: event\n",
        encoding="utf-8",
    )
    with pytest.raises(TranslationGateError, match="missing required key"):
        load_and_validate_sources(tmp_path)
