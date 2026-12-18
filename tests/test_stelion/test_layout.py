"""Tests of the check of a layout on a repository where each rule is broken once."""

import json
import posixpath
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping

import pytest
import yaml
from typer.testing import CliRunner

from stelion.cli import app
from stelion.layout import LayoutError, check_layout, load_layout, sarif_log
from stelion.layout.rules import headings


@dataclass(frozen=True)
class Pointer:
    """A pointer as the read package of Anagraphe returns it."""

    target: str | None
    named: str | None
    raw: str
    line: int
    column: int


class FakeReader:
    """Reads the frontmatter of notes and the Markdown links of a repository, for the tests."""

    def __init__(self, root: Path, exempt: tuple[str, ...] = ()) -> None:
        self.root = root
        self.exempt_prefixes = exempt

    def metadata(self, path: str) -> Mapping[str, Any]:
        file = self.root / path
        if not file.is_file():
            return {}
        text = file.read_text(encoding="utf-8")
        if not text.startswith("---\n"):
            return {}
        data = yaml.safe_load(text[4 : text.find("\n---", 4)])
        return data if isinstance(data, dict) else {}

    def references(self, path: str) -> list[Pointer]:
        import re

        found = []
        for number, line in enumerate((self.root / path).read_text().splitlines(), start=1):
            for match in re.finditer(r"\]\(([^)]+)\)", line):
                target = posixpath.normpath((Path(path).parent / match.group(1)).as_posix())
                exists = (self.root / target).is_file()
                found.append(
                    Pointer(
                        target if exists else None,
                        target,
                        match.group(1),
                        number,
                        match.start(1) + 1,
                    )
                )
        return found

    def exempt(self, path: str) -> bool:
        return path.startswith(self.exempt_prefixes)


LAYOUT = {
    "_schema": "stelion:layout@1",
    "extends": "project",
    "exclude": ["archive/**"],
    "areas": {"notes": "notes", "work": "work", "items": "items"},
    "folders": [
        {
            "id": "item",
            "match": "items/*",
            "when": {"file": "index.md", "key": "type", "equals": "item"},
            "requires": ["plan", "memo"],
            "phases": "step",
        },
        {"id": "step", "match": "items/*/*"},
    ],
    "kinds": [
        {
            "id": "plan",
            "name": "^plan\\.md$",
            "in": ["item", "step"],
            "role": "plan",
            "within": ["items/**"],
            "skeleton": "skeletons/plan.md",
        },
        {"id": "memo", "name": "^memo\\.md$", "in": ["item", "step"]},
    ],
    "roles": {"everywhere": ["index"], "by_area": {"notes": ["term"]}, "open": []},
    "links": {"forbidden": [{"id": "one-way", "from": "notes", "to": ["work"]}]},
    "retired": [{"prefix": "old/", "retained_in": ["NOTES.txt"]}],
    "tree": {
        "root": [
            {"name": "notes", "folder": True},
            {"name": "work", "folder": True},
            {"name": "items", "folder": True},
            {"name": "skeletons", "folder": True},
            {"name": "NOTES.txt"},
            {"name": "layout.yml"},
            {"name": "LICENSE", "required": True},
        ],
        "max_file_mib": 0.001,
    },
}

FILES = {
    "README.md": "# Repository\n",
    "NOTES.txt": "old/ was retired\n",
    "skeletons/plan.md": "## A\n## B\n",
    "items/talk/index.md": "---\nrole: index\ntype: item\n---\n",
    "items/talk/plan.md": "---\nrole: plan\n---\n## B\n## A\n",
    "items/talk/v1/memo.md": "---\nrole: other\n---\n",
    "items/talk/v2/draft.txt": "a step without a memo\n",
    "items/plain/plan.md": "---\nrole: plan\n---\n",
    "notes/a.md": "---\nrole: term\n---\nSee [b](../work/b.md) and old/a.md.\n",
    "notes/c.md": "---\nrole: term\n---\nSee [gone](../work/gone.md).\n",
    "work/b.md": "---\nrole: term\n---\n",
    "src/pkg/run.py": "VALUE = 1\n",
    "scripts/run.py": "VALUE = 1\n",
    "data/table.csv": "a,b\n" * 400,
    "stray.txt": "stray\n",
    "archive/old.md": "---\nrole: term\n---\n",
}


