"""Subprocess-based command runner for bulk operations."""

from __future__ import annotations

import subprocess
from pathlib import Path

from ..application.protocols import CommandResult


class SubprocessCommandRunner:
    """Run commands via subprocess with captured output."""

    def run(self, args: tuple[str, ...], cwd: Path) -> CommandResult:
        """Execute *args* in *cwd* and return the captured result.

        Parameters
        ----------
        args : tuple[str, ...]
            Command and arguments to execute.
        cwd : Path
            Working directory for the subprocess.

        Returns
        -------
        CommandResult
            Captured stdout, stderr, and return code. A program that cannot be found returns 127
            and one that cannot run returns 126, the statuses that a POSIX shell gives them, with
            the error of the system as stderr.
        """
        try:
            proc = subprocess.run(
                args,
                cwd=cwd,
                capture_output=True,
                text=True,
                check=False,
            )
        except FileNotFoundError as exc:
            return CommandResult(127, "", str(exc))
        except PermissionError as exc:
            return CommandResult(126, "", str(exc))
        return CommandResult(proc.returncode, proc.stdout, proc.stderr)
