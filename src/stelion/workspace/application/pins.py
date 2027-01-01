"""Inspect pins on demand and plan changes from the physical declarations."""

from dataclasses import dataclass
from pathlib import Path

from ..domain.dependency import DependencyGraph
from ..domain.manifest import WorkspaceManifest
from ..domain.pins import Pin, PlannedRaise
from ..domain.project import ProjectInventory, ProjectMetadata
from ..exceptions import WorkspaceError
from .bulk import select_projects
from .pin_reports import read_copies, read_pins
from .pin_scope import pin_subjects
from .protocols import CommandRunner, SubmoduleReader


@dataclass(frozen=True)
class PinScan:
    """Physical declarations and optional copy findings from one completed scan."""

    pins: tuple[Pin, ...]
    copies: tuple[str, ...]

    def graph(self) -> DependencyGraph:
        """Expose the evidence before manual assertions replace graph edges."""
        return DependencyGraph(detected=tuple(pin.edge() for pin in self.pins))

    def plan(self, manifest: WorkspaceManifest) -> tuple[PlannedRaise, ...]:
        """Require evidence for every selected member before planning any writes."""
        changes: list[PlannedRaise] = []
        for resource, policy in manifest.alignment.items():
            for member in policy.members:
                matches = [
                    pin
                    for pin in self.pins
                    if pin.member.name == member and pin.resource == resource
                ]
                if not matches:
                    raise WorkspaceError(f"{member}: no declaration for {resource}")
                changes.extend(
                    PlannedRaise(pin, policy.version)
                    for pin in matches
                    if pin.commit != policy.version
                )
        return tuple(changes)


def run_owner(runner: CommandRunner, member: ProjectMetadata, command: tuple[str, ...]) -> str:
    """Capture a successful owner response or identify the failed invocation."""
    try:
        result = runner.run(command, member.path)
    except (OSError, UnicodeError, ValueError) as exc:
        raise WorkspaceError(f"{member.name}: {exc}") from exc
    if result.return_code:
        detail = result.stderr.strip() or result.stdout.strip()
        raise WorkspaceError(f"{member.name}: command exited {result.return_code}: {detail}")
    return result.stdout


def inspect_pins(
    manifest: WorkspaceManifest,
    inventory: ProjectInventory,
    submodules: SubmoduleReader,
    runner: CommandRunner,
    *,
    check_copies: bool = False,
) -> PinScan:
    """Acquire one report per selected consumer and pin type, outside generic discovery."""
    readers = manifest.dependencies.pin_readers
    if not readers:
        raise WorkspaceError("Incomplete pin coverage: no pin reader is configured.")
    subjects = pin_subjects(manifest, inventory, submodules)
    declarations: dict[tuple[Path, str], Pin] = {}
    copies = []
    for pin_type, reader in readers.items():
        members = select_projects(subjects, reader.members)
        for member in members:
            try:
                command = reader.arguments(reader.read, member, manifest.manifest_dir)
                output = run_owner(runner, member, command)
                for pin in read_pins(output, member, pin_type):
                    key = ((member.path / pin.file).resolve(), pin.locator)
                    if key in declarations:
                        raise ValueError(f"Duplicate declaration: {pin.file}:{pin.locator}")
                    declarations[key] = pin
                if check_copies and reader.copies:
                    command = reader.arguments(reader.copies, member, manifest.manifest_dir)
                    copies.extend(read_copies(run_owner(runner, member, command), member))
            except (ValueError, OSError, RuntimeError, WorkspaceError) as exc:
                raise WorkspaceError(
                    f"Incomplete pin coverage for {member.name} ({pin_type}): {exc}"
                ) from exc
    return PinScan(tuple(declarations.values()), tuple(copies))
