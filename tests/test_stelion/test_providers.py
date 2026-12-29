"""Tests of the providers that read the members of a workspace, and of their selection.

Each provider reads the files of one packaging. The selector applies the order and the exceptions of
the manifest, and the registry and the editor workspace show the provider of each member.
"""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
from typing import Any

import pytest
import yaml
from typer.testing import CliRunner

from stelion.cli import app
from stelion.workspace.application.providers import ProviderSelector
from stelion.workspace.domain.manifest import DiscoveryConfig
from stelion.workspace.domain.project import MetadataStatus
from stelion.workspace.exceptions import ManifestValidationError
from stelion.workspace.infrastructure.manifest_codec import (
    default_workspace_manifest,
    manifest_to_dict,
    parse_workspace_manifest,
)
from stelion.workspace.infrastructure.providers.node import NodeProvider
from stelion.workspace.infrastructure.providers.python import PythonProvider
from stelion.workspace.infrastructure.providers.readme import ReadmeProvider
from stelion.workspace.infrastructure.providers.tex import TexProvider

runner = CliRunner()


@pytest.fixture(autouse=True)
def _no_root_from_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("STELION_ROOT", raising=False)


def _files(folder: Path, files: dict[str, str]) -> Path:
    for name, text in files.items():
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_text(text, encoding="utf-8")
    return folder


def _remote(folder: Path, url: str) -> None:
    subprocess.run(["git", "init", "-q", str(folder)], check=True)
    subprocess.run(["git", "-C", str(folder), "remote", "add", "origin", url], check=True)


TEX_PACKAGE = {
    "build.lua": 'module = "diakosmos"\npackageversion = "0.1.0"\n',
    "diakosmos-colors.sty": "\\ProvidesPackage{diakosmos-colors}\n",
    "README.md": "# Diakosmos\n\nDiakosmos provides a shared TeX style.\n",
}
"""A TeX package laid out as Diakosmos: a build file of l3build, a package and a README."""


def _selector(**discovery: Any) -> ProviderSelector:
    providers = {
        provider.name: provider for provider in (PythonProvider(), TexProvider(), NodeProvider())
    }
    return ProviderSelector(providers, ReadmeProvider(), DiscoveryConfig(scan_dirs=(), **discovery))


# --- Providers ------------------------------------------------------------------------------------


def test_a_tex_package_is_read_from_its_build_file(tmp_path: Path) -> None:
    member = _files(tmp_path / "diakosmos", TEX_PACKAGE)
    _remote(member, "git@github.com:owner/diakosmos.git")

    metadata = _selector().extract(member)

    assert metadata.provider == "tex"
    assert metadata.status == MetadataStatus.CURRENT
    assert (metadata.name, metadata.version) == ("diakosmos", "0.1.0")
    assert metadata.description == "Diakosmos provides a shared TeX style."
    assert metadata.homepage == "https://github.com/owner/diakosmos"
    assert str(metadata.github) == "owner/diakosmos"


def test_a_build_file_of_several_packages_names_the_folder(tmp_path: Path) -> None:
    member = _files(tmp_path / "scholia", {"build.lua": 'module  = ""\nmodules = {"a", "b"}\n'})

    metadata = TexProvider().read(member)

    assert (metadata.name, metadata.version, metadata.status) == (
        "scholia",
        None,
        MetadataStatus.CURRENT,
    )


def test_a_package_without_build_file_lacks_metadata(tmp_path: Path) -> None:
    member = _files(tmp_path / "style", {"style.sty": "\\ProvidesPackage{style}\n"})

    metadata = _selector().extract(member)

    assert (metadata.provider, metadata.status) == ("tex", MetadataStatus.MISSING_METADATA)
    assert "no build.lua" in metadata.issue


def test_a_node_package_is_read_from_package_json(tmp_path: Path) -> None:
    package = {
        "name": "ekphrasis",
        "version": "0.8.2",
        "description": "Fills YAML files.",
        "repository": {"type": "git", "url": "git+https://github.com/owner/ekphrasis.git"},
    }
    member = _files(tmp_path / "ekphrasis", {"package.json": json.dumps(package)})

    metadata = _selector().extract(member)

    assert metadata.provider == "node"
    assert (metadata.name, metadata.version, metadata.description) == (
        "ekphrasis",
        "0.8.2",
        "Fills YAML files.",
    )
    assert str(metadata.github) == "owner/ekphrasis"


@pytest.mark.parametrize("text", ["{", "[1, 2]"])
def test_an_unreadable_package_json_is_invalid(text: str, tmp_path: Path) -> None:
    member = _files(tmp_path / "broken", {"package.json": text})

    metadata = NodeProvider().read(member)

    assert metadata.status == MetadataStatus.INVALID_METADATA
    assert "invalid package.json" in metadata.issue


