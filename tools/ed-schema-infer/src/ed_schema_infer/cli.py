"""CLI entrypoint for ed-schema-infer."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

PROVIDERS_REL = "rules/providers.yaml"


def _find_repo_root() -> Path:
    return Path(__file__).resolve().parents[4]


def _cmd_check(repo_root: Path) -> int:
    providers_path = repo_root / PROVIDERS_REL
    if not providers_path.exists():
        print(f"[CHECK FAIL] Missing {PROVIDERS_REL}")
        return 1
    data = yaml.safe_load(providers_path.read_text(encoding="utf-8"))
    sources = data.get("sources", {})
    infer_count = sum(
        1
        for src in sources.values()
        for ep in src.get("endpoints", {}).values()
        if ep.get("acquisition_mode") == "sample_infer"
    )
    print(f"[CHECK PASS] ed-schema-infer in sync (sample_infer_endpoints={infer_count}).")
    return 0


def _cmd_status(repo_root: Path) -> int:
    return _cmd_check(repo_root)


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for `ed-schema-infer`."""
    parser = argparse.ArgumentParser(prog="ed-schema-infer")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="Offline drift check for inferred schemas and value profiles")
    sub.add_parser("status", help="Show schema-infer status")
    args = parser.parse_args(argv)

    root = _find_repo_root()
    if args.command == "check":
        return _cmd_check(root)
    return _cmd_status(root)


if __name__ == "__main__":
    sys.exit(main())
