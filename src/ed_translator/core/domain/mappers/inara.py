"""Pure bidirectional mapper for Inara API v1 events."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import asdict, dataclass, is_dataclass
from typing import Any

from ..exceptions import TranslationError
from ..normalizers import normalize_timestamp, require_field

PROVIDER = "inara"
ENDPOINT = "inapi_v1"


@dataclass(frozen=True)
class InaraV1Mapper:
    """Maps canonical event/commander payloads <-> Inara inapi/v1 event dicts."""

    def __post_init__(self) -> None:
        pass

    def to_vendor(self, source: Any) -> dict[str, Any]:
        """Translate canonical event dict/dataclass into an Inara event item."""
        data = asdict(source) if is_dataclass(source) and not isinstance(source, type) else source
        if not isinstance(data, Mapping):
            raise TranslationError(
                f"Expected mapping or dataclass, got {type(source).__name__}",
                provider=PROVIDER,
                endpoint=ENDPOINT,
            )

        event_name = require_field(data, "eventName", provider=PROVIDER, endpoint=ENDPOINT)
        raw_ts = require_field(data, "eventTimestamp", provider=PROVIDER, endpoint=ENDPOINT)
        timestamp = normalize_timestamp(
            str(raw_ts),
            provider=PROVIDER,
            endpoint=ENDPOINT,
            field="eventTimestamp",
        )
        event_data = data.get("eventData", {})
        if not isinstance(event_data, Mapping):
            raise TranslationError(
                "Inara 'eventData' must be a mapping",
                provider=PROVIDER,
                endpoint=ENDPOINT,
                field="eventData",
            )
        return {
            "eventName": str(event_name),
            "eventTimestamp": timestamp,
            "eventData": dict(event_data),
        }

    def from_vendor(self, payload: Any) -> dict[str, Any]:
        """Normalize an inbound Inara event payload into canonical dict form."""
        data = (
            asdict(payload) if is_dataclass(payload) and not isinstance(payload, type) else payload
        )
        if not isinstance(data, Mapping):
            raise TranslationError(
                f"Expected mapping or dataclass, got {type(payload).__name__}",
                provider=PROVIDER,
                endpoint=ENDPOINT,
            )
        event_name = require_field(data, "eventName", provider=PROVIDER, endpoint=ENDPOINT)
        out = dict(data)
        out["eventName"] = str(event_name)
        if "eventTimestamp" in out and out["eventTimestamp"] is not None:
            out["eventTimestamp"] = normalize_timestamp(
                str(out["eventTimestamp"]),
                provider=PROVIDER,
                endpoint=ENDPOINT,
                field="eventTimestamp",
            )
        return out
