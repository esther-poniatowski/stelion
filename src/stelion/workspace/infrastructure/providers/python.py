"""Provider of Python members: reads ``pyproject.toml``."""

from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Any

from ...domain.project import MetadataStatus, ProjectMetadata
from .common import member_metadata


class PythonProvider:
    """Read the table ``[project]`` of ``pyproject.toml``."""

    name = "python"

    def recognizes(self, member_dir: Path) -> bool:
        """Return whether the member holds ``pyproject.toml``."""
        return (member_dir / "pyproject.toml").is_file()

    def read(self, member_dir: Path) -> ProjectMetadata:
        """Return the metadata of the member.

        The description falls back on the README, and the homepage on the GitHub remote. A file
        that cannot be parsed gives the status ``invalid_metadata``.

        Parameters
        ----------
        member_dir : Path
            Folder of the member.

        Returns
        -------
        ProjectMetadata
            Metadata of the member.
        """
        data: dict[str, Any] = {}
        status = MetadataStatus.CURRENT
        issue = ""
        try:
            with open(member_dir / "pyproject.toml", "rb") as handle:
                data = tomllib.load(handle)
        except tomllib.TOMLDecodeError as exc:
            status = MetadataStatus.INVALID_METADATA
            issue = f"{member_dir.name}: invalid pyproject.toml ({exc})"
        project = data.get("project", {})
        return member_metadata(
            member_dir,
            self.name,
            name=project.get("name"),
            description=project.get("description", ""),
            version=project.get("version"),
            homepage=project.get("urls", {}).get("homepage"),
            status=status,
            issue=issue,
        )
