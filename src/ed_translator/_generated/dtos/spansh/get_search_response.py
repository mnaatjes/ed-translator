"""Auto-generated Python dataclasses synthesized by ed-schema."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class SpanshGet_search_responseDTO:
    """Data transfer object for SpanshGet_search_responseDTO."""

    count: int
    query: str
    results: list[Any]


__all__ = ("SpanshGet_search_responseDTO",)
