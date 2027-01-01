"""Domain model of a job: a command of the manifest, run on chosen members of a workspace.

A job names the command of another tool and the members it runs on, so that the code of Stelion
names no such tool. Each argument of the command may name the member it runs on through the
placeholders ``{name}``, ``{path}`` and ``{root}``; a literal brace is written twice. A job may
also declare the exit statuses by which its command succeeds, and the log that its command writes
for each member, named through the same placeholders.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from string import Formatter

from .bulk import ProjectFilter
from .project import ProjectMetadata

PLACEHOLDERS = ("name", "path", "root")
"""Fields that an argument may name: the member name, the member folder and the workspace root."""

DEFAULT_EXIT_CODES = frozenset({0})
"""Exit statuses by which the command of a job succeeds when the job declares none."""


def check_arguments(arguments: tuple[str, ...]) -> None:
    """Raise ``ValueError`` unless each argument names only the fields of :data:`PLACEHOLDERS`.

    Parameters
    ----------
    arguments : tuple[str, ...]
        Arguments of a command, before their fields are replaced.

    Raises
    ------
    ValueError
        If an argument holds an unbalanced brace, an unknown field, a conversion or a format.

    Examples
    --------
    >>> check_arguments(("tool", "--root", "{path}", "{{literal}}"))
    >>> check_arguments(("{member}",))
    Traceback (most recent call last):
    ...
    ValueError: Argument '{member}': unknown field 'member'; the fields are name, path, root.
    """
    for argument in arguments:
        try:
            parsed = list(Formatter().parse(argument))
        except ValueError as exc:
            raise ValueError(f"Argument {argument!r} holds an unbalanced brace.") from exc
        for _literal, field_name, spec, conversion in parsed:
            if field_name is None:
                continue
            if field_name not in PLACEHOLDERS:
                known = ", ".join(PLACEHOLDERS)
                raise ValueError(
                    f"Argument {argument!r}: unknown field {field_name!r};"
                    f" the fields are {known}."
                )
            if spec or conversion:
                raise ValueError(f"Argument {argument!r} gives a field a conversion or a format.")


@dataclass(frozen=True)
class JobDefinition:
    """A command of the manifest and the members that it runs on."""

    name: str
    """Name of the job, under the key ``jobs`` of the manifest."""
    command: tuple[str, ...]
    """Program and arguments, run without a shell in the folder of each member."""
    description: str = ""
    """Purpose of the job, shown by ``stelion job list``."""
    members: ProjectFilter = field(default_factory=ProjectFilter)
    """Members that the job runs on; every member of the workspace by default."""
    exit_codes: frozenset[int] = DEFAULT_EXIT_CODES
    """Exit statuses by which the command succeeds on a member, such as ``{0, 1}`` for a checker
    that exits 1 when it reports findings."""
    log: str | None = None
    """Log that the command writes for each member, which may name the fields of
    :data:`PLACEHOLDERS`; a relative path lies in the folder of the member. None when the command
    writes no log that Stelion checks."""

    def __post_init__(self) -> None:
        if not self.command:
            raise ValueError(f"Job {self.name!r} has an empty command.")
        check_arguments(self.command)
        if not self.exit_codes:
            raise ValueError(f"Job {self.name!r} declares no exit status.")
        if self.log is not None:
            if not self.log:
                raise ValueError(f"Job {self.name!r} declares an empty log.")
            check_arguments((self.log,))

    def arguments_for(self, member: ProjectMetadata, root: Path) -> tuple[str, ...]:
        """Return the command with its fields replaced for *member*.

        Parameters
        ----------
        member : ProjectMetadata
            Member that the command runs on.
        root : Path
            Root of the workspace.

        Returns
        -------
        tuple[str, ...]
            Program and arguments, each field replaced by its value.

        Examples
        --------
        >>> job = JobDefinition("show", ("echo", "{name}", "{{x}}"))
        >>> job.arguments_for(ProjectMetadata("alpha", Path("/w/alpha")), Path("/w"))
        ('echo', 'alpha', '{x}')
        """
        return expand_arguments(self.command, member, root)

    def log_for(self, member: ProjectMetadata, root: Path) -> Path | None:
        """Return the log that the command writes for *member*, or None when the job declares none.

        Parameters
        ----------
        member : ProjectMetadata
            Member that the command runs on.
        root : Path
            Root of the workspace.

        Returns
        -------
        Path | None
            The log, its fields replaced; a relative log lies in the folder of the member.

        Examples
        --------
        >>> job = JobDefinition("check", ("check",), log="{root}/build/{name}.sarif")
        >>> job.log_for(ProjectMetadata("alpha", Path("/w/alpha")), Path("/w"))
        PosixPath('/w/build/alpha.sarif')
        >>> JobDefinition("check", ("check",), log="out.sarif").log_for(
        ...     ProjectMetadata("alpha", Path("/w/alpha")), Path("/w"))
        PosixPath('/w/alpha/out.sarif')
        """
        if self.log is None:
            return None
        return member.path / self.log.format_map(_values(member, root))


def expand_arguments(
    command: tuple[str, ...], member: ProjectMetadata, root: Path
) -> tuple[str, ...]:
    """Expand the validated fields of a command, preserving each argument boundary."""
    values = _values(member, root)
    return tuple(argument.format_map(values) for argument in command)


def _values(member: ProjectMetadata, root: Path) -> dict[str, str]:
    """Return the value of each field of :data:`PLACEHOLDERS` for *member*."""
    return {"name": member.name, "path": str(member.path), "root": str(root)}
