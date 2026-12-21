"""Pure bidirectional mappers for Spansh galaxy dump records and REST endpoints."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import asdict, dataclass, is_dataclass
from typing import Any

from ..exceptions import TranslationError
from ..normalizers import (
    normalize_body_type,
    normalize_coords,
    normalize_star_class,
    require_field,
)

PROVIDER = "spansh"


@dataclass(frozen=True)
class SpanshGalaxyDumpMapper:
    """Stateless single-record mapper for `spansh.galaxy_dump`."""

    ENDPOINT = "galaxy_dump"

    def __post_init__(self) -> None:
        pass

    def to_vendor(self, source: Any) -> dict[str, Any]:
        """Translate canonical system/body dict into Spansh galaxy_dump record shape."""
        data = asdict(source) if is_dataclass(source) and not isinstance(source, type) else source
        if not isinstance(data, Mapping):
            raise TranslationError(
                f"Expected mapping or dataclass, got {type(source).__name__}",
                provider=PROVIDER,
                endpoint=self.ENDPOINT,
            )
        name = require_field(data, "name", provider=PROVIDER, endpoint=self.ENDPOINT)
        coords = normalize_coords(
            require_field(data, "coords", provider=PROVIDER, endpoint=self.ENDPOINT),
            provider=PROVIDER,
            endpoint=self.ENDPOINT,
        )
        out = dict(data)
        out["name"] = str(name)
        out["coords"] = {"x": coords[0], "y": coords[1], "z": coords[2]}
        return out

    def from_vendor(self, payload: Any) -> dict[str, Any]:
        """Normalize a single Spansh galaxy_dump record into canonical dict form."""
        data = (
            asdict(payload) if is_dataclass(payload) and not isinstance(payload, type) else payload
        )
        if not isinstance(data, Mapping):
            raise TranslationError(
                f"Expected mapping or dataclass, got {type(payload).__name__}",
                provider=PROVIDER,
                endpoint=self.ENDPOINT,
            )
        name = require_field(data, "name", provider=PROVIDER, endpoint=self.ENDPOINT)
        out = dict(data)
        out["name"] = str(name)
        if "coords" in out and out["coords"] is not None:
            out["coords"] = normalize_coords(
                out["coords"],
                provider=PROVIDER,
                endpoint=self.ENDPOINT,
            )
        if isinstance(out.get("bodies"), list):
            normalized_bodies: list[dict[str, Any]] = []
            for body in out["bodies"]:
                if not isinstance(body, Mapping):
                    continue
                b = dict(body)
                if isinstance(b.get("type"), str):
                    b["type"] = normalize_body_type(
                        b["type"],
                        provider=PROVIDER,
                        endpoint=self.ENDPOINT,
                    )
                if isinstance(b.get("subType"), str) and b.get("type") == "Star":
                    # Preserve non-standard subType strings when not in alias table
                    try:
                        b["starClass"] = normalize_star_class(
                            b["subType"],
                            provider=PROVIDER,
                            endpoint=self.ENDPOINT,
                        )
                    except TranslationError:
                        pass
                normalized_bodies.append(b)
            out["bodies"] = normalized_bodies
        return out


@dataclass(frozen=True)
class SpanshRestMapper:
    """Stateless mapper for Spansh OpenAPI REST request/response payloads."""

    endpoint: str

    def __post_init__(self) -> None:
        if not self.endpoint:
            raise ValueError("endpoint must be non-empty")

    def to_vendor(self, source: Any) -> dict[str, Any]:
        data = asdict(source) if is_dataclass(source) and not isinstance(source, type) else source
        if not isinstance(data, Mapping):
            raise TranslationError(
                f"Expected mapping or dataclass, got {type(source).__name__}",
                provider=PROVIDER,
                endpoint=self.endpoint,
            )
        return dict(data)

    def from_vendor(self, payload: Any) -> dict[str, Any]:
        data = (
            asdict(payload) if is_dataclass(payload) and not isinstance(payload, type) else payload
        )
        if not isinstance(data, Mapping):
            raise TranslationError(
                f"Expected mapping or dataclass, got {type(payload).__name__}",
                provider=PROVIDER,
                endpoint=self.endpoint,
            )
        return dict(data)
