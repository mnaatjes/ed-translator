"""Build-time vendor DTO compiler orchestrating ed-schema."""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import orjson
from ed_schema import create_schema_engine

from ed_dto_compiler.openapi import decompose_openapi_schemas, is_openapi_spec

SCHEMAS_REL = "schemas"
DTOS_REL = "src/ed_translator/_generated/dtos"
MANIFEST_REL = "data/derived/ed_dto_compiler/dto_manifest.json"


@dataclass(frozen=True)
class CompileResult:
    """Summary of DTO compilation for a single provider."""

    provider: str
    schemas_compiled: list[str] = field(default_factory=list)
    generated_files: list[Path] = field(default_factory=list)
    skipped_uncurated: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def discover_schema_providers(repo_root: Path) -> list[str]:
    """Return sorted provider directory names under `schemas/`."""
    schemas_dir = repo_root / SCHEMAS_REL
    if not schemas_dir.exists():
        return []
    return sorted(p.name for p in schemas_dir.iterdir() if p.is_dir())


def _stage_provider_schemas(
    repo_root: Path,
    provider: str,
    staging_dir: Path,
    *,
    include_uncurated: bool,
) -> tuple[list[str], list[str], list[str]]:
    provider_dir = repo_root / SCHEMAS_REL / provider
    compiled_names: list[str] = []
    skipped_uncurated: list[str] = []
    warnings: list[str] = []

    if not provider_dir.exists():
        return compiled_names, skipped_uncurated, warnings

    for schema_file in sorted(provider_dir.glob("*.json")):
        if schema_file.name.endswith((".inferred.json", ".override.json")):
            continue
        doc = orjson.loads(schema_file.read_bytes())
        if not isinstance(doc, dict):
            continue
        if not include_uncurated and doc.get("x-ed-curated") is not True:
            skipped_uncurated.append(schema_file.stem)
            continue

        if is_openapi_spec(doc):
            components = decompose_openapi_schemas(doc)
            if not components:
                warnings.append(
                    f"{provider}.{schema_file.stem}: OpenAPI spec has no components.schemas."
                )
                continue
            for comp_name, comp_schema in components.items():
                out = staging_dir / f"{comp_name}.json"
                out.write_text(json.dumps(comp_schema, indent=2) + "\n", encoding="utf-8")
                compiled_names.append(f"{schema_file.stem}:{comp_name}")
        else:
            out = staging_dir / schema_file.name
            out.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
            compiled_names.append(schema_file.stem)

    return compiled_names, skipped_uncurated, warnings


def _format_generated_dir(output_dir: Path) -> None:
    ruff_bin = shutil.which("ruff")
    if ruff_bin and output_dir.exists():
        subprocess.run([ruff_bin, "format", str(output_dir)], check=False, capture_output=True)


def compile_provider(
    repo_root: Path,
    provider: str,
    *,
    include_uncurated: bool = False,
) -> CompileResult:
    """Compile approved schemas for `provider` into `_generated/dtos/<provider>/`."""
    output_dir = repo_root / DTOS_REL / provider
    with tempfile.TemporaryDirectory(prefix=f"ed_dto_{provider}_") as tmp_dir:
        staging_dir = Path(tmp_dir)
        compiled_names, skipped_uncurated, warnings = _stage_provider_schemas(
            repo_root,
            provider,
            staging_dir,
            include_uncurated=include_uncurated,
        )
        if not compiled_names:
            return CompileResult(
                provider=provider,
                schemas_compiled=[],
                generated_files=[],
                skipped_uncurated=skipped_uncurated,
                warnings=warnings,
            )

        output_dir.mkdir(parents=True, exist_ok=True)
        init_file = output_dir / "__init__.py"
        if not init_file.exists():
            init_file.write_text('"""Generated vendor DTOs."""\n', encoding="utf-8")

        engine = create_schema_engine()
        generated = list(
            engine.compile_models(
                staging_dir,
                output_dir,
                class_prefix=provider.capitalize(),
            )
        )
        _format_generated_dir(output_dir)

    return CompileResult(
        provider=provider,
        schemas_compiled=compiled_names,
        generated_files=generated,
        skipped_uncurated=skipped_uncurated,
        warnings=warnings,
    )


def write_dto_manifest(repo_root: Path, results: list[CompileResult]) -> Path:
    """Write deterministic `dto_manifest.json` under `data/derived/ed_dto_compiler/`."""
    manifest_path = repo_root / MANIFEST_REL
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    payload: dict[str, Any] = {
        "providers": {
            res.provider: {
                "schemas_compiled": res.schemas_compiled,
                "generated_files": [
                    str(p.relative_to(repo_root)) for p in sorted(res.generated_files)
                ],
                "skipped_uncurated": res.skipped_uncurated,
            }
            for res in sorted(results, key=lambda r: r.provider)
        }
    }
    manifest_path.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return manifest_path


def check_parity(
    repo_root: Path,
    *,
    include_uncurated: bool = False,
) -> tuple[bool, list[str]]:
    """Verify compiled DTO parity against `schemas/` using `ed-schema`."""
    engine = create_schema_engine()
    messages: list[str] = []
    ok = True

    for provider in discover_schema_providers(repo_root):
        output_dir = repo_root / DTOS_REL / provider
        with tempfile.TemporaryDirectory(prefix=f"ed_dto_check_{provider}_") as tmp_dir:
            staging_dir = Path(tmp_dir)
            compiled_names, skipped, _ = _stage_provider_schemas(
                repo_root,
                provider,
                staging_dir,
                include_uncurated=include_uncurated,
            )
            if not compiled_names:
                if skipped:
                    messages.append(f"{provider}: skipped {len(skipped)} uncurated schema(s)")
                continue
            if not output_dir.exists():
                ok = False
                messages.append(f"{provider}: missing generated DTOs at {output_dir}")
                continue
            report = engine.verify_parity(
                staging_dir,
                output_dir,
                namespace=f"ed_translator._generated.dtos.{provider}",
                class_prefix=provider.capitalize(),
            )
            if hasattr(report, "is_in_sync") and not report.is_in_sync:
                ok = False
                messages.append(f"{provider}: parity drift detected")
            else:
                messages.append(f"{provider}: parity OK ({len(compiled_names)} schema(s))")

    return ok, messages
