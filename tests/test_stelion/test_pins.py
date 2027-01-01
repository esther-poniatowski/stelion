"""Exercise pin acquisition, graph publication and alignment through the CLI."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from stelion.cli import app
from stelion.workspace import composition
from stelion.workspace.application.protocols import CommandResult
from stelion.workspace.exceptions import ManifestValidationError
from stelion.workspace.infrastructure.manifest_codec import (
    manifest_to_dict,
    parse_workspace_manifest,
)

OLD = "a" * 40
NEW = "b" * 40


def _pin(commit: str, resource: str = "library") -> dict:
    """Return one declaration in a nested file, independent of its native syntax."""
    return {
        "dependency": "library",
        "resource": resource,
        "commit": commit,
        "file": "config/deps.yml",
        "locator": resource,
        "kind": "runtime/package",
    }


def _manifest(root: Path, **options) -> dict:
    """Configure one reader for the graph subjects and optionally enable alignment."""
    raw = {
        "discovery": {"scan_dirs": ["projects"]},
        "generate": {},
        "dependencies": {
            "pin_readers": {
                "package": {
                    "read": ["owner", "read", "{path}"],
                    "raise": ["owner", "raise"],
                }
            },
        },
        **options,
    }
    (root / "stelion.yml").write_text(yaml.safe_dump(raw), encoding="utf-8")
    return raw


def _run(root: Path, *args: str):
    """Invoke the public entry point with the planted workspace."""
    return CliRunner().invoke(app, [*args, "--root", str(root)])


class Owner:
    """Stand in for a format owner and keep the requests visible to the tests."""

    def __init__(self) -> None:
        self.records = {}
        self.calls = []
        self.failure = None
        self.copies = []
        self.stale = False
        self.fail_on = None
        self.skip_write = False

    def run(self, args: tuple[str, ...], cwd: Path) -> CommandResult:
        """Read declarations, report copy differences or apply a guarded batch."""
        self.calls.append((cwd, args))
        if args[1] == "read":
            if self.failure is not None:
                return self.failure
            assert args[2] == str(cwd)
            data = {"version": 1, "pins": self.records.get(cwd.name, [])}
        elif args[1] == "copies":
            data = {"version": 1, "copies": self.copies}
        else:
            assert args[1] == "raise"
            request = json.loads(args[2])
            assert request["version"] == 1
            if self.fail_on == cwd.name:
                return CommandResult(1, "", "owner failure")
            if self.skip_write:
                return CommandResult(0, "", "")
            by_locator = {pin["locator"]: pin for pin in self.records[cwd.name]}
            for change in request["raises"]:
                pin = by_locator[change["locator"]]
                if self.stale or pin["commit"] != change["observed"]:
                    return CommandResult(1, "", "stale declaration")
            for change in request["raises"]:
                by_locator[change["locator"]]["commit"] = change["target"]
            return CommandResult(0, "", "")
        return CommandResult(0, json.dumps(data), "")


@pytest.fixture
def owner(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Owner:
    """Provide two members with an independently controlled command runner."""
    for name in ("alpha", "beta"):
        folder = tmp_path / "projects" / name
        (folder / "config").mkdir(parents=True)
        (folder / "config/deps.yml").write_text("data", encoding="utf-8")
        (folder / "pyproject.toml").write_text(
            f"[project]\nname = '{name}'\nversion = '1.0'\n", encoding="utf-8"
        )
    _manifest(tmp_path)
    runner = Owner()
    runner.records = {"alpha": [_pin(OLD)], "beta": [_pin(NEW)]}
    monkeypatch.setattr(composition, "create_command_runner", lambda: runner)
    return runner


@pytest.mark.parametrize("commit", [NEW, OLD])
def test_pins_check_reports_each_divergent_dependency_once(
    tmp_path: Path, owner: Owner, commit: str
) -> None:
    """Two equal declarations and a third pin yield one report only if the third differs."""
    owner.records["beta"] = [_pin(OLD)]
    folder = tmp_path / "projects/gamma"
    (folder / "config").mkdir(parents=True)
    (folder / "config/deps.yml").write_text("data", encoding="utf-8")
    (folder / "pyproject.toml").write_text(
        "[project]\nname = 'gamma'\nversion = '1.0'\n", encoding="utf-8"
    )
    owner.records["gamma"] = [_pin(commit)]
    result = _run(tmp_path, "pins", "check")
    assert result.exit_code == 0, result.output
    if commit == OLD:
        assert result.output == ""
    else:
        assert result.output.splitlines().count("library") == 1
        for member in ("alpha", "beta", "gamma"):
            expected = owner.records[member][0]["commit"]
            assert f"{member} config/deps.yml:library {expected}" in result.output


def test_pin_manifest_round_trip(tmp_path: Path) -> None:
    """The owner commands and the alignment policy must survive composition."""
    raw = _manifest(tmp_path, alignment={"library": {"version": NEW, "members": ["alpha"]}})
    manifest = parse_workspace_manifest(raw, tmp_path)
    rendered = manifest_to_dict(manifest)
    assert rendered["dependencies"]["pin_readers"] == raw["dependencies"]["pin_readers"]
    assert rendered["alignment"] == raw["alignment"]
    assert parse_workspace_manifest(rendered, tmp_path) == manifest


@pytest.mark.parametrize("command", [[], ["owner", "{unknown}"], "owner read"])
def test_invalid_reader_command(tmp_path: Path, command) -> None:
    """Reject invalid commands before they can run."""
    raw = _manifest(tmp_path)
    parse_workspace_manifest(raw, tmp_path)
    raw["dependencies"]["pin_readers"]["package"]["read"] = command
    with pytest.raises(ManifestValidationError, match="read"):
        parse_workspace_manifest(raw, tmp_path)


def test_pin_edges_and_scoped_execution(tmp_path: Path, owner: Owner) -> None:
    """Only graph operations need the reader, and every edge retains its evidence."""
    assert _run(tmp_path, "workspace", "sync", "--target", "projects").exit_code == 0
    assert owner.calls == []
    result = _run(tmp_path, "workspace", "sync", "--target", "dependencies")
    assert result.exit_code == 0, result.output
    edges = yaml.safe_load((tmp_path / "dependencies.yml").read_text())["edges"]
    pins = [edge for edge in edges if "commit" in edge]
    assert len(pins) == 2
    for edge in pins:
        name = edge["dependent"]
        assert edge["dependency"] == "library"
        assert edge["commit"] == owner.records[name][0]["commit"]
        assert edge["source_declaration"] == "config/deps.yml:library"
    assert len(owner.calls) == 2


def test_pin_coverage_is_distinct_from_agreement(tmp_path: Path, owner: Owner) -> None:
    """A missing reader cannot certify equality, but an explicit empty scan can."""
    _manifest(tmp_path, dependencies={})
    result = _run(tmp_path, "pins", "check")
    assert result.exit_code == 1
    assert "reader" in result.output
    _manifest(tmp_path)
    owner.records.clear()
    result = _run(tmp_path, "pins", "check")
    assert result.exit_code == 0
    assert result.output == ""


@pytest.mark.parametrize(
    "failure",
    [
        CommandResult(127, "", "missing"),
        CommandResult(0, "invalid", ""),
        CommandResult(0, '{"version": 1}', ""),
        CommandResult(0, '{"version": 2, "pins": []}', ""),
        CommandResult(0, json.dumps({"version": 1, "pins": [_pin("tag")]}), ""),
        CommandResult(0, json.dumps({"version": 1, "pins": [_pin(OLD) | {"file": "../x"}]}), ""),
    ],
)
def test_incomplete_pin_scan_preserves_graph(tmp_path: Path, owner: Owner, failure) -> None:
    """Failed or malformed observations must never replace a complete graph."""
    path = tmp_path / "dependencies.yml"
    path.write_text("previous", encoding="utf-8")
    owner.failure = failure
    result = _run(tmp_path, "workspace", "sync", "--target", "dependencies")
    assert result.exit_code == 1, result.output
    assert "alpha" in result.output
    assert path.read_text() == "previous"


def test_pin_copy_drift_at_equal_commits(tmp_path: Path, owner: Owner) -> None:
    """The copy report is independent of the comparison of revisions."""
    raw = _manifest(tmp_path)
    raw["dependencies"]["pin_readers"]["package"]["copies"] = ["owner", "copies"]
    (tmp_path / "stelion.yml").write_text(yaml.safe_dump(raw), encoding="utf-8")
    owner.records["beta"] = [_pin(OLD)]
    owner.copies = [{"file": "README.md", "status": "changed"}]
    result = _run(tmp_path, "pins", "check")
    assert result.exit_code == 0, result.output
    assert result.output.count("README.md") == 2
    assert "library" not in result.output


def test_pin_alignment_groups_edits_and_is_idempotent(tmp_path: Path, owner: Owner) -> None:
    """Two logical raises in one file require one write and a fresh verification."""
    owner.records["alpha"].append(_pin(OLD, "other"))
    _manifest(
        tmp_path,
        alignment={
            resource: {"version": NEW, "members": ["alpha"]} for resource in ("library", "other")
        },
    )
    result = _run(tmp_path, "pins", "check")
    assert result.exit_code == 0, result.output
    assert result.output.count("planned") == 2
    assert all(args[1] == "read" for _, args in owner.calls)
    result = _run(tmp_path, "pins", "raise")
    assert result.exit_code == 0, result.output
    assert result.output.count("applied") == 2
    assert _run(tmp_path, "pins", "raise").exit_code == 0
    assert sum(args[1] == "raise" for _, args in owner.calls) == 1


def test_stale_pin_raise_is_reported(tmp_path: Path, owner: Owner) -> None:
    """An owner can reject a stale declaration without changing it."""
    _manifest(tmp_path, alignment={"library": {"version": NEW, "members": ["alpha"]}})
    owner.stale = True
    result = _run(tmp_path, "pins", "raise")
    assert result.exit_code == 1
    assert "stale declaration" in result.output
    assert owner.records["alpha"][0]["commit"] == OLD


def test_pin_scope_includes_extra_roots_once(tmp_path: Path, owner: Owner) -> None:
    """A graph-only path must reach the reader without becoming a member."""
    root = tmp_path / "extra"
    (root / "config").mkdir(parents=True)
    (root / "config/deps.yml").write_text("data", encoding="utf-8")
    owner.records["extra"] = [_pin(OLD)]
    raw = _manifest(tmp_path)
    raw["dependencies"]["scan_paths"] = ["extra", "projects/alpha", "./extra"]
    (tmp_path / "stelion.yml").write_text(yaml.safe_dump(raw), encoding="utf-8")
    result = _run(tmp_path, "pins", "check")
    assert result.exit_code == 0, result.output
    assert result.output.count("library\n") == 1
    assert sorted(folder.name for folder, _ in owner.calls) == ["alpha", "beta", "extra"]
    assert "extra config/deps.yml:library" in result.output


def test_pin_audit_preserves_overridden_declarations(tmp_path: Path, owner: Owner) -> None:
    """A manual assertion changes graph precedence without hiding a physical pin."""
    raw = _manifest(tmp_path)
    raw["dependencies"]["manual_edges"] = [
        {"dependent": "alpha", "dependency": "library", "mechanism": "conda"}
    ]
    (tmp_path / "stelion.yml").write_text(yaml.safe_dump(raw), encoding="utf-8")
    result = _run(tmp_path, "pins", "check")
    assert result.exit_code == 0, result.output
    assert OLD in result.output and NEW in result.output
    assert _run(tmp_path, "workspace", "sync", "--target", "dependencies").exit_code == 0
    edges = yaml.safe_load((tmp_path / "dependencies.yml").read_text())["edges"]
    assert [edge["dependent"] for edge in edges if "commit" in edge] == ["beta"]


def test_pin_identity_distinguishes_same_named_resources(tmp_path: Path, owner: Owner) -> None:
    """Different resources with the same display name cannot establish a divergence."""
    owner.records["beta"] = [_pin(NEW, "other")]
    result = _run(tmp_path, "pins", "check")
    assert result.exit_code == 0, result.output
    assert result.output == ""


def test_pin_raise_validates_the_entire_plan_before_writing(tmp_path: Path, owner: Owner) -> None:
    """An uncovered member must block all edits, even a valid earlier raise."""
    owner.records["beta"] = []
    _manifest(tmp_path, alignment={"library": {"version": NEW, "members": ["alpha", "beta"]}})
    result = _run(tmp_path, "pins", "raise")
    assert result.exit_code == 1
    assert "beta" in result.output
    assert all(args[1] == "read" for _, args in owner.calls)


def test_pin_submodules_are_scoped_to_the_scan_root(tmp_path: Path, owner: Owner) -> None:
    """The graph may inspect nested consumers without changing ordinary discovery."""
    root = tmp_path / "external"
    folder = root / "projects" / "nested"
    (folder / "config").mkdir(parents=True)
    (folder / "config/deps.yml").write_text("data", encoding="utf-8")
    (folder / ".git").mkdir()
    (root / ".gitmodules").write_text(
        '[submodule "nested"]\n path = projects/nested\n'
        '[submodule "vendor"]\n path = vendor/ignored\n',
        encoding="utf-8",
    )
    owner.records["nested"] = [_pin(OLD)]
    raw = _manifest(tmp_path)
    raw["dependencies"]["scan_paths"] = ["external"]
    raw["dependencies"]["pin_submodules"] = {"external": ["projects/*"]}
    (tmp_path / "stelion.yml").write_text(yaml.safe_dump(raw), encoding="utf-8")
    result = _run(tmp_path, "pins", "check")
    assert result.exit_code == 0, result.output
    assert "nested config/deps.yml:library" in result.output
    (folder / ".git").rmdir()
    result = _run(tmp_path, "pins", "check")
    assert result.exit_code == 1
    assert "nested" in result.output


def test_pin_reader_runs_as_a_program(tmp_path: Path) -> None:
    """A real command receives a path containing a space as a single argument."""
    folder = tmp_path / "projects" / "with space"
    (folder / "config").mkdir(parents=True)
    (folder / "config/deps.yml").write_text("data", encoding="utf-8")
    (folder / "pyproject.toml").write_text(
        "[project]\nname = 'alpha'\nversion = '1.0'\n", encoding="utf-8"
    )
    program = tmp_path / "reader.py"
    program.write_text(
        "import sys\n"
        "from pathlib import Path\n"
        "assert Path(sys.argv[1]) == Path.cwd()\n"
        f"print({json.dumps({'version': 1, 'pins': [_pin(OLD)]})!r})\n",
        encoding="utf-8",
    )
    raw = _manifest(tmp_path)
    raw["dependencies"]["pin_readers"]["package"]["read"] = [
        sys.executable,
        str(program),
        "{path}",
    ]
    (tmp_path / "stelion.yml").write_text(yaml.safe_dump(raw), encoding="utf-8")
    result = _run(tmp_path, "workspace", "sync", "--target", "dependencies")
    assert result.exit_code == 0, result.output
    assert OLD in (tmp_path / "dependencies.yml").read_text()


def test_pin_raise_stops_after_failure_and_replans_on_retry(tmp_path: Path, owner: Owner) -> None:
    """Verified writes survive a later failure. A retry only writes pending changes."""
    third = tmp_path / "projects/gamma"
    (third / "config").mkdir(parents=True)
    (third / "config/deps.yml").write_text("data", encoding="utf-8")
    (third / "pyproject.toml").write_text(
        "[project]\nname = 'gamma'\nversion = '1.0'\n", encoding="utf-8"
    )
    owner.records["gamma"] = [_pin(OLD)]
    owner.records["beta"] = [_pin(OLD)]
    _manifest(
        tmp_path, alignment={"library": {"version": NEW, "members": ["alpha", "beta", "gamma"]}}
    )
    owner.fail_on = "beta"
    result = _run(tmp_path, "pins", "raise")
    assert result.exit_code == 1
    assert "applied alpha" in result.output
    assert "failed beta" in result.output
    assert "pending gamma" in result.output
    owner.fail_on = None
    result = _run(tmp_path, "pins", "raise")
    assert result.exit_code == 0, result.output
    assert "applied alpha" not in result.output
    assert "applied beta" in result.output and "applied gamma" in result.output


def test_pin_raise_verifies_a_successful_command(tmp_path: Path, owner: Owner) -> None:
    """An exit status alone is insufficient to confirm a write."""
    owner.skip_write = True
    _manifest(tmp_path, alignment={"library": {"version": NEW, "members": ["alpha"]}})
    result = _run(tmp_path, "pins", "raise")
    assert result.exit_code == 1
    assert "unverified raise" in result.output
    assert "applied" not in result.output


def test_pin_raise_rejects_missing_writer_before_any_edit(tmp_path: Path, owner: Owner) -> None:
    """An unavailable writer blocks the plan before any owner is asked to edit."""
    raw = _manifest(tmp_path, alignment={"library": {"version": NEW, "members": ["alpha"]}})
    del raw["dependencies"]["pin_readers"]["package"]["raise"]
    (tmp_path / "stelion.yml").write_text(yaml.safe_dump(raw), encoding="utf-8")
    result = _run(tmp_path, "pins", "raise")
    assert result.exit_code == 1
    assert "no raise command" in result.output
    assert all(args[1] == "read" for _, args in owner.calls)


def test_pin_copy_check_does_not_block_graph_generation(tmp_path: Path, owner: Owner) -> None:
    """An unreproducible copy leaves the declaration available to the graph."""
    raw = _manifest(tmp_path)
    raw["dependencies"]["pin_readers"]["package"]["copies"] = ["owner", "copies"]
    (tmp_path / "stelion.yml").write_text(yaml.safe_dump(raw), encoding="utf-8")
    owner.copies = [{"file": "README.md", "status": "indeterminate"}]
    result = _run(tmp_path, "workspace", "sync", "--target", "dependencies")
    assert result.exit_code == 0, result.output
    assert all(args[1] == "read" for _, args in owner.calls)
    result = _run(tmp_path, "pins", "check")
    assert result.exit_code == 1
    assert "indeterminate" in result.output


def test_pin_rejects_duplicate_declarations(tmp_path: Path, owner: Owner) -> None:
    """A second claim on the same locator is ambiguous even at a different commit."""
    owner.records["alpha"].append(_pin(NEW))
    result = _run(tmp_path, "pins", "check")
    assert result.exit_code == 1
    assert "Duplicate declaration" in result.output


def test_pin_rejects_ambiguous_consumer_names(tmp_path: Path, owner: Owner) -> None:
    """Two paths sharing a name must fail before either command runs."""
    (tmp_path / "extra/alpha").mkdir(parents=True)
    raw = _manifest(tmp_path)
    raw["dependencies"]["scan_paths"] = ["extra/alpha"]
    (tmp_path / "stelion.yml").write_text(yaml.safe_dump(raw), encoding="utf-8")
    result = _run(tmp_path, "pins", "check")
    assert result.exit_code == 1
    assert "Ambiguous pin consumer" in result.output
    assert not owner.calls
