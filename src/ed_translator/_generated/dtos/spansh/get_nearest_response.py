"""Auto-generated Python dataclasses synthesized by ed-schema."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SpanshGet_nearest_responseSystemDTO:
    """Data transfer object for SpanshGet_nearest_responseSystemDTO."""

    distance: float
    id64: int
    name: str
    x: float
    y: float
    z: float


@dataclass(frozen=True)
class SpanshGet_nearest_responseDTO:
    """Data transfer object for SpanshGet_nearest_responseDTO."""

    system: SpanshGet_nearest_responseSystemDTO


__all__ = ("SpanshGet_nearest_responseSystemDTO", "SpanshGet_nearest_responseDTO")
