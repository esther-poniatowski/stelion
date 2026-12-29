"""Tests of the descriptions of the registry, which a job of the manifest prints for each member.

A planted job runs the interpreter of the tests, so that no test depends on the tool that owns the
rule of the description.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import pytest
import yaml
from typer.testing import CliRunner

from stelion.cli import app
from stelion.workspace.exceptions import ManifestValidationError
from stelion.workspace.infrastructure.manifest_codec import (
    default_workspace_manifest,
    manifest_to_dict,
    parse_workspace_manifest,
)

runner = CliRunner()

DESCRIBE = "print({{'alpha': 'Alpha does a.', 'beta': 'Beta does b.'}}['{name}'])"
"""Program that prints a description for the members alpha and beta."""


@pytest.fixture(autouse=True)
def _no_root_from_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("STELION_ROOT", raising=False)


def _workspace(root: Path, jobs: dict[str, Any], description_job: str = "") -> Path:
    """Write two Python members, whose `pyproject.toml` declares a description, and a manifest."""
    for name in ("alpha", "beta"):
        folder = root / "projects" / name
        folder.mkdir(parents=True)
        (folder / "pyproject.toml").write_text(
            f"[project]\nname = '{name}'\ndescription = 'Declared copy.'\n", encoding="utf-8"
        )
    raw = manifest_to_dict(default_workspace_manifest(root))
    raw["discovery"].update(scan_dirs=["projects"], include_self=False)
    raw["generate"]["projects_registry"]["description_job"] = description_job
    raw["jobs"] = jobs
    (root / "stelion.yml").write_text(yaml.safe_dump(raw, sort_keys=False), encoding="utf-8")
    return root


def _sync(root: Path) -> dict[str, Any]:
    result = runner.invoke(app, ["workspace", "sync", "--root", str(root)])
    assert result.exit_code == 0, result.output
    return yaml.safe_load((root / "projects.yml").read_text(encoding="utf-8"))["projects"]


def _job(code: str, **members: Any) -> dict[str, Any]:
    job: dict[str, Any] = {"command": [sys.executable, "-c", code]}
    if members:
        job["members"] = members
    return job


def test_the_registry_shows_the_description_that_the_job_prints(tmp_path: Path) -> None:
    root = _workspace(tmp_path, {"describe": _job(DESCRIBE)}, description_job="describe")

    registry = _sync(root)

    assert registry["alpha"]["description"] == "Alpha does a."
    assert registry["beta"]["description"] == "Beta does b."


def test_without_the_job_the_registry_shows_no_description(tmp_path: Path) -> None:
    registry = _sync(_workspace(tmp_path, {}))

    assert "description" not in registry["alpha"]


def test_a_member_outside_the_job_has_no_description(tmp_path: Path) -> None:
    jobs = {"describe": _job(DESCRIBE, names=["alpha"])}
    registry = _sync(_workspace(tmp_path, jobs, description_job="describe"))

    assert registry["alpha"]["description"] == "Alpha does a."
    assert "description" not in registry["beta"]


def test_status_1_means_no_description(tmp_path: Path) -> None:
    jobs = {"describe": _job("import sys; sys.exit(1)")}
    registry = _sync(_workspace(tmp_path, jobs, description_job="describe"))

    assert "description" not in registry["alpha"]
    assert "issue" not in registry["alpha"]


def test_another_failure_is_recorded_as_an_issue(tmp_path: Path) -> None:
    jobs = {"describe": _job("import sys; sys.exit(3)")}
    registry = _sync(_workspace(tmp_path, jobs, description_job="describe"))

    assert registry["alpha"]["issue"] == "alpha: description job describe exited with 3"


def test_status_finds_no_drift_after_sync(tmp_path: Path) -> None:
    root = _workspace(tmp_path, {"describe": _job(DESCRIBE)}, description_job="describe")
    _sync(root)

    result = runner.invoke(app, ["workspace", "status", "--root", str(root)])

    assert result.exit_code == 0, result.output


def test_an_unknown_description_job_is_rejected(tmp_path: Path) -> None:
    raw = manifest_to_dict(default_workspace_manifest(tmp_path))
    raw["generate"]["projects_registry"]["description_job"] = "describe"

    with pytest.raises(ManifestValidationError, match="names the unknown job 'describe'"):
        parse_workspace_manifest(raw, tmp_path)
