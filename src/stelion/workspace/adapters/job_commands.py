"""Typer commands for the jobs that the manifest of a workspace declares under ``jobs``."""

from __future__ import annotations

import json
import shlex
from pathlib import Path
from typing import Any, Optional

import typer
from rich.console import Console
from rich.markup import escape
from rich.table import Table

from ..composition import run_job
from ..domain.bulk import BulkResult, OutcomeStatus, ProjectFilter, ProjectOutcome
from ..domain.job import JobDefinition
from ..exceptions import JobError, WorkspaceError
from ._cli_common import (
    load_settings,
    opt_config,
    opt_dry_run,
    opt_exclude,
    opt_git_only,
    opt_names,
    opt_pattern,
    opt_root,
    parse_project_filter,
    resolve_workspace,
    stop_with_usage_error,
)

FORMATS = ("text", "json")
"""Formats of the report of ``job run``."""

app = typer.Typer(
    no_args_is_help=True,
    help="Run the jobs of the manifest, each a command on chosen members.",
)
console = Console()
"""Report of a run, on the standard output."""
errors = Console(stderr=True)


@app.command("run")
def job_run(
    name: str = typer.Argument(..., help="Job name, under the key `jobs` of the manifest."),
    names: Optional[str] = opt_names,
    pattern: Optional[str] = opt_pattern,
    git_only: bool = opt_git_only,
    exclude: Optional[str] = opt_exclude,
    dry_run: bool = opt_dry_run,
    output_format: str = typer.Option(
        "text", "--format", help="Report format: `text`, or `json` for one record per member."
    ),
    root: Optional[Path] = opt_root,
    config: Optional[Path] = opt_config,
) -> None:
    """
    Run a job of the manifest in the folder of each of its members.

    The filter options narrow the members that the job declares. The exit status is 0 when the
    command succeeds on every member, 1 when it fails on one or when no member is selected, and 2
    when the job is unknown or the configuration is invalid.
    """
    if output_format not in FORMATS:
        known = ", ".join(FORMATS)
        raise stop_with_usage_error(f"Unknown format {output_format!r}; the formats are {known}.")
    filter_ = parse_project_filter(names, pattern, git_only, exclude)
    ctx, _services = resolve_workspace(root, config)
    try:
        result = run_job(ctx, name, filter_=filter_, dry_run=dry_run)
    except JobError as exc:
        raise stop_with_usage_error(exc) from exc
    except WorkspaceError as exc:
        errors.print(f"[red]Error:[/red] {escape(str(exc))}")
        raise typer.Exit(1) from exc
    if output_format == "json":
        typer.echo(json.dumps(_result_to_dict(name, result, dry_run), indent=2))
    else:
        _print_run(result, dry_run)
    if result.has_errors:
        raise typer.Exit(1)


@app.command("list")
def job_list(
    root: Optional[Path] = opt_root,
    config: Optional[Path] = opt_config,
) -> None:
    """List the jobs of the manifest, with their purposes, commands and members."""
    _location, manifest = load_settings(root, config)
    if not manifest.jobs:
        console.print("The manifest declares no job.")
        return
    table = Table()
    table.add_column("Job")
    table.add_column("Description")
    table.add_column("Command")
    table.add_column("Members")
    for job in manifest.jobs.values():
        table.add_row(
            escape(job.name),
            escape(job.description),
            escape(shlex.join(job.command)),
            escape(_members_text(job)),
        )
    console.print(table)


def _members_text(job: JobDefinition) -> str:
    """State the members that *job* selects, ``all`` when its filter selects every member."""
    filter_: ProjectFilter = job.members
    parts = []
    if filter_.names:
        parts.append("names " + ", ".join(filter_.names))
    if filter_.pattern is not None:
        parts.append(f"pattern {filter_.pattern}")
    if filter_.git_only:
        parts.append("git only")
    if filter_.exclude:
        parts.append("excluding " + ", ".join(filter_.exclude))
    return "; ".join(parts) or "all"


def _print_run(result: BulkResult, dry_run: bool) -> None:
    """Print the output of each member under its name, then the status of each member.

    Parameters
    ----------
    result : BulkResult
        Outcomes of the job.
    dry_run : bool
        Whether the run only planned the commands.
    """
    for outcome in result.outcomes:
        console.rule(escape(outcome.project), align="left")
        if outcome.status == OutcomeStatus.SKIPPED or outcome.run is None:
            console.print(outcome.detail, markup=False, highlight=False)
            continue
        for stream in (outcome.run.stdout, outcome.run.stderr):
            if stream.strip():
                console.print(stream.rstrip("\n"), markup=False, highlight=False)
    title = f"{result.label} (dry run)" if dry_run else result.label
    table = Table(title=escape(title))
    table.add_column("Member")
    table.add_column("Status")
    table.add_column("Exit status", justify="right")
    styles = {
        OutcomeStatus.SUCCESS: "[green]success[/green]",
        OutcomeStatus.SKIPPED: "[dim]skipped[/dim]",
        OutcomeStatus.FAILED: "[red]failed[/red]",
    }
    for outcome in result.outcomes:
        exit_status = outcome.run.exit_status if outcome.run is not None else None
        table.add_row(
            escape(outcome.project),
            styles[outcome.status],
            "" if exit_status is None else str(exit_status),
        )
    console.print(table)
    failed = sum(1 for o in result.outcomes if o.status == OutcomeStatus.FAILED)
    console.print(
        f"{escape(result.label)}: {result.success_count} of {len(result.outcomes)} succeeded"
        + (f", {failed} failed" if failed else "")
    )


def _result_to_dict(name: str, result: BulkResult, dry_run: bool) -> dict[str, Any]:
    """Return the report of a run as JSON-safe primitives, one record per member."""
    return {
        "job": name,
        "dry_run": dry_run,
        "members": [_outcome_to_dict(outcome) for outcome in result.outcomes],
    }


def _outcome_to_dict(outcome: ProjectOutcome) -> dict[str, Any]:
    """Return the record of one member; a dry run gives its planned command and no exit status.

    The detail states why a member was skipped, such as a dry run or a submodule without checkout.
    """
    run = outcome.run
    return {
        "name": outcome.project,
        "path": outcome.path.as_posix(),
        "status": outcome.status.value,
        "arguments": list(run.arguments) if run is not None else None,
        "exit_status": run.exit_status if run is not None else None,
        "stdout": run.stdout if run is not None else "",
        "stderr": run.stderr if run is not None else "",
        "detail": outcome.detail if outcome.status == OutcomeStatus.SKIPPED else "",
    }
