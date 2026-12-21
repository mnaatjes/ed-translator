"""Auto-generated Python dataclasses synthesized by ed-schema."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class SpanshGet_station_marketId_responseDTO:
    """Dump of the station in the same format as the search available at https://spansh.co.uk/api/stations/search"""

    record: Any


__all__ = ("SpanshGet_station_marketId_responseDTO",)
