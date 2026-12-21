"""Wheel packaging isolation gate (INV-BND-03)."""

from __future__ import annotations

import shutil
import subprocess
import tomllib
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
PYPROJECT = REPO_ROOT / "pyproject.toml"

FORBIDDEN_WHEEL_PREFIXES: tuple[str, ...] = (
    "tools/",
    "data/",
    ".local/",
    "architecture/",
    "docs/",
    "rules/",
    "schemas/",
    "ed_api_sync/",
    "ed_schema_infer/",
    "ed_dto_compiler/",
    "ed_translation_compiler/",
)


def test_inv_bnd_03_built_wheel_contains_zero_dev_tools(tmp_path: Path) -> None:
    """INV-BND-03: Built wheel must ship only ed_translator/* and dist-info metadata."""
    uv_bin = shutil.which("uv")
    assert uv_bin is not None
    res = subprocess.run(
        [uv_bin, "build", "--wheel", "--out-dir", str(tmp_path)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert res.returncode == 0, f"uv build --wheel failed:\n{res.stderr}"
    wheels = list(tmp_path.glob("*.whl"))
    assert len(wheels) == 1
    with zipfile.ZipFile(wheels[0]) as zf:
        members = zf.namelist()
    leaked = [m for m in members if m.startswith(FORBIDDEN_WHEEL_PREFIXES)]
    assert not leaked, f"Forbidden files leaked into wheel: {leaked}"
    assert any(m.startswith("ed_translator/") for m in members)
    data = tomllib.loads(PYPROJECT.read_text(encoding="utf-8"))
    assert "ed-api-sync" not in data.get("project", {}).get("scripts", {})
