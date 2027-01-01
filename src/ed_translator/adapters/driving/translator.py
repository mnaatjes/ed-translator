"""Public driving adapter facade for ed-translator."""

from __future__ import annotations

from typing import Any

from ..._generated.dtos.eddn.journal import EddnJournalHeaderDTO
from ...core.ports.driving.translator_port import (
    TranslateFromVendorPort,
    TranslateToVendorPort,
    TranslationQueryPort,
)

SUPPORTED_HEADER_DTO = EddnJournalHeaderDTO


class EdTranslator:
    """Stateless, thread-safe public facade for bidirectional Elite Dangerous translation."""

    def __init__(
        self,
        *,
        outbound: TranslateToVendorPort,
        inbound: TranslateFromVendorPort,
        query: TranslationQueryPort,
    ) -> None:
        self._outbound = outbound
        self._inbound = inbound
        self._query = query

    def to_vendor(self, source: Any, provider: str, endpoint: str) -> Any:
        """Translate canonical `ed-models` / `GameState` into a vendor payload."""
        return self._outbound.translate_to_vendor(source, provider, endpoint)

    def from_vendor(self, payload: Any, provider: str, endpoint: str) -> Any:
        """Translate a vendor DTO or payload into canonical form."""
        return self._inbound.translate_from_vendor(payload, provider, endpoint)

    def supported_targets(self) -> tuple[tuple[str, str], ...]:
        """Return sorted `(provider, endpoint)` pairs supported by this translator."""
        return self._query.supported_targets()
