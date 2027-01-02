"""Parse stelion.yml into a WorkspaceManifest."""

from __future__ import annotations

from collections.abc import Hashable
from pathlib import Path
from typing import Any, Mapping

import yaml

from ..domain.manifest import WorkspaceManifest
from ..exceptions import ManifestValidationError
from .manifest_codec import parse_workspace_manifest


class _ManifestLoader(yaml.SafeLoader):
    """Reject duplicate explicit keys before YAML merge keys supply inherited values."""

    def construct_mapping(self, node: yaml.MappingNode, deep: bool = False) -> dict[Any, Any]:
        """Preserve explicit overrides of inherited keys and reject repeated assignments."""
        keys: set[object] = set()
        for key_node, _ in node.value:
            if key_node.tag == "tag:yaml.org,2002:merge":
                key = "<<"
            else:
                key = self.construct_object(key_node, deep=deep)
            if not isinstance(key, Hashable):
                raise yaml.constructor.ConstructorError(
                    "while reading a manifest mapping",
                    node.start_mark,
                    "unhashable key",
                    key_node.start_mark,
                )
            if key in keys:
                raise yaml.constructor.ConstructorError(
                    "while reading a manifest mapping",
                    node.start_mark,
                    f"duplicate key {key!r}",
                    key_node.start_mark,
                )
            keys.add(key)
        return super().construct_mapping(node, deep=deep)


def load_manifest_mapping(path: Path, *, label: str = "Manifest") -> Mapping[str, object]:
    """Load a YAML mapping used as a manifest or manifest overlay.

    Parameters
    ----------
    path : Path
        YAML file to load.
    label : str
        Object name used in validation errors.

    Returns
    -------
    Mapping[str, object]
        Parsed top-level mapping.

    Raises
    ------
    FileNotFoundError
        If *path* does not exist.
    ManifestValidationError
        If the YAML is invalid or its top level is not a mapping.
    """
    path = path.resolve()
    if not path.is_file():
        raise FileNotFoundError(f"{label} not found: {path}")

    try:
        raw = yaml.load(path.read_text(encoding="utf-8"), Loader=_ManifestLoader)
    except yaml.YAMLError as exc:
        raise ManifestValidationError(f"Invalid {label.lower()} YAML in {path}: {exc}") from exc
    if not isinstance(raw, Mapping):
        raise ManifestValidationError(f"{label} must contain a YAML mapping: {path}")
    return raw


def load_manifest(path: Path, root: Path | None = None) -> WorkspaceManifest:
    """Load and validate a workspace manifest from a YAML file.

    Parameters
    ----------
    path : Path
        Absolute or relative path to ``stelion.yml``.
    root : Path | None
        Root of the workspace, against which the paths written in the manifest are resolved.
        Defaults to the folder of the manifest, for a manifest placed at the root.

    Returns
    -------
    WorkspaceManifest
        Fully parsed and typed manifest.

    Raises
    ------
    FileNotFoundError
        If the manifest file does not exist.
    ValueError
        If required fields are missing or invalid.
    """
    path = path.resolve()
    raw = load_manifest_mapping(path)
    manifest_dir = root.resolve() if root is not None else path.parent
    return parse_workspace_manifest(raw, manifest_dir)
