"""Tests of the tasks of a manifest: their parsing, their members, their runs and their reports.

A planted task runs the interpreter of the tests, so that no test depends on another program.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

import pytest
import yaml
from typer.testing import CliRunner

from stelion.cli import app
from stelion.workspace.domain.bulk import ProjectFilter
from stelion.workspace.domain.task import TaskDefinition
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


def _workspace(root: Path, tasks: dict[str, Any], members: tuple[str, ...] = ("alpha", "beta")) -> Path:
    """Write the members and a manifest declaring *tasks* below *root*, and return *root*."""
    for name in members:
        folder = root / "projects" / name
        folder.mkdir(parents=True)
        (folder / "pyproject.toml").write_text(
            f"[project]\nname = '{name}'\nversion = '0.1.0'\n", encoding="utf-8"
        )
    raw = manifest_to_dict(default_workspace_manifest(root))
    raw["discovery"]["scan_dirs"] = ["projects"]
    raw["discovery"]["include_self"] = False
    raw["tasks"] = tasks
    (root / "stelion.yml").write_text(yaml.safe_dump(raw, sort_keys=False), encoding="utf-8")
    return root


def _run(root: Path, *arguments: str) -> Any:
    return runner.invoke(app, ["task", *arguments, "--root", str(root)])


def _records(output: str) -> dict[str, dict[str, Any]]:
    return {record["name"]: record for record in json.loads(output)["members"]}


# --- Runs -----------------------------------------------------------------------------------------


def test_a_task_reports_the_exit_status_of_each_member(tmp_path: Path) -> None:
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


def test_a_task_runs_in_each_member_with_its_fields_replaced(tmp_path: Path) -> None:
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
    root = _workspace(tmp_path, {"say": {"command": [sys.executable, "-c", "print('[red]x[/red]')"]}})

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


def test_the_filter_options_narrow_the_members_of_the_task(tmp_path: Path) -> None:
    task = {"command": [sys.executable, "-c", "pass"], "members": {"names": ["alpha", "beta"]}}
    root = _workspace(tmp_path, {"probe": task}, members=("alpha", "beta", "gamma"))

    narrowed = _run(root, "run", "probe", "--names", "beta", "--format", "json")
    outside = _run(root, "run", "probe", "--names", "gamma")

    assert list(_records(narrowed.stdout)) == ["beta"]
    assert outside.exit_code == 1
    assert "No member of task 'probe'" in outside.output


def test_the_members_of_a_task_follow_its_pattern_and_exclusions(tmp_path: Path) -> None:
    task = {
        "command": [sys.executable, "-c", "pass"],
        "members": {"pattern": "^(alpha|beta)$", "exclude": ["alpha"]},
    }
    root = _workspace(tmp_path, {"probe": task}, members=("alpha", "beta", "gamma"))

    result = _run(root, "run", "probe", "--format", "json")

    assert list(_records(result.stdout)) == ["beta"]


# --- Errors of the manifest and of the command line ----------------------------------------------


def test_an_unknown_task_stops_with_status_2(tmp_path: Path) -> None:
    root = _workspace(tmp_path, {"probe": {"command": [sys.executable, "-c", "pass"]}})

    result = _run(root, "run", "absent")

    assert result.exit_code == 2
    assert "the tasks of the manifest are: probe" in result.output


def test_an_unknown_format_stops_with_status_2(tmp_path: Path) -> None:
    root = _workspace(tmp_path, {"probe": {"command": [sys.executable, "-c", "pass"]}})

    assert _run(root, "run", "probe", "--format", "sarif").exit_code == 2


@pytest.mark.parametrize(
    ("task", "message"),
    [
        ({"description": "no command"}, "missing required field 'command'"),
        ({"command": []}, "empty command"),
        ({"command": "tool --root {path}"}, "must be a sequence of strings"),
        ({"command": ["tool", "{member}"]}, "unknown field 'member'"),
        ({"command": ["tool", "{path"]}, "unbalanced brace"),
        ({"command": ["tool", "{path!r}"]}, "conversion or a format"),
        ({"command": ["tool"], "runs": 1}, "Unknown key(s) in section 'tasks.probe'"),
        ({"command": ["tool"], "members": {"kind": "x"}}, "section 'tasks.probe.members'"),
        ({"command": ["tool"], "members": {"pattern": "("}}, "not a regular expression"),
    ],
)
def test_an_invalid_task_is_rejected(task: dict[str, Any], message: str, tmp_path: Path) -> None:
    raw = manifest_to_dict(default_workspace_manifest(tmp_path))
    raw["tasks"] = {"probe": task}

    with pytest.raises(ManifestValidationError, match=re.escape(message)):
        parse_workspace_manifest(raw, tmp_path)


def test_an_invalid_task_stops_a_run_with_status_2(tmp_path: Path) -> None:
    root = _workspace(tmp_path, {"probe": {"command": []}})

    assert _run(root, "run", "probe").exit_code == 2


# --- The manifest ---------------------------------------------------------------------------------


def test_a_rendered_task_reads_back_unchanged(tmp_path: Path) -> None:
    raw = manifest_to_dict(default_workspace_manifest(tmp_path))
    raw["tasks"] = {
        "check": {
            "description": "Check each member.",
            "command": ["tool", "check", "--root", "{path}"],
            "members": {"pattern": "^a", "git_only": True, "exclude": ["b"]},
        }
    }

    parsed = parse_workspace_manifest(raw, tmp_path)

    assert parsed.tasks["check"] == TaskDefinition(
        "check",
        ("tool", "check", "--root", "{path}"),
        "Check each member.",
        ProjectFilter(pattern="^a", git_only=True, exclude=("b",)),
    )
    assert manifest_to_dict(parsed)["tasks"] == raw["tasks"]


def test_list_shows_each_task_with_its_members(tmp_path: Path) -> None:
    task = {"description": "Probe.", "command": ["tool", "{name}"], "members": {"names": ["alpha"]}}
    root = _workspace(tmp_path, {"probe": task})

    result = _run(root, "list")

    assert result.exit_code == 0
    assert "probe" in result.output
    assert "tool '{name}'" in result.output
    assert "names alpha" in result.output


def test_list_states_that_no_task_is_declared(tmp_path: Path) -> None:
    root = _workspace(tmp_path, {})

    assert "declares no task" in _run(root, "list").output


# --- The unnamed command of exec ------------------------------------------------------------------


def test_exec_reports_the_exit_status_of_each_member(tmp_path: Path) -> None:
    root = _workspace(tmp_path, {})

    result = runner.invoke(
        app, ["workspace", "exec", "test \"$(basename $PWD)\" = alpha", "--root", str(root)]
    )

    assert result.exit_code == 1
    assert "Exit status" in result.output
    assert "1 of 2 succeeded, 1 failed" in result.output
