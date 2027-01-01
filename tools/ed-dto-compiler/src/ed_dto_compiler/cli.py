"""CLI entrypoint for ed-dto-compiler."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

from ed_dto_compiler.compiler import (
    CompileResult,
    check_parity,
    compile_provider,
    discover_schema_providers,
    write_dto_manifest,
)

PROVIDERS_REL = "rules/providers.yaml"


def _find_repo_root() -> Path:
    return Path(__file__).resolve().parents[4]


def _cmd_build(
    repo_root: Path,
    *,
    provider: str | None,
    include_uncurated: bool,
) -> int:
    providers = [provider] if provider else discover_schema_providers(repo_root)
    if not providers:
        print(
            "[BUILD WARN] No schemas found under schemas/. "
            "Run `uv run ed-schema-infer build` first."
        )
        return 1

    results: list[CompileResult] = []
    for prov in providers:
        res = compile_provider(repo_root, prov, include_uncurated=include_uncurated)
        results.append(res)
        print(
            f"[COMPILED] {prov}: compiled={len(res.schemas_compiled)} "
            f"files={len(res.generated_files)} skipped_uncurated={len(res.skipped_uncurated)}"
        )
        for warning in res.warnings:
            print(f"  [WARN] {warning}")

    manifest_path = write_dto_manifest(repo_root, results)
    print(f"[MANIFEST] Wrote {manifest_path.relative_to(repo_root)}")
    return 0


def _cmd_check(repo_root: Path, *, include_uncurated: bool) -> int:
    providers_path = repo_root / PROVIDERS_REL
    if not providers_path.exists():
        print(f"[CHECK FAIL] Missing {PROVIDERS_REL}")
        return 1
    data = yaml.safe_load(providers_path.read_text(encoding="utf-8")) or {}
    sources = data.get("sources", {})
    ep_count = sum(len(src.get("endpoints", {})) for src in sources.values())

    ok, messages = check_parity(repo_root, include_uncurated=include_uncurated)
    for msg in messages:
        print(f"  - {msg}")
    if not ok:
        print("[CHECK FAIL] DTO parity drift detected. Run `uv run ed-dto-compile build`.")
        return 1
    print(f"[CHECK PASS] ed-dto-compiler in sync (registered_endpoints={ep_count}).")
    return 0


def _cmd_status(repo_root: Path) -> int:
    providers = discover_schema_providers(repo_root)
    print(f"[STATUS] schema_providers={len(providers)}: {', '.join(providers) or 'none'}")
    return 0


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for `ed-dto-compile`."""
    parser = argparse.ArgumentParser(prog="ed-dto-compile")
    parser.add_argument("-V", "--version", action="version", version="%(prog)s 0.1.0")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output.")
    sub = parser.add_subparsers(dest="command", required=True)

    build_p = sub.add_parser("build", help="Compile approved schemas into frozen Python DTOs")
    build_p.add_argument("--provider", help="Provider key under schemas/")
    build_p.add_argument(
        "--include-uncurated",
        action="store_true",
        help="Compile schemas even if x-ed-curated is not true (bypasses INV-SCH-02)",
    )

    check_p = sub.add_parser("check", help="Offline parity check for compiled vendor DTOs")
    check_p.add_argument(
        "--include-uncurated",
        action="store_true",
        help="Include uncurated schemas in parity check",
    )

    sub.add_parser("status", help="Show dto-compiler status")
    args = parser.parse_args(argv)

    root = _find_repo_root()
    if args.command == "build":
        return _cmd_build(
            root,
            provider=args.provider,
            include_uncurated=args.include_uncurated,
        )
    if args.command == "check":
        return _cmd_check(root, include_uncurated=args.include_uncurated)
    return _cmd_status(root)


if __name__ == "__main__":
    sys.exit(main())
