"""Validation gate for rules/providers.yaml (ENF-SDD-11)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

PROVIDERS_REL = "rules/providers.yaml"


class TranslationGateError(ValueError):
    """Raised when rules/providers.yaml fails structural validation."""


def load_and_validate_sources(repo_root: Path) -> dict[str, Any]:
    """Load and validate rules/providers.yaml sources and endpoints."""
    rules_path = repo_root / PROVIDERS_REL
    if not rules_path.is_file():
        raise TranslationGateError(f"Missing {PROVIDERS_REL}")

    data = yaml.safe_load(rules_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("sources"), dict):
        raise TranslationGateError(f"{PROVIDERS_REL} must contain a top-level 'sources' mapping.")

    sources: dict[str, Any] = data["sources"]
    if not sources:
        raise TranslationGateError(f"{PROVIDERS_REL} 'sources' mapping must not be empty.")

    for prov_id, prov_cfg in sources.items():
        if not isinstance(prov_cfg, dict):
            raise TranslationGateError(f"Source '{prov_id}' must be a mapping.")
        endpoints = prov_cfg.get("endpoints")
        if not isinstance(endpoints, dict) or not endpoints:
            raise TranslationGateError(f"Source '{prov_id}' must define non-empty 'endpoints'.")
        for ep_id, ep_cfg in endpoints.items():
            if not isinstance(ep_cfg, dict):
                raise TranslationGateError(f"Endpoint '{prov_id}.{ep_id}' must be a mapping.")
            for required_key in ("kind", "adapter", "acquisition_mode"):
                if not ep_cfg.get(required_key):
                    raise TranslationGateError(
                        f"Endpoint '{prov_id}.{ep_id}' missing required key '{required_key}'."
                    )
    return sources
