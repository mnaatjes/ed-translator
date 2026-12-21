"""Staging hygiene and format purity gates (INV-TOP-02, INV-STG-06)."""

from __future__ import annotations

import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SNAPSHOTS_DIR = REPO_ROOT / ".local" / "data" / "snapshots"
ALLOWED_EXTS: frozenset[str] = frozenset({".json", ".jsonl"})


def test_inv_stg_01_local_is_gitignored() -> None:
    """INV-STG-01: .local/data must remain gitignored."""
    res = subprocess.run(
        ["git", "check-ignore", "-q", ".local/data"],
        cwd=REPO_ROOT,
        check=False,
    )
    assert res.returncode == 0, ".local/data is not gitignored"


def test_inv_stg_06_snapshots_contain_only_json_or_jsonl() -> None:
    """INV-STG-06: .local/data/snapshots/ may contain only .json and .jsonl files."""
    if not SNAPSHOTS_DIR.exists():
        return
    bad = [
        p.relative_to(REPO_ROOT).as_posix()
        for p in SNAPSHOTS_DIR.rglob("*")
        if p.is_file() and p.suffix not in ALLOWED_EXTS
    ]
    assert not bad, f"INV-STG-06 violated: {bad}"
