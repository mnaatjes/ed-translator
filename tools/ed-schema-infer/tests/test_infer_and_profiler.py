"""Tests for ed-schema-infer streaming inference, saturation, profiling gate, and CLI."""

from __future__ import annotations

import json
from pathlib import Path

import yaml
from ed_schema_infer.cli import main
from ed_schema_infer.infer import infer_endpoint
from ed_schema_infer.profiler import should_profile_values
from ed_schema_infer.saturation import SaturationTracker
from jsonschema import Draft7Validator


def _setup_repo(tmp_path: Path, providers: dict) -> Path:
    (tmp_path / "rules").mkdir(parents=True)
    (tmp_path / "rules" / "providers.yaml").write_text(
        yaml.safe_dump({"sources": providers}),
        encoding="utf-8",
    )
    (tmp_path / ".local" / "data" / "snapshots").mkdir(parents=True)
    return tmp_path


def test_saturation_tracker_detects_saturation_and_early_eof() -> None:
    tracker = SaturationTracker(window=3)
    assert tracker.observe({"a": 1, "b": {"c": 2}}) == 3
    assert tracker.observe({"a": 2, "b": {"c": 3}}) == 0
    assert tracker.observe({"a": 3, "b": {"c": 4}}) == 0
    assert tracker.saturated is False
    assert tracker.observe({"a": 4, "b": {"c": 5}}) == 0
    assert tracker.saturated is True
    assert tracker.report().warning is None

    early = SaturationTracker(window=5)
    early.observe({"x": 1})
    early.observe({"x": 2})
    report = early.report()
    assert report.saturated is False
    assert report.warning is not None


def test_descriptive_doc_value_profile_gates() -> None:
    allowed, reason = should_profile_values(
        {"adapter": "local_html_scrape", "acquisition_mode": "sample_infer"},
        row_count=100,
    )
    assert allowed is False
    assert "local_html_scrape" in (reason or "")

    allowed, reason = should_profile_values(
        {
            "adapter": "http_stream_sample",
            "acquisition_mode": "value_profile",
            "value_profile": False,
        },
        row_count=100,
    )
    assert allowed is False
    assert "value_profile=false" in (reason or "")

    allowed, reason = should_profile_values(
        {"adapter": "http_stream_sample", "acquisition_mode": "value_profile"},
        row_count=5,
        min_sample_rows=20,
    )
    assert allowed is False
    assert "insufficient sample rows" in (reason or "")

    allowed, reason = should_profile_values(
        {"adapter": "http_stream_sample", "acquisition_mode": "value_profile"},
        row_count=25,
        min_sample_rows=20,
    )
    assert allowed is True
    assert reason is None


def test_infer_endpoint_draft7_and_curated_override_protection(tmp_path: Path) -> None:
    repo = _setup_repo(
        tmp_path,
        {
            "spansh": {
                "endpoints": {
                    "galaxy_dump": {
                        "adapter": "http_stream_sample",
                        "acquisition_mode": "value_profile",
                    }
                }
            }
        },
    )
    snap = repo / ".local" / "data" / "snapshots" / "spansh" / "galaxy_dump.jsonl"
    snap.parent.mkdir(parents=True, exist_ok=True)
    rows = [
        json.dumps({"id": i, "allegiance": "Federation" if i % 2 == 0 else "Empire"})
        for i in range(25)
    ]
    snap.write_text("\n".join(rows) + "\n", encoding="utf-8")

    res = infer_endpoint(repo, "spansh", "galaxy_dump", saturation_window=5, min_sample_rows=20)
    assert res.schema_path is not None and res.schema_path.exists()
    assert res.profile_path is not None and res.profile_path.exists()
    assert res.saturation.saturated is True

    schema_doc = json.loads(res.schema_path.read_text(encoding="utf-8"))
    Draft7Validator.check_schema(schema_doc)

    # Mark curated and verify INV-DET-06 prevents overwrite without --force
    schema_doc["x-ed-curated"] = True
    res.schema_path.write_text(json.dumps(schema_doc), encoding="utf-8")

    res2 = infer_endpoint(repo, "spansh", "galaxy_dump", saturation_window=5, min_sample_rows=20)
    assert res2.preserved_override is True
    assert res.schema_path.with_suffix(".inferred.json").exists()
    assert json.loads(res.schema_path.read_text(encoding="utf-8"))["x-ed-curated"] is True


def test_cli_build_check_status_non_tty(tmp_path: Path, capsys, monkeypatch) -> None:
    repo = _setup_repo(
        tmp_path,
        {
            "inara": {
                "endpoints": {
                    "inapi_v1": {
                        "adapter": "local_html_scrape",
                        "acquisition_mode": "sample_infer",
                    }
                }
            }
        },
    )
    snap = repo / ".local" / "data" / "snapshots" / "inara" / "inapi_v1.jsonl"
    snap.parent.mkdir(parents=True, exist_ok=True)
    snap.write_text(
        json.dumps({"eventName": "setCommanderRank", "eventData": {"rankName": "combat"}}) + "\n",
        encoding="utf-8",
    )

    monkeypatch.setattr("ed_schema_infer.cli._find_repo_root", lambda: repo)
    assert main(["status"]) == 0
    assert (
        main(["build", "--provider", "inara", "--endpoint", "inapi_v1", "--non-interactive"]) == 0
    )
    out = capsys.readouterr().out
    assert "HITL Review Required" in out
    assert "skipped" in out
    assert main(["approve", "--provider", "inara", "--endpoint", "inapi_v1"]) == 0
    approved_doc = json.loads(
        (repo / "schemas" / "inara" / "inapi_v1.json").read_text(encoding="utf-8")
    )
    assert approved_doc["x-ed-curated"] is True
    assert main(["check"]) == 0
