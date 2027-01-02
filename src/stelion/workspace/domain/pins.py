"""Pin declarations and the workspace policy that selects their target commits."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from .bulk import ProjectFilter
from .dependency import DependencyEdge, DependencyKind, DependencyMechanism, EdgeProvenance
from .job import check_arguments, expand_arguments
from .project import ProjectMetadata


def exact_commit(value: str) -> str:
    """Normalize a full commit identifier and reject tags, branches and abbreviations."""
    if not re.fullmatch(r"[a-fA-F0-9]{40}|[a-fA-F0-9]{64}", value):
        raise ValueError(f"Expected a full commit identifier, got {value!r}.")
    return value.lower()


@dataclass(frozen=True)
class PinReader:
    """Commands for one pin type, restricted to the selected graph subjects."""

    read: tuple[str, ...]
    members: ProjectFilter = ProjectFilter()
    copies: tuple[str, ...] = ()
    raise_command: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.read:
            raise ValueError("A pin reader requires a nonempty read command.")
        for command in (self.read, self.copies, self.raise_command):
            if command:
                if not command[0].strip():
                    raise ValueError("A pin command requires a program.")
                check_arguments(command)

    def arguments(
        self, command: tuple[str, ...], member: ProjectMetadata, root: Path
    ) -> tuple[str, ...]:
        """Expand the job fields without a shell or the log lifecycle of a job."""
        return expand_arguments(command, member, root)


@dataclass(frozen=True)
class Alignment:
    """Target commit for one resource in explicitly selected repositories."""

    version: str
    members: tuple[str, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "version", exact_commit(self.version))
        if not self.members or any(not name.strip() for name in self.members):
            raise ValueError("Alignment requires nonempty member names.")
        if len(set(self.members)) != len(self.members):
            raise ValueError("Alignment repeats a member name.")


@dataclass(frozen=True)
class Pin:
    """One physical declaration, prior to any manual graph override."""

    member: ProjectMetadata
    pin_type: str
    resource: str
    dependency: str
    commit: str
    file: Path
    locator: str
    kind: DependencyKind

    @property
    def declaration(self) -> tuple[Path, str]:
        """Identify one physical entry even when two paths refer to the same file."""
        return (self.member.path / self.file).resolve(), self.locator

    @property
    def source_declaration(self) -> str:
        """Escape the file component so the first colon always separates the locator."""
        filename = str(self.file).replace("%", "%25").replace(":", "%3A")
        return f"{filename}:{self.locator}"

    def edge(self) -> DependencyEdge:
        """Preserve the declaration and its resource identity in the graph."""
        return DependencyEdge(
            dependent=self.member.name,
            dependency=self.dependency,
            kind=self.kind,
            mechanism=DependencyMechanism.PIN,
            source_declaration=self.source_declaration,
            version_policy="pinned_commit",
            optional=False,
            provenance=EdgeProvenance.AUTOMATIC,
            commit=self.commit,
            resource=self.resource,
            pin_type=self.pin_type,
        )


@dataclass(frozen=True)
class PlannedRaise:
    """One change to a declaration, possibly sharing a write with other changes."""

    pin: Pin
    target: str
