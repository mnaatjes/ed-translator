"""Stateless use-case interactor for bidirectional vendor translation."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from ..domain.exceptions import TranslationError
from ..domain.mappers import VendorMapper


class ExecuteTranslationUseCase:
    """Orchestrates `(provider, endpoint)` lookup and strict mapping execution."""

    def __init__(self, mappers: Mapping[tuple[str, str], VendorMapper]) -> None:
        self._mappers = dict(mappers)

    def _resolve(self, provider: str, endpoint: str) -> VendorMapper:
        key = (provider, endpoint)
        mapper = self._mappers.get(key)
        if mapper is None:
            raise TranslationError(
                f"Unsupported translation target {provider}.{endpoint}",
                provider=provider,
                endpoint=endpoint,
            )
        return mapper

    def translate_to_vendor(self, source: Any, provider: str, endpoint: str) -> Any:
        """Translate canonical `source` into `(provider, endpoint)` vendor payload."""
        return self._resolve(provider, endpoint).to_vendor(source)

    def translate_from_vendor(self, payload: Any, provider: str, endpoint: str) -> Any:
        """Translate `(provider, endpoint)` vendor `payload` into canonical form."""
        return self._resolve(provider, endpoint).from_vendor(payload)

    def supported_targets(self) -> tuple[tuple[str, str], ...]:
        """Return sorted `(provider, endpoint)` pairs supported by this instance."""
        return tuple(sorted(self._mappers))
