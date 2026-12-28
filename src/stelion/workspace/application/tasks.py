"""Application use-cases for the tasks of a workspace."""

from __future__ import annotations

from ..domain.bulk import ProjectFilter
from ..domain.manifest import WorkspaceManifest
from ..domain.project import ProjectInventory, ProjectMetadata
from ..domain.task import TaskDefinition
from ..exceptions import TaskError, WorkspaceError
from .bulk import select_projects


def find_task(manifest: WorkspaceManifest, name: str) -> TaskDefinition:
    """Return the task *name* of the manifest.

    Parameters
    ----------
    manifest : WorkspaceManifest
        Manifest of the workspace.
    name : str
        Name of the task, under the key ``tasks``.

    Returns
    -------
    TaskDefinition
        The task of that name.

    Raises
    ------
    TaskError
        If the manifest declares no task of that name.
    """
    try:
        return manifest.tasks[name]
    except KeyError:
        known = ", ".join(sorted(manifest.tasks)) or "none"
        raise TaskError(f"Unknown task {name!r}; the tasks of the manifest are: {known}.") from None


def select_task_members(
    inventory: ProjectInventory,
    task: TaskDefinition,
    filter_: ProjectFilter,
) -> tuple[ProjectMetadata, ...]:
    """Return the members of *task* that *filter_* also selects, sorted by name.

    The filter of the command line narrows the members of the task and never adds one, so a
    task declared for some members cannot run on another.

    Parameters
    ----------
    inventory : ProjectInventory
        Every member of the workspace.
    task : TaskDefinition
        Task whose members are selected.
    filter_ : ProjectFilter
        Filter given on the command line.

    Returns
    -------
    tuple[ProjectMetadata, ...]
        Members selected by both filters.

    Raises
    ------
    WorkspaceError
        If a name of either filter is unknown, or if no member passes both filters.
    """
    declared = select_projects(inventory, task.members)
    chosen = {member.name for member in select_projects(inventory, filter_)}
    members = tuple(member for member in declared if member.name in chosen)
    if not members:
        raise WorkspaceError(f"No member of task {task.name!r} matches the given filters.")
    return members
