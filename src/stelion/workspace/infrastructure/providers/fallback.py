"""Fallback provider: reads a member that no other provider recognizes, without a metadata file."""

from __future__ import annotations

from pathlib import Path

from ...domain.project import MetadataStatus, ProjectMetadata
from ...domain.provider import FALLBACK, PROVIDERS
from .common import member_metadata


class FallbackProvider:
    """Read the folder name, the remote and the languages of a member without known packaging.

    The member has no metadata file of a provider, so its status is ``missing_metadata``.
    """

    name = FALLBACK

    def recognizes(self, member_dir: Path) -> bool:  # pylint: disable=unused-argument
        """Return ``True``: the fallback reads any member."""
        return True

    def read(self, member_dir: Path) -> ProjectMetadata:
        """Return the metadata of the member, without a version.

        Parameters
        ----------
        member_dir : Path
            Folder of the member.

        Returns
        -------
        ProjectMetadata
            Metadata of the member.
        """
        return member_metadata(
            member_dir,
            self.name,
            status=MetadataStatus.MISSING_METADATA,
            issue=f"{member_dir.name}: no metadata file of {', '.join(PROVIDERS)}",
        )