def test_a_member_without_known_files_is_read_by_the_readme(tmp_path: Path) -> None:
    member = _files(tmp_path / "notes", {"README.md": "# Notes\n\nNotes of a course.\n"})

    metadata = _selector().extract(member)

    assert (metadata.provider, metadata.status) == ("readme", MetadataStatus.MISSING_METADATA)
    assert metadata.description == "Notes of a course."
    assert metadata.version is None


# --- Selection ------------------------------------------------------------------------------------


BOTH = {"pyproject.toml": "[project]\nname = 'tool'\nversion = '1.0'\n", "tool.sty": ""}
"""A member that two providers recognize: a Python package that ships a TeX style."""


def test_the_first_provider_of_the_order_reads_a_member(tmp_path: Path) -> None:
    member = _files(tmp_path / "tool", BOTH)

    assert _selector().extract(member).provider == "python"
    assert _selector(providers=("tex", "python")).extract(member).provider == "tex"


def test_an_exception_names_the_provider_of_one_member(tmp_path: Path) -> None:
    member = _files(tmp_path / "tool", BOTH)

    metadata = _selector(member_providers={"tool": "readme"}).extract(member)

    assert metadata.provider == "readme"


def test_a_provider_left_out_of_the_order_reads_no_member(tmp_path: Path) -> None:
    member = _files(tmp_path / "style", {"style.sty": ""})

    selector = _selector(providers=("python",))

    assert not selector.recognizes(member)
    assert selector.extract(member).provider == "readme"


# --- The manifest ---------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("discovery", "message"),
    [
        ({"providers": ["python", "rust"]}, "unknown provider(s): rust"),
        ({"providers": ["readme"]}, "unknown provider(s): readme"),
        ({"providers": ["tex", "tex"]}, "names a provider twice"),
        ({"member_providers": {"tool": "rust"}}, "unknown provider(s): rust"),
    ],
)
def test_an_invalid_provider_is_rejected(
    discovery: dict[str, Any], message: str, tmp_path: Path
) -> None:
    raw = manifest_to_dict(default_workspace_manifest(tmp_path))
    raw["discovery"].update(discovery)

    with pytest.raises(ManifestValidationError, match=re.escape(message)):
        parse_workspace_manifest(raw, tmp_path)


def test_the_provider_settings_read_back_unchanged(tmp_path: Path) -> None:
    raw = manifest_to_dict(default_workspace_manifest(tmp_path))
    raw["discovery"].update(providers=["tex", "python"], member_providers={"keystone": "readme"})

    parsed = parse_workspace_manifest(raw, tmp_path)

    assert parsed.discovery.providers == ("tex", "python")
    assert dict(parsed.discovery.member_providers) == {"keystone": "readme"}
    assert manifest_to_dict(parsed)["discovery"] == raw["discovery"]


# --- The workspace ------------------------------------------------------------------------------


def _workspace(root: Path, discovery: dict[str, Any] | None = None) -> Path:
    _files(root / "repos" / "tool", {"pyproject.toml": "[project]\nname = 'tool'\n"})
    _files(root / "repos" / "diakosmos", TEX_PACKAGE)
    _files(root / "repos" / "plain", {"notes.txt": "no packaging"})
    raw = manifest_to_dict(default_workspace_manifest(root))
    raw["discovery"].update(scan_dirs=["repos"], include_self=False, **(discovery or {}))
    (root / "stelion.yml").write_text(yaml.safe_dump(raw, sort_keys=False), encoding="utf-8")
    result = runner.invoke(app, ["workspace", "sync", "--root", str(root)])
    assert result.exit_code == 0, result.output
    return root


def _registry(root: Path) -> dict[str, Any]:
    return yaml.safe_load((root / "projects.yml").read_text(encoding="utf-8"))["projects"]


def test_the_members_are_the_folders_that_a_provider_recognizes(tmp_path: Path) -> None:
    registry = _registry(_workspace(tmp_path))

    assert {name: entry["provider"] for name, entry in registry.items()} == {
        "diakosmos": "tex",
        "tool": "python",
    }
    assert registry["diakosmos"]["status"] == "current"
    assert registry["diakosmos"]["version"] == "0.1.0"


def test_markers_still_decide_the_members(tmp_path: Path) -> None:
    registry = _registry(_workspace(tmp_path, {"markers": ["notes.txt", "pyproject.toml"]}))

    assert {name: entry["provider"] for name, entry in registry.items()} == {
        "plain": "readme",
        "tool": "python",
    }
    assert "version" not in registry["plain"]


def test_the_editor_recommends_the_extensions_of_the_providers_in_use(tmp_path: Path) -> None:
    root = _workspace(tmp_path)

    workspace = json.loads((root / "dev-repos.code-workspace").read_text(encoding="utf-8"))
    recommended = workspace["extensions"]["recommendations"]

    assert "james-yu.latex-workshop" in recommended
    assert "ms-python.python" in recommended
    assert "dbaeumer.vscode-eslint" not in recommended
    assert recommended.index("mhutchie.git-graph") < recommended.index("ms-python.python")
    assert len(recommended) == len(set(recommended))
