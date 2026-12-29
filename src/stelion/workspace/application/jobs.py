"""Application use-cases for the jobs of a workspace."""

from __future__ import annotations

from ..domain.bulk import ProjectFilter
from ..domain.manifest import WorkspaceManifest
from ..domain.project import ProjectInventory, ProjectMetadata
from ..domain.job import JobDefinition
from ..exceptions import JobError, WorkspaceError
from .bulk import select_projects


def find_job(manifest: WorkspaceManifest, name: str) -> JobDefinition:
    """Return the job *name* of the manifest.

    Parameters
    ----------
    manifest : WorkspaceManifest
        Manifest of the workspace.
    name : str
        Name of the job, under the key ``jobs``.

    Returns
    -------
    JobDefinition
        The job of that name.

    Raises
    ------
    JobError
        If the manifest declares no job of that name.
    """
    try:
        return manifest.jobs[name]
    except KeyError:
        known = ", ".join(sorted(manifest.jobs)) or "none"
        raise JobError(f"Unknown job {name!r}; the jobs of the manifest are: {known}.") from None


def select_job_members(
    inventory: ProjectInventory,
    job: JobDefinition,
    filter_: ProjectFilter,
) -> tuple[ProjectMetadata, ...]:
    """Return the members of *job* that *filter_* also selects, sorted by name.

    The filter of the command line narrows the members of the job and never adds one, so a
    job declared for some members cannot run on another.

    Parameters
    ----------
    inventory : ProjectInventory
        Every member of the workspace.
    job : JobDefinition
        Job whose members are selected.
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
    declared = select_projects(inventory, job.members)
    chosen = {member.name for member in select_projects(inventory, filter_)}
    members = tuple(member for member in declared if member.name in chosen)
    if not members:
        raise WorkspaceError(f"No member of job {job.name!r} matches the given filters.")
    return members
