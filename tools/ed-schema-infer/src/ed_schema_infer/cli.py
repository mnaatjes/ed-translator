"""CLI entrypoint for ed-schema-infer."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import orjson
from jsonschema.validators import validator_for
from rich.console import Console

from ed_schema_infer.infer import (
    PROVIDERS_REL,
    SCHEMAS_REL,
    InferResult,
    approve_schema,
    discover_staged_targets,
    find_snapshot_file,
    infer_endpoint,
    load_providers,
)
from ed_schema_infer.ui import (
    ProgressiveChecklist,
    interactive_hitl_prompt,
    print_hitl_panel,
)


def _find_repo_root() -> Path:
    return Path(__file__).resolve().parents[4]


def _resolve_targets(
    repo_root: Path,
    provider: str | None,
    endpoint: str | None,
) -> list[tuple[str, str]]:
    if provider and endpoint:
        return [(provider, endpoint)]
    sources = load_providers(repo_root)
    if provider:
        if provider not in sources:
            raise KeyError(f"Unknown provider '{provider}' in {PROVIDERS_REL}")
        return [
            (provider, ep)
            for ep in sources[provider].get("endpoints", {})
            if find_snapshot_file(repo_root, provider, ep) is not None
        ]
    return discover_staged_targets(repo_root)


def _cmd_build(
    repo_root: Path,
    *,
    provider: str | None,
    endpoint: str | None,
    saturation_window: int,
    min_sample_rows: int,
    force: bool,
    non_interactive: bool,
) -> int:
    console = Console()
    try:
        targets = _resolve_targets(repo_root, provider, endpoint)
    except KeyError as exc:
        console.print(f"[red][BUILD FAIL][/red] {exc}")
        return 1

    if not targets:
        console.print(
            "[yellow][BUILD WARN][/yellow] No staged snapshots found under .local/data/snapshots/. "
            "Run `uv run ed-api-sync pull ...` first."
        )
        return 1

    results: list[InferResult] = []
    for prov, ep in targets:
        with ProgressiveChecklist(console, f"ed-schema-infer: {prov}.{ep}") as checklist:
            res = infer_endpoint(
                repo_root,
                prov,
                ep,
                saturation_window=saturation_window,
                min_sample_rows=min_sample_rows,
                force_overwrite=force,
                on_stage=checklist.update,
            )
            checklist.update("hitl", "done")
            results.append(res)

    print_hitl_panel(console, repo_root, results)
    interactive_hitl_prompt(console, repo_root, results, non_interactive=non_interactive)
    return 0


def _cmd_check(repo_root: Path) -> int:
    try:
        sources = load_providers(repo_root)
    except FileNotFoundError as exc:
        print(f"[CHECK FAIL] {exc}")
        return 1

    infer_count = sum(
        1
        for src in sources.values()
        for ep in src.get("endpoints", {}).values()
        if ep.get("acquisition_mode") == "sample_infer"
    )

    schemas_dir = repo_root / SCHEMAS_REL
    validated = 0
    if schemas_dir.exists():
        for schema_file in sorted(schemas_dir.rglob("*.json")):
            if schema_file.name.endswith((".inferred.json", ".override.json")):
                continue
            try:
                doc = orjson.loads(schema_file.read_bytes())
                validator_for(doc).check_schema(doc)
                validated += 1
            except Exception as exc:  # noqa: BLE001
                print(f"[CHECK FAIL] Invalid schema {schema_file.relative_to(repo_root)}: {exc}")
                return 1

    print(
        f"[CHECK PASS] ed-schema-infer in sync "
        f"(sample_infer_endpoints={infer_count}, validated_schemas={validated})."
    )
    return 0


def _cmd_status(repo_root: Path) -> int:
    sources = load_providers(repo_root)
    staged = discover_staged_targets(repo_root)
    infer_count = sum(
        1
        for src in sources.values()
        for ep in src.get("endpoints", {}).values()
        if ep.get("acquisition_mode") == "sample_infer"
    )
    print(f"[STATUS] sample_infer_endpoints={infer_count} staged_snapshots={len(staged)}")
    for prov, ep in staged:
        print(f"  - {prov}.{ep}")
    return 0


def _cmd_approve(repo_root: Path, *, provider: str, endpoint: str) -> int:
    schema_path = repo_root / SCHEMAS_REL / provider / f"{endpoint}.json"
    try:
        approve_schema(schema_path)
    except Exception as exc:  # noqa: BLE001
        print(f"[APPROVE FAIL] {exc}")
        return 1
    print(
        f"[APPROVED] Validated and locked {schema_path.relative_to(repo_root)} (x-ed-curated=true)"
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for `ed-schema-infer`."""
    parser = argparse.ArgumentParser(prog="ed-schema-infer")
    parser.add_argument("-V", "--version", action="version", version="%(prog)s 0.1.0")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output.")
    sub = parser.add_subparsers(dest="command", required=True)

    build_p = sub.add_parser("build", help="Infer Draft-07 schemas and gated value profiles")
    build_p.add_argument("--provider", help="Provider key in rules/providers.yaml")
    build_p.add_argument("--endpoint", help="Endpoint key under --provider")
    build_p.add_argument(
        "--saturation-window",
        type=int,
        default=200,
        help="Consecutive zero-new-path rows required for saturation (default: 200)",
    )
    build_p.add_argument(
        "--min-sample-rows",
        type=int,
        default=20,
        help="Minimum rows required before emitting value profiles (default: 20)",
    )
    build_p.add_argument(
        "--force",
        action="store_true",
        help="Overwrite schemas marked x-ed-curated=true (bypasses INV-DET-06 protection)",
    )
    build_p.add_argument(
        "--non-interactive",
        action="store_true",
        help="Skip interactive HITL approval prompt after build",
    )

    approve_p = sub.add_parser(
        "approve",
        help="Validate and lock an inferred schema with x-ed-curated=true (INV-SCH-02)",
    )
    approve_p.add_argument("--provider", required=True, help="Provider key in rules/providers.yaml")
    approve_p.add_argument("--endpoint", required=True, help="Endpoint key under --provider")

    sub.add_parser("check", help="Offline drift and Draft-07 check for inferred schemas")
    sub.add_parser("status", help="Show staged snapshots and schema-infer status")
    args = parser.parse_args(argv)

    root = _find_repo_root()
    if args.command == "build":
        return _cmd_build(
            root,
            provider=args.provider,
            endpoint=args.endpoint,
            saturation_window=args.saturation_window,
            min_sample_rows=args.min_sample_rows,
            force=args.force,
            non_interactive=args.non_interactive,
        )
    if args.command == "approve":
        return _cmd_approve(root, provider=args.provider, endpoint=args.endpoint)
    if args.command == "check":
        return _cmd_check(root)
    return _cmd_status(root)


if __name__ == "__main__":
    sys.exit(main())
