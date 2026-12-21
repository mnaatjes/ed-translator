"""Auto-generated Python dataclasses synthesized by ed-schema."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class SpanshPost_engineer_route_requestBlueprintsItemDTO:
    """A blueprint to have applied to a module. Other properties are ignored."""

    blueprint: str
    grade: int
    item: str
    blueprint_done: bool | None = None
    effect: str | None = None


@dataclass(frozen=True)
class SpanshPost_engineer_route_requestDTO:
    """Data transfer object for SpanshPost_engineer_route_requestDTO."""

    blueprints: list[SpanshPost_engineer_route_requestBlueprintsItemDTO]
    source: Any
    engineers: list[str] | None = None


__all__ = (
    "SpanshPost_engineer_route_requestBlueprintsItemDTO",
    "SpanshPost_engineer_route_requestDTO",
)
