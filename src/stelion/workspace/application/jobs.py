"""Application use-cases for the jobs of a workspace."""

from __future__ import annotations

from pathlib import Path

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


def check_distinct_logs(
    job: JobDefinition, members: tuple[ProjectMetadata, ...], root: Path
) -> None:
    """Refuse a job whose field ``log`` names one file for two of *members*.

    Before the run on a member, the job deletes its log. Therefore, a log shared by two members
    would keep only the log of the later member, and the findings of the earlier member would be
    lost without any report.

    Parameters
    ----------
    job : JobDefinition
        Job about to run.
    members : tuple[ProjectMetadata, ...]
        Members of the run.
    root : Path
        Root of the workspace.

    Raises
    ------
    JobError
        If two members share one log.

    Examples
    --------
    >>> job = JobDefinition("check", ("check",), log="{root}/build/{name}.sarif")
    >>> twins = (ProjectMetadata("alpha", Path("/w/a")), ProjectMetadata("alpha", Path("/w/b")))
    >>> check_distinct_logs(job, twins, Path("/w"))
    Traceback (most recent call last):
    ...
    stelion.workspace.exceptions.JobError: Job 'check' names the log /w/build/alpha.sarif for \
the members /w/a and /w/b; a field such as {path} or {name} must tell them apart.
    """
    owners: dict[Path, ProjectMetadata] = {}
    for member in members:
        log = job.log_for(member, root)
        if log is None:
            return
        earlier = owners.setdefault(log, member)
        if earlier is not member:
            raise JobError(
                f"Job {job.name!r} names the log {log} for the members {earlier.path} and"
                f" {member.path}; a field such as {{path}} or {{name}} must tell them apart."
            )
