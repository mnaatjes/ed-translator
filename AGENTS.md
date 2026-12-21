# AGENTS.md — `ed-translator`

Zero-I/O, hexagonal Python library for bidirectional schema translation and normalization between canonical `ed-models` / `GameState` types and third-party Elite Dangerous APIs (`EDDN`, `Inara`, `Spansh`, `EDSM`, `Frontier CAPI`).

## 1. Runtime Facade (`src/ed_translator/`)

* **Import:** `from ed_translator import EdTranslator, TranslationError, create_translator`
* **Instantiate:** `translator = create_translator()` (stateless, thread-safe, zero network/disk I/O)
* **Methods:**
  * `translator.to_vendor(source: Dataclass | Mapping[str, Any], provider: str, endpoint: str) -> dict[str, Any]`
  * `translator.from_vendor(payload: Dataclass | Mapping[str, Any], provider: str, endpoint: str) -> dict[str, Any]`
  * `translator.supported_targets() -> tuple[tuple[str, str], ...]`
* **Parameter Rules:** Raw JSON `str`/`bytes` are **not** accepted; callers must parse wire JSON (`orjson.loads()` / `response.json()`) first. Unsupported types, unknown targets, or missing required fields raise `TranslationError` (`provider`, `endpoint`, `field`, `reason`).
* **Active Targets:** `("eddn", "journal")`, `("inara", "inapi_v1")`, `("spansh", "galaxy_dump")`, `("spansh", "get_body_id64_response")`, `("spansh", "get_system_id64_response")`, `("spansh", "post_exobiology_route_response")`, `("spansh", "post_route_response")`.

## 2. Build-Time CLIs (`tools/`)

Operate via `uv run`:

* **`ed-api-sync`:** `pull --provider <p> --endpoint <e> [--max-rows N]`, `verify`, `status` — stages `.json`/`.jsonl` snapshots into gitignored `.local/data/snapshots/` (`0o444`, `INV-TOP-02`, `INV-STG-06`).
* **`ed-schema-infer`:** `build [--provider <p>] [--endpoint <e>] [--non-interactive]`, `approve --provider <p> --endpoint <e>`, `check`, `status` — infers Draft-07 schemas into `schemas/` (`INV-SCH-01`, `INV-DET-06`).
* **`ed-dto-compile`:** `build [--provider <p>]`, `check`, `status` — compiles `"x-ed-curated": true` schemas (`INV-SCH-02`) into `src/ed_translator/_generated/dtos/` via `ed-schema`.
* **`ed-translation-compile`:** `build`, `check`, `status` — generates `docs/reference/derived/` catalogs from `rules/providers.yaml`.

## 3. Verification & Quality Gates

Run before committing:

```bash
uv run python scripts/verify.py
uv run pytest tools/ed-api-sync/tests/ tools/ed-schema-infer/tests/ tools/ed-dto-compiler/tests/
```

## 4. Architectural Invariants (Do Not Violate)

* **Zero Runtime I/O:** `src/ed_translator/` never performs HTTP calls or filesystem writes (`ed-transport` / `ed-connectors` handle I/O).
* **Zero Wheel Leakage (`INV-BND-03`):** Never import `tools/*` or `ed-schema` inside `src/ed_translator/` or add them to root `pyproject.toml` runtime dependencies.
* **Hexagonal Boundaries:** Enforced by `.importlinter` and `tests/architecture/test_boundaries.py` (`core/domain/` dataclasses require `__post_init__`; driving ports inherit `DrivingPort`; use cases start with an imperative verb and end with `UseCase`).
* **Docs Index:** See `docs/reference/translator_api.md` (runtime API), `docs/reference/cli_commands.md` (CLIs), and `architecture/adr/` (decisions).
