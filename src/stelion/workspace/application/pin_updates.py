"""Apply a validated plan through the owner of each declaration file."""

import json
from dataclasses import dataclass
from pathlib import Path

from ..domain.manifest import WorkspaceManifest
from ..domain.pins import PlannedRaise
from ..exceptions import WorkspaceError
from .pin_reports import read_pins
from .pins import run_owner
from .protocols import CommandRunner


@dataclass(frozen=True)
class RaiseResult:
    """Verified updates and the remaining work after the first failed write."""

    applied: tuple[PlannedRaise, ...]
    failed: tuple[PlannedRaise, ...] = ()
    pending: tuple[PlannedRaise, ...] = ()
    error: str = ""


def _batches(
    manifest: WorkspaceManifest, plan: tuple[PlannedRaise, ...]
) -> list[list[PlannedRaise]]:
    """Check all command bindings and group changes to a file before any edits."""
    batches: dict[Path, list[PlannedRaise]] = {}
    for change in plan:
        pin = change.pin
        reader = manifest.dependencies.pin_readers[pin.pin_type]
        if not reader.raise_command:
            raise WorkspaceError(f"{pin.member.name}: no raise command for {pin.pin_type}")
        path = (pin.member.path / pin.file).resolve()
        batch = batches.setdefault(path, [])
        if batch and (batch[0].pin.pin_type != pin.pin_type or batch[0].pin.member != pin.member):
            raise WorkspaceError(f"Overlapping owners for {path}")
        batch.append(change)
    return list(batches.values())


def _apply_batch(
    manifest: WorkspaceManifest, batch: list[PlannedRaise], runner: CommandRunner
) -> None:
    """Send all preconditions together and verify the resulting declarations."""
    first = batch[0].pin
    reader = manifest.dependencies.pin_readers[first.pin_type]
    request = {
        "version": 1,
        "raises": [
            {
                "file": str(change.pin.file),
                "locator": change.pin.locator,
                "resource": change.pin.resource,
                "observed": change.pin.commit,
                "target": change.target,
            }
            for change in batch
        ],
    }
    args = reader.arguments(reader.raise_command, first.member, manifest.manifest_dir)
    run_owner(runner, first.member, (*args, json.dumps(request)))
    read = reader.arguments(reader.read, first.member, manifest.manifest_dir)
    observed = read_pins(run_owner(runner, first.member, read), first.member, first.pin_type)
    commits = {(pin.file, pin.locator, pin.resource): pin.commit for pin in observed}
    for change in batch:
        pin = change.pin
        if commits.get((pin.file, pin.locator, pin.resource)) != change.target:
            raise WorkspaceError(f"{pin.member.name}: unverified raise at {pin.file}:{pin.locator}")


def apply_raises(
    manifest: WorkspaceManifest, plan: tuple[PlannedRaise, ...], runner: CommandRunner
) -> RaiseResult:
    """Stop after a failed batch and leave later writes for a fresh plan."""
    batches = _batches(manifest, plan)
    applied: list[PlannedRaise] = []
    for index, batch in enumerate(batches):
        try:
            _apply_batch(manifest, batch, runner)
        except (WorkspaceError, OSError, RuntimeError, ValueError) as exc:
            pending = tuple(change for rest in batches[index + 1 :] for change in rest)
            return RaiseResult(tuple(applied), tuple(batch), pending, str(exc))
        applied.extend(batch)
    return RaiseResult(tuple(applied))
