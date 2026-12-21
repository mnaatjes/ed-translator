"""Unit tests for ed-api-sync adapters and StagingController (SDD-002)."""

from __future__ import annotations

from pathlib import Path

from ed_api_sync.adapters import LocalHtmlScrapeAdapter
from ed_api_sync.controller import pull_endpoint
from ed_api_sync.ports import EndpointSpec


def test_local_html_scrape_adapter_and_controller(tmp_path: Path, monkeypatch: object) -> None:
    """Verify LocalHtmlScrapeAdapter extracts JSON <pre> blocks and stages 0o444 .jsonl."""
    raw_dir = tmp_path / ".local" / "data" / "raw" / "inara"
    raw_dir.mkdir(parents=True)
    html = raw_dir / "inara_api_docs.html"
    html.write_text(
        '<html><body><pre>{"header": {"appName": "Test"}, "events": []}</pre></body></html>',
        encoding="utf-8",
    )

    import ed_api_sync.controller as ctrl

    monkeypatch.setattr(ctrl, "ensure_local_gitignored", lambda _root: None)

    spec = EndpointSpec(
        provider="inara",
        endpoint="inapi_v1",
        kind="api_endpoint",
        adapter="local_html_scrape",
        acquisition_mode="sample_infer",
        url="https://inara.cz/elite/inara-api-docs/",
    )
    entry = pull_endpoint(
        tmp_path,
        spec,
        adapters={"local_html_scrape": LocalHtmlScrapeAdapter()},
    )
    assert entry["row_count"] == 1
    staged_file = tmp_path / ".local" / "data" / entry["relative_path"]
    assert staged_file.exists()
    assert staged_file.suffix == ".jsonl"
    assert (staged_file.stat().st_mode & 0o777) == 0o444


def test_capi_oauth_capture_adapter_from_raw_fixture(tmp_path: Path, monkeypatch: object) -> None:
    """Verify CapiOAuthCaptureAdapter stages sanitized raw/*.json into 0o444 .json."""
    from ed_api_sync.adapters import CapiOAuthCaptureAdapter

    raw_dir = tmp_path / ".local" / "data" / "raw" / "capi"
    raw_dir.mkdir(parents=True)
    (raw_dir / "profile.json").write_text('{"commander": {"name": "Artie"}}', encoding="utf-8")

    import ed_api_sync.controller as ctrl

    monkeypatch.delenv("ED_CAPI_TOKEN", raising=False)
    monkeypatch.setattr(ctrl, "ensure_local_gitignored", lambda _root: None)

    spec = EndpointSpec(
        provider="capi",
        endpoint="profile",
        kind="api_endpoint",
        adapter="capi_oauth_capture",
        acquisition_mode="sample_infer",
        url="https://companion.orerve.net/profile",
    )
    entry = pull_endpoint(
        tmp_path,
        spec,
        adapters={"capi_oauth_capture": CapiOAuthCaptureAdapter()},
    )
    assert entry["row_count"] == 1
    staged_file = tmp_path / ".local" / "data" / entry["relative_path"]
    assert staged_file.suffix == ".json"
    assert (staged_file.stat().st_mode & 0o777) == 0o444
