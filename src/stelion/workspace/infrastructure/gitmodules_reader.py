"""Read the submodules that a repository declares in ``.gitmodules``, through ``git config``.

Git owns the format of ``.gitmodules``, with its quoting, its case rules and its includes, so the
file is read by ``git config --file`` instead of a parser of Stelion.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

_PATH_KEY = r"^submodule\..*\.path$"
"""Keys of ``.gitmodules`` that hold the path of a submodule."""


class GitConfigSubmoduleReader:
    """Read the submodule paths of a repository with ``git config --file .gitmodules``."""

    def paths(self, repo_dir: Path) -> dict[str, str]:
        """Return the path of each submodule of *repo_dir*, by the name of the submodule.

        Parameters
        ----------
        repo_dir : Path
            Folder that holds ``.gitmodules``.

        Returns
        -------
        dict[str, str]
            Submodule paths, relative to *repo_dir*, keyed by submodule name; empty when the
            repository declares no submodule or Git is unavailable.
        """
        gitmodules = repo_dir / ".gitmodules"
        if not gitmodules.is_file():
            return {}
        try:
            result = subprocess.run(
                ["git", "config", "--file", str(gitmodules), "--get-regexp", _PATH_KEY],
                capture_output=True,
                text=True,
                check=False,
            )
        except OSError:
            return {}
        paths: dict[str, str] = {}
        for line in result.stdout.splitlines():
            key, _, path = line.partition(" ")
            name = key[len("submodule.") : -len(".path")]
            paths[name] = path.strip()
        return paths
