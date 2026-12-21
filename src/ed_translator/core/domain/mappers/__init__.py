"""Pure domain mapper registry."""

from __future__ import annotations

from typing import Any, Protocol

from .eddn import EddnJournalMapper
from .inara import InaraV1Mapper
from .spansh import SpanshGalaxyDumpMapper, SpanshRestMapper


class VendorMapper(Protocol):
    """Protocol for pure bidirectional `(provider, endpoint)` mappers."""

    def to_vendor(self, source: Any) -> Any: ...
    def from_vendor(self, payload: Any) -> Any: ...


def build_default_mappers() -> dict[tuple[str, str], VendorMapper]:
    """Return default `(provider, endpoint) -> VendorMapper` registry."""
    return {
        ("eddn", "journal"): EddnJournalMapper(),
        ("inara", "inapi_v1"): InaraV1Mapper(),
        ("spansh", "galaxy_dump"): SpanshGalaxyDumpMapper(),
        ("spansh", "get_body_id64_response"): SpanshRestMapper("get_body_id64_response"),
        ("spansh", "get_system_id64_response"): SpanshRestMapper("get_system_id64_response"),
        ("spansh", "post_exobiology_route_response"): SpanshRestMapper(
            "post_exobiology_route_response"
        ),
        ("spansh", "post_route_response"): SpanshRestMapper("post_route_response"),
    }
