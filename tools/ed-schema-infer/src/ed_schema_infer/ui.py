"""Progressive CLI checklist and HITL Review Panel rendering."""

from __future__ import annotations

from pathlib import Path

from rich.console import Console
from rich.live import Live
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from ed_schema_infer.infer import InferResult

STAGES: list[tuple[str, str]] = [
    ("load", "Locate snapshot & provider rules"),
    ("stream", "Stream records (orjson + genson + saturation)"),
    ("validate", "Validate Draft-07 schema (INV-SCH-01)"),
    ("write", "Write schema & gated value profile"),
    ("hitl", "Prepare HITL review summary"),
]


class ProgressiveChecklist:
    """Renders a live progressive checklist on TTYs or plain lines in non-TTY."""

    def __init__(self, console: Console, title: str) -> None:
        self.console = console
        self.title = title
        self.states: dict[str, str] = {stage_id: "pending" for stage_id, _ in STAGES}
        self._live: Live | None = None

    def __enter__(self) -> ProgressiveChecklist:
        if self.console.is_terminal:
            self._live = Live(self._render(), console=self.console, refresh_per_second=8)
            self._live.__enter__()
        else:
            self.console.print(f"=== {self.title} ===")
        return self

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        if self._live is not None:
            self._live.update(self._render())
            self._live.__exit__(exc_type, exc, tb)

    def update(self, stage_id: str, state: str) -> None:
        """Update stage status (`pending`, `running`, `done`) and refresh display."""
        self.states[stage_id] = state
        if self._live is not None:
            self._live.update(self._render())
        elif state in {"running", "done"}:
            label = dict(STAGES).get(stage_id, stage_id)
            tag = "[DONE]" if state == "done" else "[RUN ]"
            self.console.print(f"  {tag} {label}")

    def _render(self) -> Panel:
        lines = Text()
        for idx, (stage_id, label) in enumerate(STAGES):
            state = self.states.get(stage_id, "pending")
            if state == "done":
                lines.append("  ✓ ", style="dim green")
                lines.append(label, style="dim strike")
            elif state == "running":
                lines.append("  ▸ ", style="bold cyan")
                lines.append(label, style="bold white")
            else:
                lines.append("  ○ ", style="dim")
                lines.append(label, style="dim")
            if idx < len(STAGES) - 1:
                lines.append("\n")
        return Panel(lines, title=f"[bold]{self.title}[/bold]", border_style="cyan")


def print_hitl_panel(console: Console, repo_root: Path, results: list[InferResult]) -> None:
    """Print structured HITL Review Panel with artifacts, metrics, and operator instructions."""
    table = Table(show_header=True, header_style="bold magenta", expand=True)
    table.add_column("Target", style="cyan")
    table.add_column("Rows / Paths")
    table.add_column("Saturated")
    table.add_column("Schema Output")
    table.add_column("Value Profile")

    warnings: list[str] = []
    for res in results:
        sat = res.saturation
        sat_label = (
            f"yes ({sat.rows_since_new_path}/{sat.window})"
            if sat.saturated
            else f"no ({sat.rows_since_new_path}/{sat.window})"
        )
        schema_rel = str(res.schema_path.relative_to(repo_root)) if res.schema_path else "-"
        profile_rel = (
            str(res.profile_path.relative_to(repo_root))
            if res.profile_path
            else f"skipped ({res.profile_skipped_reason})"
        )
        table.add_row(
            f"{res.provider}.{res.endpoint}",
            f"{sat.row_count} / {sat.unique_paths}",
            sat_label,
            schema_rel,
            profile_rel,
        )
        for w in res.warnings:
            warnings.append(f"[{res.provider}.{res.endpoint}] {w}")

    console.print(table)

    instructions = [
        "1. Inspect each emitted schema in schemas/<provider>/<endpoint>.json "
        "(verify required fields, nullable types, and sparse doc types).",
        "2. To lock manual edits against re-inference (INV-DET-06), set "
        '"x-ed-curated": true in the schema or add <endpoint>.override.json.',
        "3. Once reviewed and approved (INV-SCH-02), run: uv run ed-dto-compile build",
    ]
    if warnings:
        instructions.append("")
        instructions.append("Warnings:")
        instructions.extend(f"  - {w}" for w in warnings)

    console.print(
        Panel(
            "\n".join(instructions),
            title="HITL Review Required (INV-SCH-02)",
            border_style="yellow",
        )
    )
