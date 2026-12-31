"""Tests of the jobs of a manifest: their parsing, their members, their runs and their reports.

A planted job runs the interpreter of the tests, so that no test depends on another program.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

import pytest
import yaml
from elenchos_profile import Finding, build_log, log_text, violations
from typer.testing import CliRunner

from stelion.cli import app
from stelion.workspace.adapters.job_sarif import MEMBER_FAILED, TOOL
from stelion.workspace.domain.bulk import ProjectFilter
from stelion.workspace.domain.job import JobDefinition
from stelion.workspace.exceptions import ManifestValidationError
from stelion.workspace.infrastructure.manifest_codec import (
    default_workspace_manifest,
    manifest_to_dict,
    parse_workspace_manifest,
)

runner = CliRunner()

EXIT_BY_MEMBER = "import sys; sys.exit({{'alpha': 0, 'beta': 3}}['{name}'])"
"""Program that exits 0 in the member alpha and 3 in the member beta."""


@pytest.fixture(autouse=True)
def _no_root_from_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("STELION_ROOT", raising=False)


def _workspace(
    root: Path, jobs: dict[str, Any], members: tuple[str, ...] = ("alpha", "beta")
) -> Path:
    """Write the members and a manifest declaring *jobs* below *root*, and return *root*."""
    for name in members:
        folder = root / "projects" / name
        folder.mkdir(parents=True)
        (folder / "pyproject.toml").write_text(
            f"[project]\nname = '{name}'\nversion = '0.1.0'\n", encoding="utf-8"
        )
    raw = manifest_to_dict(default_workspace_manifest(root))
    raw["discovery"]["scan_dirs"] = ["projects"]
    raw["discovery"]["include_self"] = False
    raw["jobs"] = jobs
    (root / "stelion.yml").write_text(yaml.safe_dump(raw, sort_keys=False), encoding="utf-8")
    return root


def _run(root: Path, *arguments: str) -> Any:
    return runner.invoke(app, ["job", *arguments, "--root", str(root)])


def _records(output: str) -> dict[str, dict[str, Any]]:
    return {record["name"]: record for record in json.loads(output)["members"]}


# --- Runs -----------------------------------------------------------------------------------------


def test_a_job_reports_the_exit_status_of_each_member(tmp_path: Path) -> None:
    root = _workspace(tmp_path, {"probe": {"command": [sys.executable, "-c", EXIT_BY_MEMBER]}})

    text = _run(root, "run", "probe")
    report = _run(root, "run", "probe", "--format", "json")

    assert text.exit_code == 1
    assert "1 of 2 succeeded, 1 failed" in text.output
    records = _records(report.stdout)
    assert {name: record["exit_status"] for name, record in records.items()} == {
        "alpha": 0,
        "beta": 3,
    }
    assert records["beta"]["status"] == "failed"


def test_a_job_runs_in_each_member_with_its_fields_replaced(tmp_path: Path) -> None:
    code = "import os, sys; print(os.getcwd(), sys.argv[1:])"
    root = _workspace(
        tmp_path,
        {"show": {"command": [sys.executable, "-c", code, "{name}", "{path}", "{root}", "{{x}}"]}},
    )

    result = _run(root, "run", "show", "--format", "json")

    assert result.exit_code == 0
    alpha = _records(result.stdout)["alpha"]
    folder = (root / "projects" / "alpha").resolve()
    assert alpha["arguments"][3:] == ["alpha", str(folder), str(root.resolve()), "{x}"]
    assert alpha["stdout"].split(" ", 1)[0] == str(folder)


def test_the_output_of_a_member_keeps_its_brackets(tmp_path: Path) -> None:
    root = _workspace(
        tmp_path, {"say": {"command": [sys.executable, "-c", "print('[red]x[/red]')"]}}
    )

    result = _run(root, "run", "say")

    assert result.exit_code == 0
    assert "[red]x[/red]" in result.output


def test_a_missing_program_fails_with_status_127(tmp_path: Path) -> None:
    root = _workspace(tmp_path, {"absent": {"command": ["stelion-test-no-such-program"]}})

    result = _run(root, "run", "absent", "--format", "json")

    assert result.exit_code == 1
    assert {record["exit_status"] for record in _records(result.stdout).values()} == {127}


def test_a_dry_run_plans_each_command_without_running_it(tmp_path: Path) -> None:
    marker = tmp_path / "ran"
    code = f"open({str(marker)!r}, 'w')"
    root = _workspace(tmp_path, {"touch": {"command": [sys.executable, "-c", code]}})

    result = _run(root, "run", "touch", "--dry-run", "--format", "json")

    assert result.exit_code == 0
    assert not marker.exists()
    alpha = _records(result.stdout)["alpha"]
    assert alpha["status"] == "skipped"
    assert alpha["exit_status"] is None
    assert alpha["arguments"] == [sys.executable, "-c", code]


# --- Members --------------------------------------------------------------------------------------


def test_the_filter_options_narrow_the_members_of_the_job(tmp_path: Path) -> None:
    job = {"command": [sys.executable, "-c", "pass"], "members": {"names": ["alpha", "beta"]}}
    root = _workspace(tmp_path, {"probe": job}, members=("alpha", "beta", "gamma"))

    narrowed = _run(root, "run", "probe", "--names", "beta", "--format", "json")
    outside = _run(root, "run", "probe", "--names", "gamma")

    assert list(_records(narrowed.stdout)) == ["beta"]
    assert outside.exit_code == 1
    assert "No member of job 'probe'" in outside.output


def test_the_members_of_a_job_follow_its_pattern_and_exclusions(tmp_path: Path) -> None:
    job = {
        "command": [sys.executable, "-c", "pass"],
        "members": {"pattern": "^(alpha|beta)$", "exclude": ["alpha"]},
    }
    root = _workspace(tmp_path, {"probe": job}, members=("alpha", "beta", "gamma"))

    result = _run(root, "run", "probe", "--format", "json")

    assert list(_records(result.stdout)) == ["beta"]


# --- Errors of the manifest and of the command line ----------------------------------------------


def test_an_unknown_job_stops_with_status_2(tmp_path: Path) -> None:
    root = _workspace(tmp_path, {"probe": {"command": [sys.executable, "-c", "pass"]}})

    result = _run(root, "run", "absent")

    assert result.exit_code == 2
    assert "the jobs of the manifest are: probe" in result.output


def test_an_unknown_format_stops_with_status_2(tmp_path: Path) -> None:
    root = _workspace(tmp_path, {"probe": {"command": [sys.executable, "-c", "pass"]}})

    assert _run(root, "run", "probe", "--format", "xml").exit_code == 2


@pytest.mark.parametrize(
    ("job", "message"),
    [
        ({"description": "no command"}, "missing required field 'command'"),
        ({"command": []}, "empty command"),
        ({"command": "tool --root {path}"}, "must be a sequence of strings"),
        ({"command": ["tool", "{member}"]}, "unknown field 'member'"),
        ({"command": ["tool", "{path"]}, "unbalanced brace"),
        ({"command": ["tool", "{path!r}"]}, "conversion or a format"),
        ({"command": ["tool"], "runs": 1}, "Unknown key(s) in section 'jobs.probe'"),
        ({"command": ["tool"], "members": {"kind": "x"}}, "section 'jobs.probe.members'"),
        ({"command": ["tool"], "members": {"pattern": "("}}, "not a regular expression"),
        ({"command": ["tool"], "exit_codes": []}, "nonempty list of integers"),
        ({"command": ["tool"], "exit_codes": [True]}, "nonempty list of integers"),
        ({"command": ["tool"], "exit_codes": [0, 0]}, "repeats an exit status"),
        ({"command": ["tool"], "log": 3}, "'jobs.probe.log' must be a string"),
        ({"command": ["tool"], "log": ""}, "empty log"),
        ({"command": ["tool"], "log": "{member}.sarif"}, "unknown field 'member'"),
    ],
)
def test_an_invalid_job_is_rejected(job: dict[str, Any], message: str, tmp_path: Path) -> None:
    raw = manifest_to_dict(default_workspace_manifest(tmp_path))
    raw["jobs"] = {"probe": job}

    with pytest.raises(ManifestValidationError, match=re.escape(message)):
        parse_workspace_manifest(raw, tmp_path)


def test_an_invalid_job_stops_a_run_with_status_2(tmp_path: Path) -> None:
    root = _workspace(tmp_path, {"probe": {"command": []}})

    assert _run(root, "run", "probe").exit_code == 2


# --- The manifest ---------------------------------------------------------------------------------


def test_a_rendered_job_reads_back_unchanged(tmp_path: Path) -> None:
    raw = manifest_to_dict(default_workspace_manifest(tmp_path))
    raw["jobs"] = {
        "check": {
            "description": "Check each member.",
            "command": ["tool", "check", "--root", "{path}"],
            "members": {"pattern": "^a", "git_only": True, "exclude": ["b"]},
            "exit_codes": [0, 1],
            "log": "{root}/build/{name}.sarif",
        }
    }

    parsed = parse_workspace_manifest(raw, tmp_path)

    assert parsed.jobs["check"] == JobDefinition(
        "check",
        ("tool", "check", "--root", "{path}"),
        "Check each member.",
        ProjectFilter(pattern="^a", git_only=True, exclude=("b",)),
        frozenset({0, 1}),
        "{root}/build/{name}.sarif",
    )
    assert manifest_to_dict(parsed)["jobs"] == raw["jobs"]


def test_list_shows_each_job_with_its_members(tmp_path: Path) -> None:
    job = {"description": "Probe.", "command": ["tool", "{name}"], "members": {"names": ["alpha"]}}
    root = _workspace(tmp_path, {"probe": job})

    result = _run(root, "list")

    assert result.exit_code == 0
    assert "probe" in result.output
    assert "tool '{name}'" in result.output
    assert "names alpha" in result.output


def test_list_states_that_no_job_is_declared(tmp_path: Path) -> None:
    root = _workspace(tmp_path, {})

    assert "declares no job" in _run(root, "list").output


# --- The unnamed command of exec ------------------------------------------------------------------


def test_exec_reports_the_exit_status_of_each_member(tmp_path: Path) -> None:
    root = _workspace(tmp_path, {})

    result = runner.invoke(
        app, ["workspace", "exec", 'test "$(basename $PWD)" = alpha', "--root", str(root)]
    )

    assert result.exit_code == 1
    assert "Exit status" in result.output
    assert "1 of 2 succeeded, 1 failed" in result.output


# --- Exit statuses and logs of a job -------------------------------------------------------------


WRITE_LOG_IN_ALPHA = (
    "import pathlib, sys; name = '{name}'; "
    "name == 'alpha' and pathlib.Path(sys.argv[1]).write_text('{{}}'); sys.exit(1)"
)
"""Program that writes the log named by its first argument in alpha only, then exits 1."""


def test_declared_exit_codes_decide_the_success_of_a_member(tmp_path: Path) -> None:
    """A member succeeds when its program exits with a status that the job declares."""
    job = {"command": [sys.executable, "-c", EXIT_BY_MEMBER], "exit_codes": [0, 3]}
    root = _workspace(tmp_path, {"probe": job})

    result = _run(root, "run", "probe", "--format", "json")

    assert result.exit_code == 0, result.output
    assert {r["status"] for r in _records(result.stdout).values()} == {"success"}


def test_a_member_whose_command_writes_no_declared_log_fails(tmp_path: Path) -> None:
    """A member fails when its command writes no log at the declared place, and a log left by
    an earlier run is deleted before the run, so that it never counts."""
    log = "{root}/build/logs/{name}.sarif"
    job = {"command": [sys.executable, "-c", WRITE_LOG_IN_ALPHA, log], "exit_codes": [0, 1]}
    root = _workspace(tmp_path, {"probe": {**job, "log": log}})
    earlier = root / "build" / "logs" / "beta.sarif"
    earlier.parent.mkdir(parents=True)
    earlier.write_text("{}", encoding="utf-8")

    result = _run(root, "run", "probe", "--format", "json")

    assert result.exit_code == 1
    records = _records(result.stdout)
    assert records["alpha"]["status"] == "success"
    assert records["beta"]["status"] == "failed"
    assert records["beta"]["exit_status"] == 1
    assert records["beta"]["detail"].startswith("no-log: the command wrote no log at ")
    assert not earlier.exists()


def test_a_relative_log_lies_in_the_folder_of_the_member(tmp_path: Path) -> None:
    """A log written as a relative path is read in the folder of the member."""
    job = {
        "command": [sys.executable, "-c", WRITE_LOG_IN_ALPHA, "out/log.sarif"],
        "log": "out/log.sarif",
    }
    root = _workspace(tmp_path, {"probe": {**job, "exit_codes": [1]}}, members=("alpha",))

    result = _run(root, "run", "probe")

    assert result.exit_code == 0, result.output
    assert (root / "projects" / "alpha" / "out" / "log.sarif").is_file()


def test_a_log_shared_by_two_members_stops_the_run_with_status_2(tmp_path: Path) -> None:
    """Two members whose packages share one name would write one log, so the run stops before
    any command, and a log keyed by the folder of the member tells them apart."""
    marker = tmp_path / "ran"
    command = [sys.executable, "-c", f"open({str(marker)!r}, 'w').close()"]
    jobs = {
        "by-name": {"command": command, "log": "{root}/build/{name}.sarif"},
        "by-folder": {"command": [*command, "{path}"], "log": "log.sarif", "exit_codes": [0]},
    }
    root = _workspace(tmp_path, jobs)
    (root / "projects" / "beta" / "pyproject.toml").write_text(
        "[project]\nname = 'alpha'\nversion = '0.1.0'\n", encoding="utf-8"
    )

    result = _run(root, "run", "by-name")

    assert result.exit_code == 2
    assert "names the log" in result.output
    assert not marker.exists()
    assert _run(root, "run", "by-folder", "--dry-run").exit_code == 0


# --- SARIF report ---------------------------------------------------------------------------------


def _violations(log: dict[str, Any]) -> list[Any]:
    """Return the breaches of the findings profile of Elenchos by *log*."""
    return list(violations(log))


def test_the_sarif_report_holds_one_result_per_member_that_did_not_succeed(
    tmp_path: Path,
) -> None:
    """The report is a log of the findings profile, holding one result located at the folder
    of each member that failed or wrote no log."""
    log = "{root}/build/logs/{name}.sarif"
    jobs = {
        "probe": {
            "command": [sys.executable, "-c", EXIT_BY_MEMBER],
            "members": {"names": ["alpha", "beta"]},
        },
        "logged": {
            "command": [sys.executable, "-c", WRITE_LOG_IN_ALPHA, log],
            "exit_codes": [0, 1],
            "log": log,
        },
    }
    root = _workspace(tmp_path, jobs, members=("alpha", "beta", "gamma"))
    output = root / "build" / "stelion" / "probe.sarif"

    probe = _run(root, "run", "probe", "--format", "sarif", "--output", str(output))
    logged = _run(root, "run", "logged", "--format", "sarif")

    assert probe.exit_code == 1
    report = json.loads(output.read_text(encoding="utf-8"))
    assert not _violations(report)
    (run,) = report["runs"]
    assert run["tool"]["driver"]["name"] == "stelion"
    assert [
        (r["ruleId"], r["locations"][0]["logicalLocations"][0]["name"]) for r in run["results"]
    ] == [("target/failed", "path:projects/beta/")]
    assert "exited with status 3" in run["results"][0]["message"]["text"]
    assert logged.exit_code == 1
    results = json.loads(logged.stdout)["runs"][0]["results"]
    assert [r["ruleId"] for r in results] == ["target/no-log", "target/no-log"]


def test_a_job_without_members_reports_at_the_manifest(tmp_path: Path) -> None:
    """A job that selects no member reports `job/no-members` at the configuration file."""
    job = {"command": [sys.executable, "-c", "pass"], "members": {"names": ["alpha"]}}
    root = _workspace(tmp_path, {"probe": job})

    result = _run(root, "run", "probe", "--names", "beta", "--format", "sarif")

    assert result.exit_code == 1
    report = json.loads(result.stdout[result.stdout.index("{") :])
    assert not _violations(report)
    (outcome,) = report["runs"][0]["results"]
    assert outcome["ruleId"] == "job/no-members"
    assert outcome["locations"][0]["logicalLocations"][0]["name"] == "path:stelion.yml"


def test_the_sarif_report_escapes_the_folder_of_a_member(tmp_path: Path) -> None:
    """A folder holding `%` and `#` keeps one resource: the name of its logical location writes
    them `%25` and `%23`, its URI percent-encodes them and keeps `@`, and the report takes the
    canonical text."""
    job = {"command": [sys.executable, "-c", "import sys; sys.exit(3)"]}
    root = _workspace(tmp_path, {"probe": job}, members=("b%#c@d",))

    output = root / "build" / "probe.sarif"
    result = _run(root, "run", "probe", "--format", "sarif")
    written = _run(root, "run", "probe", "--format", "sarif", "--output", str(output))

    assert result.exit_code == written.exit_code == 1
    report = json.loads(result.stdout)
    assert not _violations(report)
    # The expected text comes from the writer: a text read back from the report would keep any
    # order of its members.
    message = "member b%#c@d: the command exited with status 3"
    expected = log_text(build_log(TOOL, [Finding(MEMBER_FAILED, message, "path:projects/b%#c@d/")]))
    assert result.stdout == expected
    assert output.read_bytes() == expected.encode("utf-8")
    (location,) = report["runs"][0]["results"][0]["locations"]
    assert location["logicalLocations"] == [{"name": "path:projects/b%25%23c@d/"}]
    assert location["physicalLocation"]["artifactLocation"]["uri"] == "projects/b%25%23c@d/"


@pytest.mark.parametrize(
    "options",
    [("--format", "sarif", "--dry-run"), ("--output", "report.json")],
    ids=["sarif-dry-run", "text-output"],
)
def test_a_report_option_outside_its_format_stops_with_status_2(
    options: tuple[str, ...], tmp_path: Path
) -> None:
    """`--dry-run` gives no SARIF report, and `--output` writes only a JSON or SARIF report."""
    root = _workspace(tmp_path, {"probe": {"command": [sys.executable, "-c", "pass"]}})

    assert _run(root, "run", "probe", *options).exit_code == 2
