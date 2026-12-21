"""Single-pass streaming JSON Schema inference and validation."""

from __future__ import annotations

import json
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import orjson
import yaml
from genson import SchemaBuilder
from jsonschema import Draft7Validator
from jsonschema.validators import validator_for

from ed_schema_infer.profiler import ValueProfiler, should_profile_values
from ed_schema_infer.saturation import SaturationReport, SaturationTracker

DRAFT07_URI = "http://json-schema.org/draft-07/schema#"
PROVIDERS_REL = "rules/providers.yaml"
SNAPSHOTS_REL = ".local/data/snapshots"
SCHEMAS_REL = "schemas"
PROFILES_REL = "data/derived/ed_schema_infer"

StageCallback = Callable[[str, str], None]


@dataclass(frozen=True)
class InferResult:
    """Result summary for a single endpoint inference/profiling run."""

    provider: str
    endpoint: str
    acquisition_mode: str
    schema_path: Path | None
    profile_path: Path | None
    saturation: SaturationReport
    profile_skipped_reason: str | None
    warnings: list[str] = field(default_factory=list)
    preserved_override: bool = False


def load_providers(repo_root: Path) -> dict[str, Any]:
    """Load `rules/providers.yaml` sources dictionary."""
    providers_path = repo_root / PROVIDERS_REL
    if not providers_path.exists():
        raise FileNotFoundError(f"Missing provider registry: {providers_path}")
    data = yaml.safe_load(providers_path.read_text(encoding="utf-8")) or {}
    return data.get("sources", {})


def find_snapshot_file(repo_root: Path, provider: str, endpoint: str) -> Path | None:
    """Locate staged `.jsonl` or `.json` snapshot for `(provider, endpoint)`."""
    snap_dir = repo_root / SNAPSHOTS_REL / provider
    for ext in (".jsonl", ".json"):
        candidate = snap_dir / f"{endpoint}{ext}"
        if candidate.exists():
            return candidate
    return None


def iter_snapshot_records(snapshot_path: Path) -> Iterator[Any]:
    """Stream records from a `.jsonl` or `.json` snapshot using `orjson`."""
    if snapshot_path.suffix == ".jsonl":
        with snapshot_path.open("rb") as fh:
            for raw_line in fh:
                line = raw_line.strip()
                if line:
                    yield orjson.loads(line)
        return

    payload = orjson.loads(snapshot_path.read_bytes())
    if isinstance(payload, list):
        yield from payload
    else:
        yield payload


def _is_curated(schema_path: Path) -> bool:
    override_path = schema_path.with_suffix(".override.json")
    if override_path.exists():
        return True
    if not schema_path.exists():
        return False
    try:
        existing = orjson.loads(schema_path.read_bytes())
    except orjson.JSONDecodeError:
        return False
    return bool(isinstance(existing, dict) and existing.get("x-ed-curated") is True)


