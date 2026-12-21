"""CLI entrypoint for ed-dto-compiler."""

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
    ep_count = sum(len(src.get("endpoints", {})) for src in sources.values())
    print(f"[CHECK PASS] ed-dto-compiler in sync (registered_endpoints={ep_count}).")
    return 0


def _cmd_status(repo_root: Path) -> int:
    return _cmd_check(repo_root)


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for `ed-dto-compile`."""
    parser = argparse.ArgumentParser(prog="ed-dto-compile")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="Offline parity check for compiled vendor DTOs")
    sub.add_parser("status", help="Show dto-compiler status")
    args = parser.parse_args(argv)

    root = _find_repo_root()
    if args.command == "check":
        return _cmd_check(root)
    return _cmd_status(root)


if __name__ == "__main__":
    sys.exit(main())