def repository(root: Path, layout: dict = LAYOUT) -> Path:
    for rel, text in FILES.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")
    path = root / "layout.yml"
    path.write_text(yaml.safe_dump(layout, sort_keys=False), encoding="utf-8")
    return path


def found(root: Path) -> set[tuple[str, str, str]]:
    layout = load_layout(repository(root))
    return {
        (finding.rule.identifier, finding.path, finding.discriminator)
        for finding in check_layout(layout, root, FakeReader(root))
    }


def test_each_rule_reports_its_planted_instance(tmp_path: Path) -> None:
    """Every planted breach of the layout is reported, and nothing else."""
    assert found(tmp_path) == {
        ("kind/sections", "items/talk/plan.md", "plan"),
        ("kind/placement", "items/plain/plan.md", "plan"),
        ("folder/missing-kind", "items/talk/", "memo"),
        ("role/area", "work/b.md", "term"),
        ("link/direction", "notes/a.md", "../work/b.md"),
        ("link/direction", "notes/c.md", "../work/gone.md"),
        ("path/retired", "notes/a.md", "old/"),
        ("tree/missing-root-entry", "LICENSE", "LICENSE"),
        ("tree/unknown-root-entry", "scripts/", "scripts"),
        ("tree/unknown-root-entry", "stray.txt", "stray.txt"),
        ("tree/misplaced", "scripts/run.py", "code"),
        ("tree/tracked", "data/table.csv", "data/table.csv"),
        ("tree/oversized", "data/table.csv", "data/table.csv"),
    }


def test_a_kind_declaring_another_role_is_reported(tmp_path: Path) -> None:
    layout = dict(LAYOUT)
    layout["kinds"] = [dict(kind) for kind in LAYOUT["kinds"]]
    layout["kinds"][1]["role"] = "memo"
    path = repository(tmp_path, layout)
    findings = check_layout(load_layout(path), tmp_path, FakeReader(tmp_path))
    assert ("kind/role", "items/talk/v1/memo.md") in {
        (item.rule.identifier, item.path) for item in findings
    }


JUDGED_BY_ANAGRAPHE = {"kind/role", "role/area", "link/direction"}
"""The rules on the metadata and the links of a file, which the exemptions restrict."""


def test_exemptions_apply_to_the_rules_on_metadata_and_links_only(tmp_path: Path) -> None:
    """An exempt file escapes three rules; each other rule reports the same findings."""
    layout_data = dict(LAYOUT)
    layout_data["kinds"] = [dict(kind) for kind in LAYOUT["kinds"]]
    layout_data["kinds"][1]["role"] = "memo"
    layout = load_layout(repository(tmp_path, layout_data))
    every = check_layout(layout, tmp_path, FakeReader(tmp_path))
    exempt = FakeReader(tmp_path, exempt=("work/", "items/", "notes/"))
    kept = check_layout(layout, tmp_path, exempt)
    assert JUDGED_BY_ANAGRAPHE <= {item.rule.identifier for item in every}
    assert kept == [item for item in every if item.rule.identifier not in JUDGED_BY_ANAGRAPHE]


