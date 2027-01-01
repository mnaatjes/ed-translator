"""CLI entrypoint for ed-api-sync (INV-TOP-02, INV-STG-06)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import yaml

from ed_api_sync.controller import ALLOWED_SNAPSHOT_EXTS, pull_endpoint
from ed_api_sync.ports import EndpointSpec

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
            if entry.is_dir():
                for f in sorted(entry.rglob("*")):
                    if f.is_file() and f.suffix not in ALLOWED_SNAPSHOT_EXTS:
                        print(f"ERROR: INV-STG-06 non-json/jsonl file in snapshots: {f.name}")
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


def _cmd_pull(repo_root: Path, provider: str, endpoint: str, max_rows: int) -> int:
    sources = _load_providers(repo_root)
    if provider not in sources:
        print(f"ERROR: Unknown provider {provider!r}")
        return 1
    eps = sources[provider].get("endpoints", {})
    if endpoint not in eps:
        print(f"ERROR: Unknown endpoint {endpoint!r} for provider {provider!r}")
        return 1
    ep = eps[endpoint]
    spec = EndpointSpec(
        provider=provider,
        endpoint=endpoint,
        kind=str(ep["kind"]),
        adapter=str(ep["adapter"]),
        acquisition_mode=str(ep["acquisition_mode"]),
        url=str(ep["url"]),
    )
    entry = pull_endpoint(repo_root, spec, max_rows=max_rows)
    print(
        f"[PULLED] {entry['snapshot_id']} rows={entry['row_count']} sha256={entry['sha256'][:12]}"
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for `ed-api-sync`."""
    parser = argparse.ArgumentParser(prog="ed-api-sync")
    parser.add_argument("-V", "--version", action="version", version="%(prog)s 0.1.0")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("verify", help="Verify staging hygiene and providers.yaml (INV-TOP-02/STG-06)")
    sub.add_parser("status", help="Show registered providers and endpoints")
    p = sub.add_parser("pull", help="Acquire and stage a registered provider endpoint")
    p.add_argument("--provider", required=True, help="Provider key in rules/providers.yaml")
    p.add_argument("--endpoint", required=True, help="Endpoint key under provider")
    p.add_argument("--max-rows", type=int, default=1000, help="Max rows for streaming samples")
    args = parser.parse_args(argv)

    root = _find_repo_root()
    if args.command == "verify":
        return _cmd_verify(root)
    if args.command == "pull":
        return _cmd_pull(root, args.provider, args.endpoint, args.max_rows)
    return _cmd_status(root)


if __name__ == "__main__":
    sys.exit(main())
