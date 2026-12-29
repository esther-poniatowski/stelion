"""Composition of the comparison commands: wires the scanners and parsers of comparison.

The comparison of trees and files across members uses its own services, so its wiring lives apart
from the composition root of the workspace, which supplies the resolved workspace context.
"""

from __future__ import annotations

from dataclasses import dataclass

from .application.bulk import select_projects
from .application.comparison import compare_files, compare_trees
from .application.protocols import FileReader, SpecLoader, StructuredParser, TreeScanner
from .composition import WorkspaceContext
from .domain.bulk import ProjectFilter
from .domain.comparison import FileReport, FileTarget, TreeReport, TreeTarget
from .domain.project import ProjectMetadata
from .exceptions import WorkspaceError
from .infrastructure.file_ops import LocalFileReader
from .infrastructure.spec_loader import YamlSpecLoader
from .infrastructure.structured_parsers import (
    DispatchingParser,
    JsonParser,
    MarkdownSectionParser,
    TomlParser,
    YamlParser,
)
from .infrastructure.tree_scanner import LocalTreeScanner


@dataclass(frozen=True)
class ComparisonServices:
    """Container for cross-project comparison infrastructure."""

    scanner: TreeScanner
    """Scans project directories for file-tree snapshots."""
    parser: StructuredParser
    """Parses structured file content into nested dicts."""
    spec_loader: SpecLoader
    """Loads comparison instruction files into typed specifications."""
    reader: FileReader
    """Reads file content from disk."""


def create_comparison_services() -> ComparisonServices:
    """Build the infrastructure services for comparison operations.

    Returns
    -------
    ComparisonServices
        Wired comparison infrastructure container.
    """
    return ComparisonServices(
        scanner=LocalTreeScanner(),
        parser=DispatchingParser(
            {
                ".toml": TomlParser(),
                ".yaml": YamlParser(),
                ".yml": YamlParser(),
                ".json": JsonParser(),
                ".md": MarkdownSectionParser(),
            }
        ),
        spec_loader=YamlSpecLoader(),
        reader=LocalFileReader(),
    )


def run_compare_trees(
    ctx: WorkspaceContext,
    services: ComparisonServices,
    target: TreeTarget,
    *,
    filter_: ProjectFilter | None = None,
) -> TreeReport:
    """Select projects and compare their directory structures.

    Parameters
    ----------
    ctx : WorkspaceContext
        Resolved workspace state.
    services : ComparisonServices
        Infrastructure services for tree scanning.
    target : TreeTarget
        Specification of the tree comparison to perform.
    filter_ : ProjectFilter | None
        Optional filter to narrow the target project set.

    Returns
    -------
    TreeReport
        Cross-project tree comparison report.
    """
    projects = _select_comparison_projects(ctx, filter_ or ProjectFilter())
    return compare_trees(projects, target, services.scanner)


def run_compare_files(
    ctx: WorkspaceContext,
    services: ComparisonServices,
    target: FileTarget,
    *,
    filter_: ProjectFilter | None = None,
) -> FileReport:
    """Select projects and compare specific files across them.

    Parameters
    ----------
    ctx : WorkspaceContext
        Resolved workspace state.
    services : ComparisonServices
        Infrastructure services for file reading and parsing.
    target : FileTarget
        Specification of the file comparison to perform.
    filter_ : ProjectFilter | None
        Optional filter to narrow the target project set.

    Returns
    -------
    FileReport
        Cross-project file comparison report.
    """
    projects = _select_comparison_projects(ctx, filter_ or ProjectFilter())
    return compare_files(projects, target, services.reader, services.parser)


def _select_comparison_projects(
    ctx: WorkspaceContext,
    filter_: ProjectFilter,
) -> tuple[ProjectMetadata, ...]:
    """Select and validate that at least 2 projects are available.

    Parameters
    ----------
    ctx : WorkspaceContext
        Resolved workspace state.
    filter_ : ProjectFilter
        Filter to narrow the target project set.

    Returns
    -------
    tuple[ProjectMetadata, ...]
        Selected projects (guaranteed at least 2).
    """
    projects = select_projects(ctx.inventory, filter_=filter_)
    if len(projects) < 2:
        raise WorkspaceError("Comparison requires at least 2 projects.")
    return projects
