"""Auto-generated Python dataclasses synthesized by ed-schema."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class SpanshGet_dump_id64_responseDTO:
    """Dump of the system in the same format as the dump files available at https://spansh.co.uk/dumps"""

    system: Any | None = None


__all__ = ("SpanshGet_dump_id64_responseDTO",)
