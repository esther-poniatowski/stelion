"""Domain model of a task: a command of the manifest, run on chosen members of a workspace.

A task names the command of another tool and the members it runs on, so that the code of Stelion
names no such tool. Each argument of the command may name the member it runs on through the
placeholders ``{name}``, ``{path}`` and ``{root}``; a literal brace is written twice.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from string import Formatter

from .bulk import ProjectFilter
from .project import ProjectMetadata

PLACEHOLDERS = ("name", "path", "root")
"""Fields that an argument may name: the member name, the member folder and the workspace root."""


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
class TaskDefinition:
    """A command of the manifest and the members that it runs on."""

    name: str
    """Name of the task, under the key ``tasks`` of the manifest."""
    command: tuple[str, ...]
    """Program and arguments, run without a shell in the folder of each member."""
    description: str = ""
    """Purpose of the task, shown by ``stelion task list``."""
    members: ProjectFilter = field(default_factory=ProjectFilter)
    """Members that the task runs on; every member of the workspace by default."""

    def __post_init__(self) -> None:
        if not self.command:
            raise ValueError(f"Task {self.name!r} has an empty command.")
        check_arguments(self.command)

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
        >>> task = TaskDefinition("show", ("echo", "{name}", "{{x}}"))
        >>> task.arguments_for(ProjectMetadata("alpha", Path("/w/alpha")), Path("/w"))
        ('echo', 'alpha', '{x}')
        """
        values = {"name": member.name, "path": str(member.path), "root": str(root)}
        return tuple(argument.format_map(values) for argument in self.command)
