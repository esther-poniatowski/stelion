"""SARIF report of a run of a job: one run of driver ``stelion``, one result per member that did not
succeed.

The report follows the findings profile of Elenchos, so that a gate reads it beside the logs that
the command of the job writes for each member. The writer of ``elenchos_profile`` builds the log in
the canonical form of the profile, from the rules below and one finding per member. A member is
located by its folder relative to the root of the workspace, ``path:<folder>/``; a member outside
the root is located by its name, ``id:<name>``. Every result has the level ``error``. The rules on a
member take the namespace ``target/``, which the profile reserves for a target that a producer could
not analyze.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from elenchos_profile import Finding, Rule, Tool, build_log

from ... import __version__
from ..domain.bulk import BulkResult, OutcomeStatus, ProjectOutcome

MEMBER_SKIPPED = "target/skipped"
"""Rule: the job did not run on a member, such as a submodule without checkout."""

MEMBER_FAILED = "target/failed"
"""Rule: the command of the job exited on a member with a status outside its exit statuses."""

MEMBER_NO_LOG = "target/no-log"
"""Rule: the command of the job succeeded on a member, but wrote no log at the declared place."""

JOB_NO_MEMBERS = "job/no-members"
"""Rule: no member of the job passes the filters of the command line."""

TOOL = Tool(
    name="stelion",
    version=__version__,
    rules=[
        Rule(
            MEMBER_SKIPPED,
            "The job did not run on a member, such as a submodule without checkout.",
            "error",
        ),
        Rule(
            MEMBER_FAILED,
            "The command of the job exited on a member with a status of failure.",
            "error",
        ),
        Rule(
            MEMBER_NO_LOG,
            "The command of the job wrote no log for a member at the declared place.",
            "error",
        ),
        Rule(
            JOB_NO_MEMBERS,
            "No member of the job passes the filters of the command line.",
            "error",
        ),
    ],
)
"""The driver of the report, with the level and the short description of each of its rules.

The value holds the version of the installed package, so the API pages leave it out.

:meta hide-value:
"""


def sarif_report(result: BulkResult, root: Path) -> dict[str, Any]:
    """Return the SARIF log of a run of a job: one result per member that did not succeed.

    Parameters
    ----------
    result : BulkResult
        Outcomes of the job, which ran without ``--dry-run``.
    root : Path
        Root of the workspace, against which the folders of the members are located.

    Returns
    -------
    dict[str, Any]
        A SARIF log of one run, holding a result of ``target/skipped``, ``target/failed`` or
        ``target/no-log`` for each member that did not succeed.
    """
    findings = [
        _member_finding(outcome, root)
        for outcome in result.outcomes
        if outcome.status != OutcomeStatus.SUCCESS
    ]
    return build_log(TOOL, findings)


def no_members_report(job: str, message: str, manifest: Path | None, root: Path) -> dict[str, Any]:
    """Return the SARIF log of a job that selects no member, located at the manifest.

    Parameters
    ----------
    job : str
        Name of the job.
    message : str
        Reason given by the selection of the members.
    manifest : Path | None
        Configuration file that declares the job; the root locates the result when the file is
        absent or lies outside the root.
    root : Path
        Root of the workspace.

    Returns
    -------
    dict[str, Any]
        A SARIF log of one run, holding one result of ``job/no-members``.
    """
    base = root.resolve()
    place = None if manifest is None else manifest.resolve()
    inside = place is not None and place.is_relative_to(base)
    resource = place.relative_to(base).as_posix() if place is not None and inside else "./"
    finding = Finding(JOB_NO_MEMBERS, f"job {job}: {message}", f"path:{resource}")
    return build_log(TOOL, [finding])


def _member_finding(outcome: ProjectOutcome, root: Path) -> Finding:
    """Return the finding of one member that did not succeed."""
    resource = _member_resource(outcome.path, outcome.project, root)
    if outcome.status == OutcomeStatus.SKIPPED:
        return Finding(MEMBER_SKIPPED, f"member {outcome.project}: {outcome.detail}", resource)
    if outcome.missing_log is not None:
        return Finding(MEMBER_NO_LOG, f"member {outcome.project}: {outcome.detail}", resource)
    run = outcome.run
    if run is None or run.exit_status is None:
        text = f"member {outcome.project}: {outcome.error or outcome.detail}"
    else:
        lines = [line.strip() for line in outcome.error.splitlines() if line.strip()]
        tail = f": {lines[-1]}" if lines else ""
        text = f"member {outcome.project}: the command exited with status {run.exit_status}{tail}"
    return Finding(MEMBER_FAILED, text, resource)


def _member_resource(path: Path, name: str, root: Path) -> str:
    """Return the resource of a member: its folder under the root, or its name outside the root.

    Examples
    --------
    >>> _member_resource(Path("/w/projects/a"), "a", Path("/w"))
    'path:projects/a/'
    >>> _member_resource(Path("/w"), "w", Path("/w"))
    'path:./'
    >>> _member_resource(Path("/elsewhere/b"), "b", Path("/w"))
    'id:b'
    """
    resolved, base = path.resolve(), root.resolve()
    if not resolved.is_relative_to(base):
        return f"id:{name}"
    relative = resolved.relative_to(base).as_posix()
    return "path:./" if relative == "." else f"path:{relative}/"
