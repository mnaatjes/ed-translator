"""Gated streaming value and enum frequency profiler."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import Any


def should_profile_values(
    endpoint_spec: dict[str, Any],
    row_count: int,
    min_sample_rows: int = 20,
) -> tuple[bool, str | None]:
    """Return `(allowed, skip_reason)` for emitting a value frequency profile."""
    if endpoint_spec.get("value_profile") is False:
        return False, "disabled via rules/providers.yaml (value_profile=false)"
    if endpoint_spec.get("adapter") == "local_html_scrape":
        return False, "descriptive doc source (adapter=local_html_scrape)"
    if endpoint_spec.get("acquisition_mode") in {"formal_schema", "openapi_extract"}:
        return False, f"formal specification mode ({endpoint_spec.get('acquisition_mode')})"
    if row_count < min_sample_rows:
        return False, f"insufficient sample rows ({row_count} < min_sample_rows={min_sample_rows})"
    return True, None


@dataclass
class _FieldStats:
    present_count: int = 0
    null_count: int = 0
    type_counts: Counter[str] = field(default_factory=Counter)
    value_counts: Counter[str] = field(default_factory=Counter)
    cardinality_exceeded: bool = False


class ValueProfiler:
    """Streaming bounded value/enum profiler over flattened JSON paths."""

    def __init__(self, max_enum_values: int = 25) -> None:
        self.max_enum_values = max_enum_values
        self.fields: dict[str, _FieldStats] = {}

    def observe(self, record: Any) -> None:
        """Observe scalar values in a single JSON record."""
        self._walk(record, prefix="")

    def _walk(self, obj: Any, prefix: str) -> None:
        if isinstance(obj, dict):
            for key, value in obj.items():
                child = f"{prefix}.{key}" if prefix else str(key)
                self._walk(value, child)
            return
        if isinstance(obj, list):
            item_prefix = f"{prefix}[]" if prefix else "[]"
            for item in obj:
                self._walk(item, item_prefix)
            return
        if not prefix:
            return
        stats = self.fields.setdefault(prefix, _FieldStats())
        stats.present_count += 1
        if obj is None:
            stats.null_count += 1
            stats.type_counts["null"] += 1
            return
        type_name = type(obj).__name__
        stats.type_counts[type_name] += 1
        if isinstance(obj, bool | int | float | str):
            key = str(obj)
            if len(key) > 120:
                key = key[:117] + "..."
            if key in stats.value_counts or len(stats.value_counts) < self.max_enum_values:
                stats.value_counts[key] += 1
            else:
                stats.cardinality_exceeded = True

    def to_dict(self, provider: str, endpoint: str, row_count: int) -> dict[str, Any]:
        """Serialize field profiles deterministically."""
        serialized_fields: dict[str, Any] = {}
        for path in sorted(self.fields):
            stats = self.fields[path]
            null_rate = (
                round(stats.null_count / stats.present_count, 4) if stats.present_count else 0.0
            )
            serialized_fields[path] = {
                "present_count": stats.present_count,
                "null_count": stats.null_count,
                "null_rate": null_rate,
                "types": dict(sorted(stats.type_counts.items())),
                "cardinality_exceeded": stats.cardinality_exceeded,
                "top_values": [
                    {"value": val, "count": cnt}
                    for val, cnt in stats.value_counts.most_common(self.max_enum_values)
                ],
            }
        return {
            "provider": provider,
            "endpoint": endpoint,
            "row_count": row_count,
            "field_count": len(serialized_fields),
            "fields": serialized_fields,
        }
