"""Readings shared by every provider: the languages, Git and the homepage."""

from __future__ import annotations

import subprocess
from pathlib import Path

from ...domain.project import GithubSlug, MetadataStatus, ProjectMetadata


_EXTENSION_MAP: dict[str, str] = {
    ".py": "Python",
    ".tex": "LaTeX",
    ".js": "JavaScript",
    ".ts": "TypeScript",
    ".rs": "Rust",
    ".go": "Go",
    ".sh": "Shell",
}


def detect_languages(member_dir: Path) -> tuple[str, ...]:
    """Return the languages of the source files of a member, in a fixed order.

    The search covers ``src/`` when it exists, else the whole member.

    Parameters
    ----------
    member_dir : Path
        Folder of the member.

    Returns
    -------
    tuple[str, ...]
        Language names found by file extension.
    """
    search_dir = member_dir / "src" if (member_dir / "src").is_dir() else member_dir
    found: list[str] = []
    for ext, lang in _EXTENSION_MAP.items():
        try:
            if next(search_dir.rglob(f"*{ext}"), None) is not None:
                found.append(lang)
        except PermissionError:
            continue
    return tuple(found)


def has_git(member_dir: Path) -> bool:
    """Return whether the member is a Git checkout.

    A submodule checkout holds a ``.git`` file instead of a folder, so both count.
    """
    return (member_dir / ".git").exists()


def remote_homepage(member_dir: Path) -> str | None:
    """Return the GitHub page of the remote ``origin`` of a member, or ``None``.

    Parameters
    ----------
    member_dir : Path
        Folder of the member.

    Returns
    -------
    str | None
        ``https://github.com/<owner>/<repo>`` when ``origin`` is a GitHub URL, else ``None``.
    """
    if not has_git(member_dir):
        return None
    try:
        result = subprocess.run(
            ["git", "-C", str(member_dir), "config", "--get", "remote.origin.url"],
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        return None
    slug = GithubSlug.from_url(result.stdout.strip()) if not result.returncode else None
    return f"https://github.com/{slug}" if slug else None


def member_metadata(
    member_dir: Path,
    provider: str,
    *,
    name: str | None = None,
    version: str | None = None,
    homepage: str | None = None,
    github: GithubSlug | None = None,
    status: MetadataStatus = MetadataStatus.CURRENT,
    issue: str = "",
) -> ProjectMetadata:
    """Return the metadata of a member from the fields that its metadata file states.

    The fallbacks are shared by every provider: the folder name for the name, the GitHub remote for
    the homepage, and the homepage for the GitHub repository. A provider reads no description: the
    registry takes it from a job.

    Parameters
    ----------
    member_dir : Path
        Folder of the member.
    provider : str
        Name of the provider that read the member.
    name, version, homepage, github : optional
        Fields that the metadata file states; an absent field takes its fallback.
    status : MetadataStatus
        Status of the reading of the metadata file.
    issue : str
        Description of a missing or unreadable metadata file.

    Returns
    -------
    ProjectMetadata
        Metadata of the member.
    """
    homepage = homepage or remote_homepage(member_dir)
    return ProjectMetadata(
        name=name or member_dir.name,
        path=member_dir,
        version=version or None,
        homepage=homepage,
        github=github or (GithubSlug.from_url(homepage) if homepage else None),
        has_git=has_git(member_dir),
        languages=detect_languages(member_dir),
        status=status,
        issue=issue,
        provider=provider,
    )
