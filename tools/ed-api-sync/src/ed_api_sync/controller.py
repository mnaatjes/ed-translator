"""Staging controller managing .local/data/, 0o444 locks, and manifest.json."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from ed_api_sync.adapters import (
    CapiOAuthCaptureAdapter,
    HttpJsonSchemaAdapter,
    HttpStreamSampleAdapter,
    LocalHtmlScrapeAdapter,
)
from ed_api_sync.ports import AcquisitionAdapterPort, EndpointSpec

MANIFEST_REL = ".local/data/manifest.json"
SNAPSHOTS_REL = ".local/data/snapshots"
RAW_REL = ".local/data/raw"
ALLOWED_SNAPSHOT_EXTS: frozenset[str] = frozenset({".json", ".jsonl"})

DEFAULT_ADAPTERS: dict[str, AcquisitionAdapterPort] = {
    "http_json_schema": HttpJsonSchemaAdapter(),
    "http_openapi_spec": HttpJsonSchemaAdapter(),
    "http_stream_sample": HttpStreamSampleAdapter(),
    "local_html_scrape": LocalHtmlScrapeAdapter(),
    "capi_oauth_capture": CapiOAuthCaptureAdapter(),
}


def ensure_local_gitignored(repo_root: Path) -> None:
    """Abort if .local/data is not gitignored (INV-STG-02)."""
    res = subprocess.run(
        ["git", "check-ignore", "-q", ".local/data"],
        cwd=repo_root,
        check=False,
    )
    if res.returncode != 0:
        raise RuntimeError(".local/data must be gitignored before staging snapshots.")


def _atomic_write_readonly(dest: Path, content: bytes) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        dest.chmod(0o644)
    tmp = dest.with_suffix(dest.suffix + ".tmp")
    tmp.write_bytes(content)
    tmp.chmod(0o444)
    os.replace(tmp, dest)


def pull_endpoint(
    repo_root: Path,
    spec: EndpointSpec,
    *,
    max_rows: int = 1000,
    adapters: dict[str, AcquisitionAdapterPort] | None = None,
) -> dict[str, Any]:
    """Acquire one endpoint, stage atomically at 0o444, and update manifest.json."""
    ensure_local_gitignored(repo_root)
    reg = adapters or DEFAULT_ADAPTERS
    if spec.adapter not in reg:
        raise ValueError(
            f"Unsupported adapter {spec.adapter!r} for {spec.provider}.{spec.endpoint}"
        )

    raw_dir = repo_root / RAW_REL / spec.provider
    staged = reg[spec.adapter].fetch(spec, raw_dir, max_rows=max_rows)

    ext = Path(staged.filename).suffix
    if ext not in ALLOWED_SNAPSHOT_EXTS:
        raise ValueError(
            f"INV-STG-06 violation: staged file {staged.filename!r} must be .json/.jsonl"
        )

    snap_dir = repo_root / SNAPSHOTS_REL / spec.provider
    dest = snap_dir / staged.filename
    _atomic_write_readonly(dest, staged.content)

    sha256 = hashlib.sha256(staged.content).hexdigest()
    now_utc = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    snap_id = f"{spec.provider}_{spec.endpoint}_{sha256[:8]}"
    entry: dict[str, Any] = {
        "snapshot_id": snap_id,
        "provider": spec.provider,
        "endpoint": spec.endpoint,
        "adapter": spec.adapter,
        "relative_path": dest.relative_to(repo_root / ".local" / "data").as_posix(),
        "sha256": sha256,
        "row_count": staged.row_count,
        "size_bytes": len(staged.content),
        "pulled_at_utc": now_utc,
    }
    if staged.raw_path is not None:
        entry["raw_sha256"] = hashlib.sha256(staged.raw_path.read_bytes()).hexdigest()

    manifest_path = repo_root / MANIFEST_REL
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, Any] = (
        json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest_path.exists()
        else {"manifest_version": "1.0", "snapshots": []}
    )
    snaps = [s for s in manifest.get("snapshots", []) if s.get("snapshot_id") != snap_id]
    snaps.append(entry)
    manifest["snapshots"] = snaps
    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return entry
