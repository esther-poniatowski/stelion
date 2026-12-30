"""SARIF report of a run of a job: one run of driver ``stelion``, one result per member that did not
succeed.

The report follows the findings profile of Elenchos, so that a gate reads it beside the logs that
the command of the job writes for each member. A member is located by its folder relative to the
root of the workspace, ``path:<folder>/``; a member outside the root is located by its name,
``id:<name>``. Every result has the level ``error``. The rules on a member take the namespace
``target/``, which the profile reserves for a target that a producer could not analyze.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any
from urllib.parse import quote

from ... import __version__
from ..domain.bulk import BulkResult, OutcomeStatus, ProjectOutcome

SARIF_VERSION = "2.1.0"
"""Version of SARIF written by the report."""

SARIF_SCHEMA = (
    "https://docs.oasis-open.org/sarif/sarif/v2.1.0/errata01/os/schemas/sarif-schema-2.1.0.json"
)
"""Schema URI of SARIF 2.1.0 errata 01, written in ``$schema``."""

TOOL = "stelion"
"""Name of the driver of the run."""

MEMBER_SKIPPED = "target/skipped"
"""Rule: the job did not run on a member, such as a submodule without checkout."""

MEMBER_FAILED = "target/failed"
"""Rule: the command of the job exited on a member with a status outside its exit statuses."""

MEMBER_NO_LOG = "target/no-log"
"""Rule: the command of the job succeeded on a member, but wrote no log at the declared place."""

JOB_NO_MEMBERS = "job/no-members"
"""Rule: no member of the job passes the filters of the command line."""

RULES = {
    MEMBER_SKIPPED: "The job did not run on a member, such as a submodule without checkout.",
    MEMBER_FAILED: "The command of the job exited on a member with a status of failure.",
    MEMBER_NO_LOG: "The command of the job wrote no log for a member at the declared place.",
    JOB_NO_MEMBERS: "No member of the job passes the filters of the command line.",
}
"""Short description of each rule, written in the descriptors of the driver."""

LEVEL = "error"
"""Level of every result."""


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
    results = [
        _member_result(outcome, root)
        for outcome in result.outcomes
        if outcome.status != OutcomeStatus.SUCCESS
    ]
    return _log(results)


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
    text = f"job {job}: {message}"
    return _log([_result(JOB_NO_MEMBERS, text, f"path:{resource}", resource)])


def _member_result(outcome: ProjectOutcome, root: Path) -> dict[str, Any]:
    """Return the result of one member that did not succeed."""
    resource, uri = _member_location(outcome.path, outcome.project, root)
    if outcome.status == OutcomeStatus.SKIPPED:
        return _result(MEMBER_SKIPPED, f"member {outcome.project}: {outcome.detail}", resource, uri)
    if outcome.missing_log is not None:
        return _result(MEMBER_NO_LOG, f"member {outcome.project}: {outcome.detail}", resource, uri)
    run = outcome.run
    if run is None or run.exit_status is None:
        text = f"member {outcome.project}: {outcome.error or outcome.detail}"
    else:
        lines = [line.strip() for line in outcome.error.splitlines() if line.strip()]
        tail = f": {lines[-1]}" if lines else ""
        text = f"member {outcome.project}: the command exited with status {run.exit_status}{tail}"
    return _result(MEMBER_FAILED, text, resource, uri)


def _member_location(path: Path, name: str, root: Path) -> tuple[str, str | None]:
    """Return the resource of a member and the URI of its folder, None outside the root.

    Examples
    --------
    >>> _member_location(Path("/w/projects/a"), "a", Path("/w"))
    ('path:projects/a/', 'projects/a/')
    >>> _member_location(Path("/w"), "w", Path("/w"))
    ('path:./', './')
    >>> _member_location(Path("/elsewhere/b"), "b", Path("/w"))
    ('id:b', None)
    """
    resolved, base = path.resolve(), root.resolve()
    if not resolved.is_relative_to(base):
        return f"id:{name}", None
    relative = resolved.relative_to(base).as_posix()
    uri = "./" if relative == "." else f"{relative}/"
    return f"path:{uri}", uri


def _result(rule_id: str, text: str, resource: str, uri: str | None) -> dict[str, Any]:
    """Return one result of the profile at a resource, with the URI of its file or folder."""
    location: dict[str, Any] = {"logicalLocations": [{"name": resource}]}
    if uri is not None:
        artifact = {"uri": quote(uri), "uriBaseId": "SRCROOT"}
        location["physicalLocation"] = {"artifactLocation": artifact}
    return {
        "ruleId": rule_id,
        "level": LEVEL,
        "message": {"text": text},
        "locations": [location],
    }


def _log(results: list[dict[str, Any]]) -> dict[str, Any]:
    """Return a SARIF log of one complete run of the driver, holding *results*."""
    driver = {
        "name": TOOL,
        "version": __version__,
        "rules": [
            {
                "id": rule_id,
                "shortDescription": {"text": text},
                "defaultConfiguration": {"level": LEVEL},
            }
            for rule_id, text in RULES.items()
        ],
    }
    run = {
        "tool": {"driver": driver},
        "columnKind": "unicodeCodePoints",
        "invocations": [{"executionSuccessful": True}],
        "results": results,
    }
    return {"$schema": SARIF_SCHEMA, "version": SARIF_VERSION, "runs": [run]}
