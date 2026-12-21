"""Pure domain exception hierarchy for business rule violations."""

from __future__ import annotations


class DomainError(Exception):
    """Base domain exception. All domain errors must inherit from this root."""


class DomainValidationError(DomainError):
    """Raised when an entity or value object fails invariant self-validation."""


class HealthCheckFailedError(DomainError):
    """Raised when an assertive operational health check fails."""


class TranslationError(DomainError):
    """Raised when inbound or outbound translation fails validation or mapping."""

    def __init__(
        self,
        reason: str,
        *,
        provider: str = "",
        endpoint: str = "",
        field: str | None = None,
    ) -> None:
        self.provider = provider
        self.endpoint = endpoint
        self.field = field
        self.reason = reason
        target = f"{provider}.{endpoint}" if provider and endpoint else (provider or "unknown")
        field_part = f" field={field!r}" if field else ""
        super().__init__(f"[{target}{field_part}] {reason}")
