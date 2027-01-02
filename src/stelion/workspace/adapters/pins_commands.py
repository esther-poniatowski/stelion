"""Check workspace declarations and apply configured raises through their owners."""

from pathlib import Path

import typer

from ..composition import create_services, raise_workspace_pins, scan_workspace_pins
from ..domain.pins import PlannedRaise
from ..exceptions import WorkspaceError
from ._cli_common import load_settings, opt_config, opt_root

app = typer.Typer(no_args_is_help=True, help="Compare dependency pins across workspace members.")


@app.command("check")
def pins_check(
    root: Path | None = opt_root,
    config: Path | None = opt_config,
) -> None:
    """Report divergent pins, changed copies and planned raises without writing files."""
    _location, manifest = load_settings(root, config)
    try:
        scan = scan_workspace_pins(manifest, create_services(), check_copies=True)
    except WorkspaceError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(1) from exc
    for resource, pins in sorted(scan.graph().divergent_pins().items()):
        typer.echo(resource)
        for pin in pins:
            name = f" ({pin.dependency})" if pin.dependency != resource else ""
            typer.echo(f"  {pin.dependent} {pin.source_declaration} {pin.commit}{name}")
    for finding in scan.copies:
        typer.echo(f"copy {finding}")
    errors = list(scan.copy_errors)
    try:
        plan = scan.plan(manifest)
    except WorkspaceError as exc:
        errors.append(str(exc))
        plan = ()
    for change in plan:
        _report_raise("planned", change)
    if errors:
        for error in errors:
            typer.echo(error, err=True)
        raise typer.Exit(1)


@app.command("raise")
def pins_raise(
    root: Path | None = opt_root,
    config: Path | None = opt_config,
) -> None:
    """Apply the changes authorized by alignment and report the verified outcomes."""
    _location, manifest = load_settings(root, config)
    try:
        result = raise_workspace_pins(manifest, create_services())
    except WorkspaceError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(1) from exc
    for status, changes in (
        ("applied", result.applied),
        ("failed", result.failed),
        ("unverified", result.unverified),
        ("pending", result.pending),
    ):
        for change in changes:
            _report_raise(status, change)
    if result.error:
        typer.echo(result.error, err=True)
        raise typer.Exit(1)


def _report_raise(status: str, change: PlannedRaise) -> None:
    """Identify the declaration and its observed and target commits."""
    pin = change.pin
    typer.echo(
        f"{status} {pin.member.name} {pin.source_declaration} "
        f"{pin.resource} {pin.commit} -> {change.target}"
    )
