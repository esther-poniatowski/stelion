"""Read the submodules that a repository declares in ``.gitmodules``, through ``git config``.

Git owns the format of ``.gitmodules``, with its quoting, its case rules and its includes, so the
file is read by ``git config --file`` instead of a parser of Stelion.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

from ..exceptions import WorkspaceError

_PATH_KEY = r"^submodule\..*\.path$"
"""Keys of ``.gitmodules`` that hold the path of a submodule."""


class GitConfigSubmoduleReader:
    """Read the submodule paths of a repository with ``git config --file .gitmodules``."""

    def paths(self, repo_dir: Path, *, strict: bool = False) -> dict[str, str]:
        """Return the path of each submodule of *repo_dir*, by the name of the submodule.

        Parameters
        ----------
        repo_dir : Path
            Folder that holds ``.gitmodules``.
        strict : bool
            Require a readable declaration and a successful enumeration for pin coverage.

        Returns
        -------
        dict[str, str]
            Submodule paths, relative to *repo_dir*, keyed by submodule name; empty when the
            repository declares no submodule or Git is unavailable.
        """
        gitmodules = repo_dir / ".gitmodules"
        if not gitmodules.is_file():
            if strict:
                raise WorkspaceError(f"Missing submodule declaration: {gitmodules}")
            return {}
        try:
            result = subprocess.run(
                ["git", "config", "--null", "--file", str(gitmodules), "--get-regexp", _PATH_KEY],
                capture_output=True,
                text=True,
                check=False,
            )
        except (OSError, UnicodeError) as exc:
            if strict:
                raise WorkspaceError(f"Cannot enumerate {gitmodules}: {exc}") from exc
            return {}
        if strict and (result.returncode not in (0, 1) or result.stderr.strip()):
            raise WorkspaceError(f"Cannot enumerate {gitmodules}: {result.stderr.strip()}")
        paths: dict[str, str] = {}
        # With --null Git separates each key from its value by a newline and ends the record
        # with NUL. Both the subsection name and the path may contain spaces.
        if not result.stdout:
            return paths
        if strict and not result.stdout.endswith("\0"):
            raise WorkspaceError(f"Incomplete submodule record in {gitmodules}")
        for record in result.stdout.removesuffix("\0").split("\0"):
            key, separator, path = record.partition("\n")
            name = key[len("submodule.") : -len(".path")]
            if not separator or not name or not path.strip() or name in paths:
                if strict:
                    raise WorkspaceError(f"Invalid submodule path in {gitmodules}: {record!r}")
                continue
            paths[name] = path
        return paths
