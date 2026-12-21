"""Pure domain normalizers for Elite Dangerous enums, coordinates, and timestamps."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import UTC, datetime
from typing import Any

from .exceptions import TranslationError

STAR_CLASS_ALIASES: dict[str, str] = {
    "O": "O",
    "B": "B",
    "A": "A",
    "F": "F",
    "G": "G",
    "K": "K",
    "M": "M",
    "L": "L",
    "T": "T",
    "Y": "Y",
    "TTS": "TTS",
    "HERBIG AE/BE": "AeBe",
    "AEBE": "AeBe",
    "WOLF-RAYET": "W",
    "W": "W",
    "C": "C",
    "MS": "MS",
    "S": "S",
    "D": "D",
    "DA": "DA",
    "DB": "DB",
    "DC": "DC",
    "N": "N",
    "NEUTRON STAR": "N",
    "H": "H",
    "BLACK HOLE": "H",
}

BODY_TYPE_ALIASES: dict[str, str] = {
    "STAR": "Star",
    "PLANET": "Planet",
    "MOON": "Moon",
    "ASTEROID CLUSTER": "AsteroidCluster",
    "ASTEROIDCLUSTER": "AsteroidCluster",
    "BARYCENTRE": "Barycentre",
    "RING": "Ring",
}


def require_field(
    data: Mapping[str, Any],
    field: str,
    *,
    provider: str,
    endpoint: str,
) -> Any:
    """Return `data[field]` or raise `TranslationError` if missing or None."""
    if field not in data or data[field] is None:
        raise TranslationError(
            f"Missing required field {field!r}",
            provider=provider,
            endpoint=endpoint,
            field=field,
        )
    return data[field]


def normalize_star_class(
    raw: str,
    *,
    provider: str,
    endpoint: str,
) -> str:
    """Normalize a star class string into canonical Elite Dangerous classification."""
    key = raw.strip().upper()
    if key in STAR_CLASS_ALIASES:
        return STAR_CLASS_ALIASES[key]
    raise TranslationError(
        f"Unrecognized star class {raw!r}",
        provider=provider,
        endpoint=endpoint,
        field="starClass",
    )


def normalize_body_type(
    raw: str,
    *,
    provider: str,
    endpoint: str,
) -> str:
    """Normalize a body type string into canonical PascalCase form."""
    key = raw.strip().upper()
    if key in BODY_TYPE_ALIASES:
        return BODY_TYPE_ALIASES[key]
    raise TranslationError(
        f"Unrecognized body type {raw!r}",
        provider=provider,
        endpoint=endpoint,
        field="type",
    )


def normalize_coords(
    raw: Any,
    *,
    provider: str,
    endpoint: str,
    field: str = "coords",
) -> list[float]:
    """Normalize `[x, y, z]` or `{'x': ..., 'y': ..., 'z': ...}` into `[float, float, float]`."""
    if isinstance(raw, list | tuple) and len(raw) == 3:
        try:
            return [float(raw[0]), float(raw[1]), float(raw[2])]
        except (TypeError, ValueError) as exc:
            raise TranslationError(
                f"Invalid coordinate values {raw!r}",
                provider=provider,
                endpoint=endpoint,
                field=field,
            ) from exc
    if isinstance(raw, Mapping) and all(k in raw for k in ("x", "y", "z")):
        try:
            return [float(raw["x"]), float(raw["y"]), float(raw["z"])]
        except (TypeError, ValueError) as exc:
            raise TranslationError(
                f"Invalid coordinate mapping {raw!r}",
                provider=provider,
                endpoint=endpoint,
                field=field,
            ) from exc
    raise TranslationError(
        f"Expected 3D coordinates, got {raw!r}",
        provider=provider,
        endpoint=endpoint,
        field=field,
    )


def normalize_timestamp(
    raw: str,
    *,
    provider: str,
    endpoint: str,
    field: str = "timestamp",
) -> str:
    """Normalize an ISO-8601 timestamp string to UTC `YYYY-MM-DDTHH:MM:SSZ`."""
    cleaned = raw.strip()
    if cleaned.endswith("Z"):
        cleaned = cleaned[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(cleaned)
    except ValueError as exc:
        raise TranslationError(
            f"Invalid ISO-8601 timestamp {raw!r}",
            provider=provider,
            endpoint=endpoint,
            field=field,
        ) from exc
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=UTC)
    return dt.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
