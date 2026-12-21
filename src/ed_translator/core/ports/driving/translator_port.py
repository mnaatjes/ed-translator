"""Driving port protocols for bidirectional runtime translation."""

from __future__ import annotations

from typing import Any, Protocol, runtime_checkable

from ..base import DrivingPort


@runtime_checkable
class TranslateToVendorPort(DrivingPort, Protocol):
    """Outbound translation from canonical ed-models / GameState to a vendor DTO."""

    def translate_to_vendor(self, source: Any, provider: str, endpoint: str) -> Any:
        """Translate `source` into the target `(provider, endpoint)` vendor DTO."""
        ...


@runtime_checkable
class TranslateFromVendorPort(DrivingPort, Protocol):
    """Inbound translation from a vendor DTO or payload to canonical ed-models."""

    def translate_from_vendor(self, payload: Any, provider: str, endpoint: str) -> Any:
        """Translate `payload` from `(provider, endpoint)` into canonical ed-models."""
        ...


@runtime_checkable
class TranslationQueryPort(DrivingPort, Protocol):
    """Query supported `(provider, endpoint)` translation pairs."""

    def supported_targets(self) -> tuple[tuple[str, str], ...]:
        """Return sorted `(provider, endpoint)` pairs supported by the translator."""
        ...
