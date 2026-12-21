"""Auto-generated Python dataclasses synthesized by ed-schema."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class SpanshGet_results_job_responseDTO:
    """Data transfer object for SpanshGet_results_job_responseDTO."""

    created_at: Any
    job: Any
    parameters: dict[str, Any]
    result: Any
    state: str
    status: str
    updated_at: Any


__all__ = ("SpanshGet_results_job_responseDTO",)
