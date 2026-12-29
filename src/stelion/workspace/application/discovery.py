"""Project discovery use-case."""

from __future__ import annotations

from pathlib import Path

from ..domain.manifest import DiscoveryConfig
from ..domain.project import ProjectInventory, ProjectMetadata
from .protocols import MetadataExtractor


def discover_projects(
    config: DiscoveryConfig,
    extractor: MetadataExtractor,
    manifest_dir: Path,
) -> ProjectInventory:
    """Scan directories for members and read each through its provider.

    A folder is a member when it holds one of ``config.markers``, or, without markers, when a
    provider recognizes it. A path of ``config.extra_paths`` is always a member.

    Parameters
    ----------
    config : DiscoveryConfig
        Discovery rules from the workspace manifest.
    extractor : MetadataExtractor
        Reader that recognizes members and reads each through its provider.
    manifest_dir : Path
        Absolute path to the directory containing stelion.yml.

    Returns
    -------
    ProjectInventory
        All discovered projects with their metadata.
    """
    projects: list[ProjectMetadata] = []
    seen: set[Path] = set()

    for scan_dir_str in config.scan_dirs:
        scan_dir = (manifest_dir / scan_dir_str).resolve()
        if not scan_dir.is_dir():
            continue
        for child in sorted(scan_dir.iterdir()):
            if not child.is_dir():
                continue
            if child.name in config.exclude:
                continue
            if child.name.startswith("."):
                continue
            if not _is_member(child, config.markers, extractor):
                continue
            resolved = child.resolve()
            if resolved not in seen:
                seen.add(resolved)
                projects.append(extractor.extract(child))

    for extra_path_str in config.extra_paths:
        extra_path = (manifest_dir / extra_path_str).resolve()
        if extra_path.is_dir() and extra_path not in seen:
            seen.add(extra_path)
            projects.append(extractor.extract(extra_path))

    return ProjectInventory(projects=tuple(projects))


def _is_member(directory: Path, markers: tuple[str, ...], extractor: MetadataExtractor) -> bool:
    """Return whether *directory* holds a marker, or, without markers, a provider reads it."""
    if markers:
        return _has_marker(directory, markers)
    return extractor.recognizes(directory)


def _has_marker(directory: Path, markers: tuple[str, ...]) -> bool:
    """Check whether a directory contains at least one marker file.

    Markers can be exact filenames (``pyproject.toml``) or glob patterns
    (``*.sty``, ``*.cls``) to match projects without standard Python packaging.

    Parameters
    ----------
    directory : Path
        Directory to inspect.
    markers : tuple[str, ...]
        Filenames or glob patterns to look for.

    Returns
    -------
    bool
        True if at least one marker is found.
    """
    try:
        for marker in markers:
            if "*" in marker or "?" in marker:
                if next(directory.glob(marker), None) is not None:
                    return True
            elif (directory / marker).exists():
                return True
        return False
    except PermissionError:
        return False
