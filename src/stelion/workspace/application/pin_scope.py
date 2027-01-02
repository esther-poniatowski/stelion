"""Select repositories for pin inspection without changing workspace membership."""

from pathlib import Path

from ..domain.manifest import WorkspaceManifest
from ..domain.project import MetadataStatus, ProjectInventory, ProjectMetadata
from ..exceptions import WorkspaceError
from .discovery import has_git, matches_any
from .protocols import SubmoduleReader


def pin_subjects(
    manifest: WorkspaceManifest, inventory: ProjectInventory, submodules: SubmoduleReader
) -> ProjectInventory:
    """Combine inventory and scan paths, expanding only explicitly selected submodules."""
    root = manifest.manifest_dir
    dependencies = manifest.dependencies
    projects = {member.path.resolve(): member for member in inventory.projects}
    for path in (*manifest.discovery.scan_dirs, *manifest.discovery.extra_paths):
        source = (root / path).resolve()
        if not source.is_dir():
            raise WorkspaceError(f"Missing discovery path for pin inspection: {source}")
    for path in dependencies.scan_paths:
        folder = (root / path).resolve()
        if not folder.is_dir():
            raise WorkspaceError(f"Missing pin scan path: {folder}")
        projects.setdefault(
            folder, ProjectMetadata(name=folder.name, path=folder, has_git=has_git(folder))
        )

    selections = dict(dependencies.pin_submodules)
    if manifest.discovery.submodules:
        selections.setdefault(".", manifest.discovery.submodules)
    for path, patterns in selections.items():
        parent = (root / path).resolve()
        if parent != root and parent not in projects:
            raise WorkspaceError(f"Unknown pin scan root: {parent}")
        for relative in submodules.paths(parent, strict=True).values():
            if matches_any(relative, patterns):
                folder = (parent / relative).resolve()
                if not folder.is_relative_to(parent) or folder == parent:
                    raise WorkspaceError(f"Submodule outside pin scan root: {relative}")
                if not has_git(folder):
                    raise WorkspaceError(f"Uninitialized pin consumer: {folder}")
                projects.setdefault(
                    folder, ProjectMetadata(name=folder.name, path=folder, has_git=True)
                )

    names: dict[str, Path] = {}
    for folder, member in projects.items():
        if member.status == MetadataStatus.UNINITIALIZED or not folder.is_dir():
            raise WorkspaceError(f"Unavailable pin consumer: {folder}")
        if member.name in names:
            raise WorkspaceError(
                f"Ambiguous pin consumer {member.name!r}: {names[member.name]} and {folder}"
            )
        names[member.name] = folder
    return ProjectInventory(projects=tuple(projects.values()))
