"""Provider of TeX members: reads ``build.lua`` of l3build."""

from __future__ import annotations

import re
from pathlib import Path

from ...domain.project import MetadataStatus, ProjectMetadata
from .common import member_metadata

_ASSIGNMENT = re.compile(r'^\s*(module|packageversion)\s*=\s*"([^"]*)"', re.MULTILINE)
"""A top-level assignment of l3build that states the module or the version of a package."""


class TexProvider:
    """Read the module and the version of a TeX package from ``build.lua``.

    A member with a ``.sty`` or ``.cls`` file at its root and no ``build.lua`` is a TeX package
    without a metadata file, so it gets the status ``missing_metadata``.
    """

    name = "tex"

    def recognizes(self, member_dir: Path) -> bool:
        """Return whether the member holds ``build.lua``, or a ``.sty`` or ``.cls`` at its root."""
        if (member_dir / "build.lua").is_file():
            return True
        return any(next(member_dir.glob(pattern), None) for pattern in ("*.sty", "*.cls"))

    def read(self, member_dir: Path) -> ProjectMetadata:
        """Return the metadata of the member.

        The name is the ``module`` of ``build.lua``, or the folder name when the module is empty,
        as in a repository of several packages. The description comes from the README and the
        homepage from the GitHub remote.

        Parameters
        ----------
        member_dir : Path
            Folder of the member.

        Returns
        -------
        ProjectMetadata
            Metadata of the member.
        """
        build = member_dir / "build.lua"
        values: dict[str, str] = {}
        status = MetadataStatus.CURRENT
        issue = ""
        if build.is_file():
            values = _assignments(build.read_text(encoding="utf-8"))
        else:
            status = MetadataStatus.MISSING_METADATA
            issue = f"{member_dir.name}: no build.lua"
        return member_metadata(
            member_dir,
            self.name,
            name=values.get("module"),
            version=values.get("packageversion"),
            status=status,
            issue=issue,
        )


def _assignments(text: str) -> dict[str, str]:
    """Return the first values of ``module`` and ``packageversion`` that *text* assigns.

    Examples
    --------
    >>> _assignments('module = "diakosmos"\\n-- comment\\npackageversion = "0.1.0"\\n')
    {'module': 'diakosmos', 'packageversion': '0.1.0'}
    """
    values: dict[str, str] = {}
    for key, value in _ASSIGNMENT.findall(text):
        values.setdefault(key, value)
    return values
