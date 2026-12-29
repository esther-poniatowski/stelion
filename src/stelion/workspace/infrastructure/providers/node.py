"""Provider of Node members: reads ``package.json``."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ...domain.project import GithubSlug, MetadataStatus, ProjectMetadata
from .common import member_metadata


class NodeProvider:
    """Read the name, version, description and homepage of ``package.json``."""

    name = "node"

    def recognizes(self, member_dir: Path) -> bool:
        """Return whether the member holds ``package.json``."""
        return (member_dir / "package.json").is_file()

    def read(self, member_dir: Path) -> ProjectMetadata:
        """Return the metadata of the member.

        The GitHub repository comes from ``homepage``, else from ``repository``, else from the
        remote. A file that cannot be parsed gives the status ``invalid_metadata``.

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
            loaded = json.loads((member_dir / "package.json").read_text(encoding="utf-8"))
            if not isinstance(loaded, dict):
                raise ValueError("the root is not an object")
            data = loaded
        except ValueError as exc:
            status = MetadataStatus.INVALID_METADATA
            issue = f"{member_dir.name}: invalid package.json ({exc})"
        repository = data.get("repository")
        repository_url = repository.get("url") if isinstance(repository, dict) else repository
        homepage = data.get("homepage")
        github = GithubSlug.from_url(homepage) if isinstance(homepage, str) else None
        if github is None and isinstance(repository_url, str):
            github = GithubSlug.from_url(repository_url)
        return member_metadata(
            member_dir,
            self.name,
            name=data.get("name"),
            description=data.get("description") or "",
            version=data.get("version"),
            homepage=homepage,
            github=github,
            status=status,
            issue=issue,
        )