def test_the_rules_on_names_read_hidden_files(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Anagraphe exempts a hidden file, whose name and text the layout still governs."""
    hidden = tmp_path / ".config" / "plan.md"
    hidden.parent.mkdir()
    hidden.write_text("---\nrole: term\n---\nSee old/a.md.\n", encoding="utf-8")
    layout_data = dict(LAYOUT)
    layout_data["kinds"] = [dict(kind) for kind in LAYOUT["kinds"]]
    del layout_data["kinds"][0]["within"]
    pytest.importorskip("anagraphe_read")
    repository(tmp_path, layout_data)
    monkeypatch.chdir(tmp_path)
    result = CliRunner().invoke(
        app, ["layout", "check", "--layout", "layout.yml", "--format", "sarif"]
    )
    assert result.exit_code == 1
    found_rules = {
        rule for rule, path in rule_paths(json.loads(result.output)) if path == ".config/plan.md"
    }
    assert found_rules == {"kind/placement", "path/retired"}


def test_the_log_conforms_to_the_findings_profile(tmp_path: Path) -> None:
    profile = pytest.importorskip("elenchos.profile")
    layout = load_layout(repository(tmp_path))
    log = sarif_log(check_layout(layout, tmp_path, FakeReader(tmp_path)))
    assert profile.violations(log) == []
    assert profile.violations(sarif_log([], "the layout cannot be read")) == []


@pytest.mark.parametrize(
    ("edit", "message"),
    [
        (lambda data: data["folders"][0].update(requires=["ghost"]), "ghost"),
        (lambda data: data["kinds"][0].update({"in": ["nowhere"]}), "nowhere"),
        (lambda data: data["links"]["forbidden"][0].update(to=["elsewhere"]), "elsewhere"),
        (lambda data: data.update(extends="missing.yml"), "absent"),
        (lambda data: data.update(unknown=1), "unknown"),
    ],
    ids=["unknown-kind", "unknown-folder-kind", "unknown-area", "absent-parent", "unknown-key"],
)
def test_an_invalid_layout_is_refused(tmp_path: Path, edit, message: str) -> None:
    import copy

    data = copy.deepcopy(LAYOUT)
    edit(data)
    with pytest.raises(LayoutError, match=message):
        load_layout(repository(tmp_path, data))


def test_the_default_layout_extends_and_is_overridden(tmp_path: Path) -> None:
    """The shipped layout supplies its tree, which the extending layout completes by name."""
    layout = load_layout(repository(tmp_path))
    names = {entry.name: entry for entry in layout.root}
    assert names["README.md"].required and names["LICENSE"].required
    assert "notes" in names and layout.untracked == ("data/**", "config/local/**")


def test_the_default_layout_admits_the_sphinx_configuration(tmp_path: Path) -> None:
    """Code under docs/ is misplaced, except the configuration of Sphinx in docs/_src/."""
    path = repository(tmp_path)
    for rel in ("docs/_src/conf.py", "docs/guide/example.py"):
        (tmp_path / rel).parent.mkdir(parents=True)
        (tmp_path / rel).write_text("VALUE = 1\n", encoding="utf-8")
    findings = check_layout(load_layout(path), tmp_path, FakeReader(tmp_path))
    misplaced = {item.path for item in findings if item.rule.identifier == "tree/misplaced"}
    assert misplaced == {"scripts/run.py", "docs/guide/example.py"}


def test_headings_skip_fenced_code() -> None:
    assert headings("## A\n```\n## B\n```\n## C\n") == ["A", "C"]


ANAGRAPHE_CONFIG = "settings/anagraphe.yml"


def checked_paths(root: Path, monkeypatch: pytest.MonkeyPatch, *options: str) -> tuple[int, dict]:
    """Run `stelion layout check` with the real reader of Anagraphe, from the root."""
    pytest.importorskip("anagraphe_read")
    repository(root)
    (root / ANAGRAPHE_CONFIG).parent.mkdir(parents=True)
    (root / ANAGRAPHE_CONFIG).write_text(
        "_schema: anagraphe:configuration@4\nexclude:\n  paths:\n    - work/\n",
        encoding="utf-8",
    )
    monkeypatch.chdir(root)
    result = CliRunner().invoke(
        app, ["layout", "check", "--layout", "layout.yml", "--format", "sarif", *options]
    )
    return result.exit_code, json.loads(result.output)


def rule_paths(log: dict) -> set[tuple[str, str]]:
    return {
        (item["ruleId"], item["locations"][0]["physicalLocation"]["artifactLocation"]["uri"])
        for item in log["runs"][0].get("results", [])
    }


def test_the_named_configuration_of_anagraphe_applies(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The exclusion declared in a file outside the accepted places applies once it is named."""
    status, log = checked_paths(tmp_path, monkeypatch, "--anagraphe-config", ANAGRAPHE_CONFIG)
    assert status == 1
    assert ("role/area", "work/b.md") not in rule_paths(log)
    assert ("link/direction", "notes/a.md") in rule_paths(log)


def test_a_configuration_outside_the_accepted_places_is_not_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    status, log = checked_paths(tmp_path, monkeypatch)
    assert status == 1
    assert ("role/area", "work/b.md") in rule_paths(log)


def test_a_missing_configuration_of_anagraphe_stops_the_check(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    status, log = checked_paths(tmp_path, monkeypatch, "--anagraphe-config", "settings/missing.yml")
    assert status == 2
    invocation = log["runs"][0]["invocations"][0]
    assert invocation["executionSuccessful"] is False
    assert "settings/missing.yml" in invocation["toolExecutionNotifications"][0]["message"]["text"]