def _write_json_deterministic(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    tmp.replace(path)


def infer_endpoint(
    repo_root: Path,
    provider: str,
    endpoint: str,
    *,
    saturation_window: int = 200,
    min_sample_rows: int = 20,
    force_overwrite: bool = False,
    on_stage: StageCallback | None = None,
) -> InferResult:
    """Run single-pass streaming inference, saturation check, and gated profiling."""

    def notify(stage: str, state: str) -> None:
        if on_stage is not None:
            on_stage(stage, state)

    notify("load", "running")
    sources = load_providers(repo_root)
    if provider not in sources:
        raise KeyError(f"Unknown provider '{provider}' in {PROVIDERS_REL}")
    endpoints = sources[provider].get("endpoints", {})
    if endpoint not in endpoints:
        raise KeyError(f"Unknown endpoint '{provider}.{endpoint}' in {PROVIDERS_REL}")

    spec = endpoints[endpoint]
    mode = str(spec.get("acquisition_mode", "sample_infer"))
    snapshot_path = find_snapshot_file(repo_root, provider, endpoint)
    if snapshot_path is None:
        raise FileNotFoundError(
            f"No staged snapshot for '{provider}.{endpoint}' under {SNAPSHOTS_REL}/{provider}/. "
            f"Run: uv run ed-api-sync pull --provider {provider} --endpoint {endpoint}"
        )
    notify("load", "done")

    notify("stream", "running")
    tracker = SaturationTracker(window=saturation_window)
    profiler = ValueProfiler()
    builder = (
        SchemaBuilder(schema_uri=DRAFT07_URI) if mode in {"sample_infer", "value_profile"} else None
    )
    formal_doc: dict[str, Any] | None = None

    for record in iter_snapshot_records(snapshot_path):
        if (
            mode in {"formal_schema", "openapi_extract"}
            and formal_doc is None
            and isinstance(record, dict)
        ):
            formal_doc = record
        tracker.observe(record)
        profiler.observe(record)
        if builder is not None and isinstance(record, dict):
            builder.add_object(record)

    sat_report = tracker.report()
    warnings: list[str] = []
    if sat_report.warning and mode in {"sample_infer", "value_profile"}:
        warnings.append(sat_report.warning)
    notify("stream", "done")

    notify("validate", "running")
    schema_doc: dict[str, Any] | None = None
    if builder is not None:
        schema_doc = builder.to_schema()
        schema_doc.setdefault("$schema", DRAFT07_URI)
        schema_doc.setdefault("title", f"{provider}_{endpoint}")
        Draft7Validator.check_schema(schema_doc)
    elif formal_doc is not None:
        schema_doc = formal_doc
        if mode == "formal_schema":
            validator_cls = validator_for(schema_doc)
            validator_cls.check_schema(schema_doc)
    notify("validate", "done")

    notify("write", "running")
    written_schema: Path | None = None
    preserved_override = False
    if schema_doc is not None:
        target_schema = repo_root / SCHEMAS_REL / provider / f"{endpoint}.json"
        if _is_curated(target_schema) and not force_overwrite:
            preserved_override = True
            sidecar = target_schema.with_suffix(".inferred.json")
            _write_json_deterministic(sidecar, schema_doc)
            written_schema = target_schema
            warnings.append(
                f"INV-DET-06: Preserved curated schema at {target_schema.relative_to(repo_root)}; "
                f"wrote fresh inference to {sidecar.relative_to(repo_root)}."
            )
        else:
            _write_json_deterministic(target_schema, schema_doc)
            written_schema = target_schema

    profile_allowed, skip_reason = should_profile_values(
        spec,
        sat_report.row_count,
        min_sample_rows=min_sample_rows,
    )
    written_profile: Path | None = None
    if profile_allowed:
        target_profile = repo_root / PROFILES_REL / f"{provider}_{endpoint}_value_profile.json"
        _write_json_deterministic(
            target_profile,
            profiler.to_dict(provider, endpoint, sat_report.row_count),
        )
        written_profile = target_profile
    notify("write", "done")

    return InferResult(
        provider=provider,
        endpoint=endpoint,
        acquisition_mode=mode,
        schema_path=written_schema,
        profile_path=written_profile,
        saturation=sat_report,
        profile_skipped_reason=skip_reason,
        warnings=warnings,
        preserved_override=preserved_override,
    )


def discover_staged_targets(repo_root: Path) -> list[tuple[str, str]]:
    """Return `(provider, endpoint)` pairs with a staged snapshot."""
    sources = load_providers(repo_root)
    targets: list[tuple[str, str]] = []
    for provider, src in sources.items():
        for endpoint in src.get("endpoints", {}):
            if find_snapshot_file(repo_root, provider, endpoint) is not None:
                targets.append((provider, endpoint))
    return targets


def approve_schema(schema_path: Path) -> None:
    """Validate `schema_path` and mark it curated (`x-ed-curated: true`)."""
    if not schema_path.exists():
        raise FileNotFoundError(f"Schema file not found: {schema_path}")
    doc = orjson.loads(schema_path.read_bytes())
    if not isinstance(doc, dict):
        raise ValueError(f"Schema at {schema_path} must be a JSON object")
    validator_for(doc).check_schema(doc)
    doc["x-ed-curated"] = True
    _write_json_deterministic(schema_path, doc)
