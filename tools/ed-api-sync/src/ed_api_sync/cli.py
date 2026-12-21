"""CLI entrypoint for ed-api-sync (INV-TOP-02)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import yaml

PROVIDERS_REL = "rules/providers.yaml"
MANIFEST_REL = ".local/data/manifest.json"
SNAPSHOTS_REL = ".local/data/snapshots"


def _find_repo_root() -> Path:
    return Path(__file__).resolve().parents[4]


def _load_providers(repo_root: Path) -> dict[str, Any]:
    path = repo_root / PROVIDERS_REL
    if not path.exists():
        raise FileNotFoundError(f"Missing {PROVIDERS_REL}")
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("sources"), dict):
        raise ValueError(f"{PROVIDERS_REL} must contain a 'sources' mapping")
    return dict(data["sources"])


def _cmd_verify(repo_root: Path) -> int:
    sources = _load_providers(repo_root)
    snapshots_dir = repo_root / SNAPSHOTS_REL
    if snapshots_dir.exists():
        for entry in sorted(snapshots_dir.iterdir()):
            if entry.is_dir() and entry.name not in sources:
                print(f"ERROR: INV-TOP-02 unregistered snapshot dir: {entry.name}")
                return 1
    manifest_path = repo_root / MANIFEST_REL
    if manifest_path.exists():
        json.loads(manifest_path.read_text(encoding="utf-8"))
    print(f"[VERIFY PASS] ed-api-sync: {len(sources)} registered providers in {PROVIDERS_REL}.")
    return 0


def _cmd_status(repo_root: Path) -> int:
    sources = _load_providers(repo_root)
    ep_count = sum(len(v.get("endpoints", {})) for v in sources.values())
    print(f"ed-api-sync: providers={len(sources)}, endpoints={ep_count}")
    return 0


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for `ed-api-sync`."""
    parser = argparse.ArgumentParser(prog="ed-api-sync")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("verify", help="Verify staging hygiene and providers.yaml (INV-TOP-02)")
    sub.add_parser("status", help="Show registered providers and endpoints")
    args = parser.parse_args(argv)

    root = _find_repo_root()
    if args.command == "verify":
        return _cmd_verify(root)
    return _cmd_status(root)


if __name__ == "__main__":
    sys.exit(main())
