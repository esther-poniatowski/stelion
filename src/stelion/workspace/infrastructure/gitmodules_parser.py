"""Parse .gitmodules files to detect git submodule dependency edges."""

from __future__ import annotations

from pathlib import Path

from ..domain.dependency import (
    DependencyEdge,
    DependencyKind,
    DependencyMechanism,
    EdgeProvenance,
)
from .gitmodules_reader import GitConfigSubmoduleReader


def scan_gitmodules(project_dir: Path, all_project_names: set[str]) -> list[DependencyEdge]:
    """Scan a project's .gitmodules for ecosystem-internal submodule dependencies.

    Only submodules whose name matches a known ecosystem project are returned.

    Parameters
    ----------
    project_dir : Path
        Root directory of the project containing ``.gitmodules``.
    all_project_names : set[str]
        Known project names in the ecosystem.

    Returns
    -------
    list[DependencyEdge]
        Dependency edges for submodules that reference ecosystem projects.
    """
    edges: list[DependencyEdge] = []
    for name, submodule_path in GitConfigSubmoduleReader().paths(project_dir).items():
        section = f'submodule "{name}"'
        # Extract the bare project name from the submodule path (e.g. "vendor/example" -> "example")
        dep_name = Path(submodule_path).name if submodule_path else ""

        if dep_name in all_project_names:
            edges.append(
                DependencyEdge(
                    dependent=project_dir.name,
                    dependency=dep_name,
                    kind=DependencyKind.CONTENT_SUBMODULE,
                    mechanism=DependencyMechanism.GIT_SUBMODULE,
                    source_declaration=f".gitmodules:{section}",
                    version_policy="pinned_commit",
                    optional=False,
                    provenance=EdgeProvenance.AUTOMATIC,
                    integration_path=submodule_path,
                )
            )

    return edges
