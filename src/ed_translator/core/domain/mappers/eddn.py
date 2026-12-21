"""Pure bidirectional mapper for EDDN journal messages."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import asdict, dataclass, is_dataclass
from typing import Any

from ..exceptions import TranslationError
from ..normalizers import normalize_coords, normalize_timestamp, require_field

PROVIDER = "eddn"
ENDPOINT = "journal"

DISALLOWED_KEYS = frozenset({"Localised", "StarPosFromSoftware"})


@dataclass(frozen=True)
class EddnJournalMapper:
    """Maps canonical journal event payloads <-> EDDN journal wire dicts."""

    def __post_init__(self) -> None:
        pass

    def to_vendor(self, source: Any) -> dict[str, Any]:
        """Translate canonical event/dict into an EDDN journal message payload."""
        data = asdict(source) if is_dataclass(source) and not isinstance(source, type) else source
        if not isinstance(data, Mapping):
            raise TranslationError(
                f"Expected mapping or dataclass, got {type(source).__name__}",
                provider=PROVIDER,
                endpoint=ENDPOINT,
            )

        event = require_field(data, "event", provider=PROVIDER, endpoint=ENDPOINT)
        timestamp = normalize_timestamp(
            str(require_field(data, "timestamp", provider=PROVIDER, endpoint=ENDPOINT)),
            provider=PROVIDER,
            endpoint=ENDPOINT,
        )
        system = require_field(data, "StarSystem", provider=PROVIDER, endpoint=ENDPOINT)
        coords = normalize_coords(
            require_field(data, "StarPos", provider=PROVIDER, endpoint=ENDPOINT),
            provider=PROVIDER,
            endpoint=ENDPOINT,
            field="StarPos",
        )

        message: dict[str, Any] = {
            k: v for k, v in data.items() if not any(k.endswith(bad) for bad in DISALLOWED_KEYS)
        }
        message["event"] = str(event)
        message["timestamp"] = timestamp
        message["StarSystem"] = str(system)
        message["StarPos"] = coords
        return message

    def from_vendor(self, payload: Any) -> dict[str, Any]:
        """Normalize an inbound EDDN journal message into canonical dict form."""
        data = (
            asdict(payload) if is_dataclass(payload) and not isinstance(payload, type) else payload
        )
        if not isinstance(data, Mapping):
            raise TranslationError(
                f"Expected mapping or dataclass, got {type(payload).__name__}",
                provider=PROVIDER,
                endpoint=ENDPOINT,
            )

        msg = data.get("message", data)
        if not isinstance(msg, Mapping):
            raise TranslationError(
                "EDDN payload 'message' must be a mapping",
                provider=PROVIDER,
                endpoint=ENDPOINT,
                field="message",
            )

        event = require_field(msg, "event", provider=PROVIDER, endpoint=ENDPOINT)
        timestamp = normalize_timestamp(
            str(require_field(msg, "timestamp", provider=PROVIDER, endpoint=ENDPOINT)),
            provider=PROVIDER,
            endpoint=ENDPOINT,
        )
        out = dict(msg)
        out["event"] = str(event)
        out["timestamp"] = timestamp
        if "StarPos" in out and out["StarPos"] is not None:
            out["StarPos"] = normalize_coords(
                out["StarPos"],
                provider=PROVIDER,
                endpoint=ENDPOINT,
                field="StarPos",
            )
        return out
