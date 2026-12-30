"""Concrete bulk operation implementations."""

from __future__ import annotations

import shlex
from pathlib import Path
from typing import Callable

from ..application.protocols import CommandRunner
from ..domain.bulk import CommandRun, OutcomeStatus, ProjectOutcome
from ..domain.project import ProjectMetadata


class CommandOperation:
    """Run one command in the folder of each project, without a shell.

    The outcome of each project carries the run, with its exit status and its captured output. The
    command succeeds when its program exits with a status of success and, when the operation
    declares a log for the project, writes that log. Before the run, the operation deletes an
    earlier log and creates the folder of the log, so that a log left by an earlier run never
    counts.

    Parameters
    ----------
    label : str
        Label of the operation, such as ``exec: <command>`` or ``job: <name>``.
    arguments_for : Callable[[ProjectMetadata], tuple[str, ...]]
        Program and arguments to run for a project.
    runner : CommandRunner
        Backend used to invoke processes.
    exit_codes : frozenset[int], default frozenset({0})
        Exit statuses of success.
    log_for : Callable[[ProjectMetadata], Path | None] | None, default None
        Log that the command must write for a project, or None when it must write none.
    """

    def __init__(
        self,
        label: str,
        arguments_for: Callable[[ProjectMetadata], tuple[str, ...]],
        runner: CommandRunner,
        exit_codes: frozenset[int] = frozenset({0}),
        log_for: Callable[[ProjectMetadata], Path | None] | None = None,
    ) -> None:
        self._label = label
        self._arguments_for = arguments_for
        self._runner = runner
        self._exit_codes = exit_codes
        self._log_for = log_for

    @property
    def label(self) -> str:
        """Human-readable label describing this operation.

        Returns
        -------
        str
            Label given at construction.
        """
        return self._label

    def __call__(self, project: ProjectMetadata, *, dry_run: bool) -> ProjectOutcome:
        arguments = self._arguments_for(project)
        if dry_run:
            return ProjectOutcome(
                project.name,
                project.path,
                OutcomeStatus.SKIPPED,
                f"would run: {shlex.join(arguments)}",
                run=CommandRun(arguments, None),
            )
        log = None if self._log_for is None else self._log_for(project)
        if log is not None:
            try:
                log.unlink(missing_ok=True)
                log.parent.mkdir(parents=True, exist_ok=True)
            except OSError as exc:
                message = f"cannot prepare the log {log}: {exc}"
                return ProjectOutcome(
                    project.name, project.path, OutcomeStatus.FAILED, message, message
                )
        result = self._runner.run(arguments, project.path)
        run = CommandRun(arguments, result.return_code, result.stdout, result.stderr)
        if result.return_code not in self._exit_codes:
            return ProjectOutcome(
                project.name,
                project.path,
                OutcomeStatus.FAILED,
                "",
                result.stderr.strip(),
                run,
            )
        if log is not None and not log.is_file():
            message = f"no-log: the command wrote no log at {log}"
            return ProjectOutcome(
                project.name,
                project.path,
                OutcomeStatus.FAILED,
                message,
                message,
                run,
                missing_log=log,
            )
        return ProjectOutcome(
            project.name,
            project.path,
            OutcomeStatus.SUCCESS,
            result.stdout.strip(),
            run=run,
        )


class GitCommitOperation:
    """Stage tracked changes and commit, skipping clean working trees.

    Parameters
    ----------
    message : str
        Commit message to use.
    runner : CommandRunner
        Backend used to invoke git processes.
    """

    def __init__(self, message: str, runner: CommandRunner) -> None:
        self._message = message
        self._runner = runner

    @property
    def label(self) -> str:
        """Human-readable label describing this operation.

        Returns
        -------
        str
            Formatted label prefixed with ``commit:``.
        """
        return f"commit: {self._message}"

    def __call__(self, project: ProjectMetadata, *, dry_run: bool) -> ProjectOutcome:
        if not project.has_git:
            return ProjectOutcome(
                project.name,
                project.path,
                OutcomeStatus.SKIPPED,
                "no git repository",
            )
        status = self._runner.run(("git", "status", "--porcelain"), project.path)
        if status.return_code:
            return ProjectOutcome(
                project.name,
                project.path,
                OutcomeStatus.FAILED,
                "",
                status.stderr.strip(),
            )
        if not status.stdout.strip():
            return ProjectOutcome(
                project.name,
                project.path,
                OutcomeStatus.SKIPPED,
                "working tree clean",
            )
        if dry_run:
            return ProjectOutcome(
                project.name,
                project.path,
                OutcomeStatus.SKIPPED,
                f"would commit: {self._message}",
            )
        add_result = self._runner.run(("git", "add", "--update"), project.path)
        if add_result.return_code:
            return ProjectOutcome(
                project.name,
                project.path,
                OutcomeStatus.FAILED,
                "",
                add_result.stderr.strip(),
            )
        result = self._runner.run(
            ("git", "commit", "-m", self._message),
            project.path,
        )
        if result.return_code:
            return ProjectOutcome(
                project.name,
                project.path,
                OutcomeStatus.FAILED,
                "",
                result.stderr.strip(),
            )
        summary = result.stdout.strip().splitlines()[0] if result.stdout.strip() else "committed"
        return ProjectOutcome(
            project.name,
            project.path,
            OutcomeStatus.SUCCESS,
            summary,
        )


class GitPushOperation:
    """Push the current branch to a remote.

    Parameters
    ----------
    remote : str
        Remote name (e.g. ``"origin"``).
    branch : str
        Branch to push.
    runner : CommandRunner
        Backend used to invoke git processes.
    """

    def __init__(self, remote: str, branch: str, runner: CommandRunner) -> None:
        self._remote = remote
        self._branch = branch
        self._runner = runner

    @property
    def label(self) -> str:
        """Human-readable label describing this operation.

        Returns
        -------
        str
            Formatted label prefixed with ``push:``.
        """
        return f"push: {self._remote}/{self._branch}"

    def __call__(self, project: ProjectMetadata, *, dry_run: bool) -> ProjectOutcome:
        if not project.has_git:
            return ProjectOutcome(
                project.name,
                project.path,
                OutcomeStatus.SKIPPED,
                "no git repository",
            )
        if dry_run:
            return ProjectOutcome(
                project.name,
                project.path,
                OutcomeStatus.SKIPPED,
                f"would push to {self._remote}/{self._branch}",
            )
        result = self._runner.run(
            ("git", "push", self._remote, self._branch),
            project.path,
        )
        if result.return_code:
            return ProjectOutcome(
                project.name,
                project.path,
                OutcomeStatus.FAILED,
                "",
                result.stderr.strip(),
            )
        # git push writes progress to stderr
        detail = result.stderr.strip() or "up to date"
        return ProjectOutcome(
            project.name,
            project.path,
            OutcomeStatus.SUCCESS,
            detail,
        )
