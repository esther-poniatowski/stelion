"""Tests of the members that the submodules of the root declare, checked out or not."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest
import yaml
from typer.testing import CliRunner

from stelion.cli import app
from stelion.workspace.infrastructure.gitmodules_reader import GitConfigSubmoduleReader
from stelion.workspace.infrastructure.manifest_codec import (
    default_workspace_manifest,
    manifest_to_dict,
    parse_workspace_manifest,
)

runner = CliRunner()

SUBMODULES = ("projects/alpha", "projects/beta", "projects/gamma", "vendor/delta")
"""Submodules of the planted root; gamma has no checkout, and delta lies outside the pattern."""


@pytest.fixture(autouse=True)
def _no_root_from_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("STELION_ROOT", raising=False)


def _root(root: Path, discovery: dict[str, Any]) -> Path:
    """Write a root that declares four submodules, three of them checked out, and a manifest."""
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    for path in SUBMODULES:
        name = path.replace("/", "-")
        for key, value in (("path", path), ("url", f"https://example.org/{name}.git")):
            gitmodules = str(root / ".gitmodules")
            subprocess.run(
                ["git", "config", "--file", gitmodules, f"submodule.{path}.{key}", value],
                check=True,
            )
        folder = root / path
        folder.mkdir(parents=True)
        if not path.endswith("gamma"):
            (folder / ".git").write_text("gitdir: ../../.git/modules/x\n", encoding="utf-8")
    (root / "projects" / "alpha" / "pyproject.toml").write_text(
        "[project]\nname = 'alpha'\nversion = '1.0'\n", encoding="utf-8"
    )
    raw = manifest_to_dict(default_workspace_manifest(root))
    raw["discovery"].update(scan_dirs=[], include_self=False, **discovery)
    raw["jobs"] = {"probe": {"command": [sys.executable, "-c", "print('ran')"]}}
    (root / "stelion.yml").write_text(yaml.safe_dump(raw, sort_keys=False), encoding="utf-8")
    return root


def test_the_reader_lists_the_paths_of_gitmodules(tmp_path: Path) -> None:
    root = _root(tmp_path, {})

    paths = GitConfigSubmoduleReader().paths(root)

    assert sorted(paths.values()) == sorted(SUBMODULES)


@pytest.mark.parametrize("strict", [False, True])
def test_submodule_names_and_paths_retain_spaces(tmp_path: Path, strict: bool) -> None:
    """The subsection name and path are separate fields even when both contain spaces."""
    (tmp_path / ".gitmodules").write_text(
        '[submodule "projects/with space"]\n path = "projects/with space"\n',
        encoding="utf-8",
    )
    paths = GitConfigSubmoduleReader().paths(tmp_path, strict=strict)
    assert paths == {"projects/with space": "projects/with space"}


def test_a_pattern_selects_the_matching_submodules(tmp_path: Path) -> None:
    root = _root(tmp_path, {"submodules": ["projects/*"]})

    result = runner.invoke(app, ["workspace", "sync", "--root", str(root)])

    assert result.exit_code == 0, result.output
    registry = yaml.safe_load((root / "projects.yml").read_text(encoding="utf-8"))["projects"]
    assert sorted(registry) == ["alpha", "beta", "gamma"]
    assert registry["alpha"]["provider"] == "python"
    assert registry["gamma"]["status"] == "uninitialized"
    assert registry["gamma"]["issue"] == "uninitialized-project: projects/gamma has no checkout"
    assert "provider" not in registry["gamma"]


def test_a_job_skips_a_member_without_checkout(tmp_path: Path) -> None:
    root = _root(tmp_path, {"submodules": ["projects/*"]})

    result = runner.invoke(app, ["job", "run", "probe", "--format", "json", "--root", str(root)])

    assert result.exit_code == 0, result.output
    records = {record["name"]: record for record in json.loads(result.stdout)["members"]}
    assert records["gamma"]["status"] == "skipped"
    assert records["gamma"]["detail"] == "uninitialized-project: no checkout"
    assert records["alpha"]["stdout"] == "ran\n"
    assert [r["name"] for r in records.values() if r["status"] == "skipped"] == ["gamma"]


def test_exec_skips_a_member_without_checkout(tmp_path: Path) -> None:
    root = _root(tmp_path, {"submodules": ["projects/*"]})

    result = runner.invoke(app, ["workspace", "exec", "true", "--root", str(root)])

    assert result.exit_code == 0, result.output
    assert "uninitialized-project" in result.output


def test_without_the_key_no_submodule_is_a_member(tmp_path: Path) -> None:
    root = _root(tmp_path, {})

    result = runner.invoke(app, ["job", "run", "probe", "--root", str(root)])

    assert result.exit_code == 1
    assert "No projects match" in result.output


def test_the_patterns_read_back_unchanged(tmp_path: Path) -> None:
    raw = manifest_to_dict(default_workspace_manifest(tmp_path))
    raw["discovery"]["submodules"] = ["projects/*", "vendor/*"]

    parsed = parse_workspace_manifest(raw, tmp_path)

    assert parsed.discovery.submodules == ("projects/*", "vendor/*")
    assert manifest_to_dict(parsed)["discovery"]["submodules"] == ["projects/*", "vendor/*"]


def test_the_sarif_report_of_a_job_names_a_member_without_checkout(tmp_path: Path) -> None:
    """A submodule without checkout is reported as `target/skipped` at its folder."""
    root = _root(tmp_path, {"submodules": ["projects/*"]})

    result = runner.invoke(app, ["job", "run", "probe", "--format", "sarif", "--root", str(root)])

    assert result.exit_code == 0, result.output
    (run,) = json.loads(result.stdout)["runs"]
    assert [
        (r["ruleId"], r["locations"][0]["logicalLocations"][0]["name"], r["message"]["text"])
        for r in run["results"]
    ] == [
        (
            "target/skipped",
            "path:projects/gamma/",
            "member gamma: uninitialized-project: no checkout",
        )
    ]
