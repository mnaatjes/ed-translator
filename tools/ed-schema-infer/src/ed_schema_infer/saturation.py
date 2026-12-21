"""Structural path saturation tracking for streaming JSON Schema inference."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


def flatten_paths(obj: Any, prefix: str = "") -> set[str]:
    """Return flattened dot/bracket JSON paths present in `obj`."""
    paths: set[str] = set()
    if isinstance(obj, dict):
        for key, value in obj.items():
            child = f"{prefix}.{key}" if prefix else str(key)
            paths.add(child)
            paths.update(flatten_paths(value, child))
    elif isinstance(obj, list):
        item_prefix = f"{prefix}[]" if prefix else "[]"
        for item in obj:
            paths.update(flatten_paths(item, item_prefix))
    elif prefix:
        paths.add(prefix)
    return paths


@dataclass(frozen=True)
class SaturationReport:
    """Summary of structural path saturation across a streamed snapshot."""

    row_count: int
    unique_paths: int
    rows_since_new_path: int
    window: int
    saturated: bool
    warning: str | None = None


class SaturationTracker:
    """Tracks unique JSON paths and consecutive rows without new path discovery."""

    def __init__(self, window: int = 200) -> None:
        if window < 1:
            raise ValueError("saturation window must be >= 1")
        self.window = window
        self.seen_paths: set[str] = set()
        self.row_count = 0
        self.rows_since_new_path = 0
        self.saturated = False

    def observe(self, record: Any) -> int:
        """Observe one record and return the number of newly discovered paths."""
        self.row_count += 1
        record_paths = flatten_paths(record)
        new_paths = record_paths - self.seen_paths
        if new_paths:
            self.seen_paths.update(new_paths)
            self.rows_since_new_path = 0
        else:
            self.rows_since_new_path += 1
            if self.rows_since_new_path >= self.window:
                self.saturated = True
        return len(new_paths)

    def report(self) -> SaturationReport:
        """Build final saturation report with optional early-EOF warning."""
        warning: str | None = None
        if self.row_count == 0:
            warning = "No records observed; schema structure could not be verified."
        elif not self.saturated:
            warning = (
                f"Reached EOF after {self.row_count} rows with "
                f"rows_since_new_path={self.rows_since_new_path} (< window={self.window}); "
                "sample may not cover all nested object trees."
            )
        return SaturationReport(
            row_count=self.row_count,
            unique_paths=len(self.seen_paths),
            rows_since_new_path=self.rows_since_new_path,
            window=self.window,
            saturated=self.saturated,
            warning=warning,
        )
