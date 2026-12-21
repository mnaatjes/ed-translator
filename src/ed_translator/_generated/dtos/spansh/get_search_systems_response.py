"""Auto-generated Python dataclasses synthesized by ed-schema."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SpanshGet_search_systems_responseResultsItemDTO:
    """Data transfer object for SpanshGet_search_systems_responseResultsItemDTO."""

    id64: int
    name: str
    x: float
    y: float
    z: float


@dataclass(frozen=True)
class SpanshGet_search_systems_responseDTO:
    """Data transfer object for SpanshGet_search_systems_responseDTO."""

    count: int
    query: str
    results: list[SpanshGet_search_systems_responseResultsItemDTO]


__all__ = (
    "SpanshGet_search_systems_responseResultsItemDTO",
    "SpanshGet_search_systems_responseDTO",
)
