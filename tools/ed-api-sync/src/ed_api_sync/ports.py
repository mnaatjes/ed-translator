"""Port contracts and immutable DTOs for ed-api-sync."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol


@dataclass(frozen=True)
class EndpointSpec:
    """Declarative endpoint specification from rules/providers.yaml."""

    provider: str
    endpoint: str
    kind: str
    adapter: str
    acquisition_mode: str
    url: str


@dataclass(frozen=True)
class StagedPayload:
    """Normalized acquisition output ready for atomic staging."""

    filename: str
    content: bytes
    row_count: int
    raw_path: Path | None = None


class AcquisitionAdapterPort(Protocol):
    """Port implemented by all ed-api-sync acquisition adapters."""

    def fetch(
        self,
        spec: EndpointSpec,
        raw_dir: Path,
        *,
        max_rows: int = 1000,
    ) -> StagedPayload:
        """Acquire and normalize a source into .json or .jsonl bytes."""
        ...
