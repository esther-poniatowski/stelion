# stelion

[![Maintenance](https://img.shields.io/maintenance/yes/2026)]()
[![Last Commit](https://img.shields.io/github/last-commit/esther-poniatowski/stelion)](https://github.com/esther-poniatowski/stelion/commits/main)
[![Python](https://img.shields.io/badge/python-%E2%89%A53.12-blue)](https://www.python.org/)
[![License: GPL](https://img.shields.io/badge/License-GPL--3.0-yellow.svg)](https://opensource.org/licenses/GPL-3.0)

Keeps multiple Python projects consistent within a shared workspace.

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Quick Start](#quick-start)
- [Documentation](#documentation)
- [Contributing](#contributing)
- [Acknowledgments](#acknowledgments)
- [License](#license)

## Overview

Stelion manages consistency across a multi-project Python ecosystem. The tool operates at five levels:

1. **Workspace management** — discovers projects on disk, generates a unified VS Code workspace, a project registry, a dependency graph, and a shared Conda environment from a single declarative manifest (`stelion.yml`). Bootstraps new projects from a template repository with placeholder substitution.
2. **Submodule synchronization** — propagates a commit across all replicas of a dependency: local clone, superproject submodule pointers, and remote.
3. **Bulk operations** — runs commands across all or a filtered subset of discovered projects, including structured git operations (commit, push) and the jobs of the manifest, with per-project outcome reporting.
4. **Cross-project comparison** — compares directory structures or file contents across selected projects with hierarchical matching, variant grouping, and structured field-level diffing.
5. **Repository synchronization** (planned) — synchronizes shared files across repositories while preserving project-specific modifications, with token-level diffing, three-way merge, and configurable template substitution.

### Motivation

Distinct development projects often share configurations, environments, and tool settings. Keeping files consistent while supporting project-specific adjustments is a recurring challenge:

- Duplicating files manually with targeted edits becomes unsustainable as projects evolve.
- Templates replicate files automatically but cannot handle precise adjustments specific to each project.
- Standard diff tools cannot compare individual files across projects, and their diffs miss structural changes such as reordered blocks or substituted placeholders.

### Advantages

- **Workspace generation** — a single `stelion.yml` manifest drives the creation of VS Code workspace files, project indexes, dependency graphs, and shared Conda environments.
- **Project bootstrapping** — new projects inherit their structure from a template repository with automated placeholder substitution and registration.
- **Bulk operations** — commit, push, or run arbitrary commands across all projects (or a filtered subset) in a single invocation.
- **Cross-project comparison** — compare directory layouts or specific files (TOML, YAML, JSON, Markdown) across projects with hierarchical matching, variant grouping, and structured field-level diffing.
- **Cross-project coherence** — shared configuration files stay consistent across projects while permitting local deviations.

---

## Features

### Workspace Management (implemented)

- [X] Discover projects by scanning directories, and read each through the provider of its packaging: Python, TeX, Node, or none.
- [X] Generate VS Code multi-root workspace files from discovered projects.
- [X] Generate project registry (`projects.yml`) with status, provider, language detection, and the description that a job prints.
- [X] Generate a typed dependency graph with self-contained edge records.
- [X] Generate shared Conda environment from merged project environments.
- [X] Bootstrap new projects from a configured template by replacing placeholders.
- [X] Register existing projects into workspace artifacts and persist discovery config when needed.
- [X] Detect drift between generated files and current project state.
- [X] Auto-generate a consumer-agnostic manifest with destination-derived defaults.
- [X] Compose consumer overlays with canonical defaults and validate the complete manifest.
- [X] Ship VS Code workspace defaults as package data, with the extensions of each provider in use.

### Submodule Synchronization (implemented)

- [X] Propagate a commit from a local repo to all superproject submodule pointers and the remote.
- [X] Propagate a commit from one superproject's submodule to the local clone, the remote, and all other superprojects.
- [X] Fetch and propagate a remote HEAD to the local clone and all superproject submodule pointers.
- [X] Dry-run mode for safe inspection of planned updates.
- [X] Optional auto-commit of submodule pointer changes in each superproject.
- [X] Per-action error resilience: failures in one replica do not abort the rest.

### Bulk Operations (implemented)

- [X] Run an arbitrary shell command in each project directory.
- [X] Run the jobs of the manifest, each a command of another tool on chosen members, and report the exit status of each member.
- [X] Stage tracked changes and commit across projects with a shared message.
- [X] Push the current branch to a remote across projects.
- [X] Filter target projects by name, regex pattern, git presence, or exclusion list.
- [X] Dry-run mode for safe inspection of planned operations.
- [X] Per-project error resilience: failures in one project do not abort the rest.
- [X] Tabular outcome reporting with per-project status (success, skipped, failed).

### Cross-Project Comparison (implemented)

- [X] Compare directory structures across projects with hierarchical matching (directories first, then files).
- [X] Infer file correspondence via three-pass matching: exact, case-insensitive, and fuzzy.
- [X] Report per-project presence and absence for every matched node (N-way, not pairwise).
- [X] Compare structured files (TOML, YAML, JSON) field by field with dotted-path diffing.
- [X] Compare unstructured files (Markdown, text) via variant grouping and pairwise similarity.
- [X] Filter compared fields with selectors and remap project-specific paths with overrides.
- [X] Load complex comparison specifications from a declarative YAML instruction file.
- [X] Output as Rich terminal tables or machine-parseable YAML.
- [X] Per-file error resilience: read or parse failures do not abort the comparison.

### Repository Layout (implemented)

- [X] Check a repository against a [layout](docs/guide/layout.md) that its consumer declares, in the format `stelion:layout@1`: kinds of folder and of file, roles per area, forbidden link directions, retired paths, and the root entries, placements and limits of the tree.
- [X] Ship the schema of the format and a default `project` layout, which a layout extends by name.

### Repository Synchronization (planned)

- [ ] Synchronize and adapt file versions across repositories.
- [ ] Configure mappings between local and remote versions.
- [ ] Merge versions with standard conflict markers (three-way scheme).
- [ ] Fill templates by replacing placeholders via configurable rules.
- [ ] Dry-run and verbose modes for safe inspection.
- [ ] Extend merge, diff, and template strategies via plugins.

---

## Quick Start

Initialize a workspace in a directory containing sibling projects:

```sh
cd dev/
stelion workspace init
```

Re-scan projects and update generated files:

```sh
stelion workspace sync
```

---

## Documentation

| Guide | Content |
| ----- | ------- |
| [Installation](docs/guide/installation.md) | Prerequisites, setup through pip or from source |
| [Usage](docs/guide/usage.md) | Workflows and command overview |
| [CLI Reference](docs/guide/cli-reference.md) | Full command registry and options |
| [Bulk Operations](docs/guide/bulk-operations.md) | exec, commit, push across projects |
| [Jobs](docs/guide/jobs.md) | Commands of other tools declared in the manifest |
| [Members and Providers](docs/guide/members.md) | Discovery of members and the providers that read them |
| [Dependency Graph](docs/guide/dependency-graph.md) | Edge kinds, sources, mechanisms and policy |
| [Submodule Sync](docs/guide/submodule-sync.md) | Propagating commits across replicas |
| [Comparison](docs/guide/comparison.md) | Tree and file comparison commands |
| [Integration Policy](docs/guide/integration-policy.md) | Mechanisms, pinning, optional dependencies |

Full API documentation and rendered guides are also available at [esther-poniatowski.github.io/stelion](https://esther-poniatowski.github.io/stelion/).

---

## Contributing

Contribution guidelines are described in [CONTRIBUTING.md](CONTRIBUTING.md).

---

## Acknowledgments

### Authors

**Author**: @esther-poniatowski

For academic use, the GitHub "Cite this repository" feature generates citations in various formats. The [citation metadata](CITATION.cff) file is also available.

### Third-Party Dependencies

- **[PyYAML](https://pyyaml.org/)** — YAML configuration parsing.
- **[Hodegos](https://github.com/esther-poniatowski/hodegos)** — Root of a workspace and places of `stelion.yml`, as its [specification](https://github.com/esther-poniatowski/hodegos/blob/main/docs/specification.md) states.
- **[Typer](https://typer.tiangolo.com/)** — CLI interface.
- **[Rich](https://rich.readthedocs.io/)** — Terminal output formatting.

---

## License

This project is licensed under the terms of the [GNU General Public License v3.0](LICENSE).
