# stelion

![Maintenance](https://img.shields.io/maintenance/yes/2026)
[![Last Commit](https://img.shields.io/github/last-commit/esther-poniatowski/stelion)](https://github.com/esther-poniatowski/stelion/commits/main)
[![Python](https://img.shields.io/badge/python-%E2%89%A53.12-blue)](https://www.python.org/)
[![License: GPL](https://img.shields.io/badge/License-GPL--3.0-yellow.svg)](https://opensource.org/licenses/GPL-3.0)

Coordinates projects of any kind within a shared workspace.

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

The members of a workspace are discovered by Stelion, which coordinates operations across them. The selection of the members, their readers, the generated files and the jobs are configured in the file `stelion.yml`.

A layout check can be run on every selected repository by a job. The rules of the check are owned by Architekta, whereas the selection of the members and the report of their outcomes belong to Stelion. Under the approved plan, templates will be rendered and updated by Copier. With the current command `workspace new`, a project is created from a local template, and the workspace files must be regenerated in a separate step. [Repository roles](docs/adr/repository-roles.md)

---

## Features

### Workspace Management (implemented)

- [X] Discover members through directory scans, explicit paths and submodule patterns. Read Python, TeX and Node metadata, with a fallback for other projects.
- [X] Generate VS Code multi-root workspace files from discovered projects.
- [X] Generate a project registry with status, provider, detected languages and descriptions from a configured job.
- [X] Generate a typed dependency graph with self-contained edge records.
- [X] Compare declared commits and managed copies. Update selected pins through [configured owner commands](docs/guide/dependency-graph.md#pin-inspection).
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
- [X] Preview submodule updates. With the option `--from remote`, the remote is fetched even during a dry run.
- [X] Optional auto-commit of submodule pointer changes in each superproject.
- [X] Per-action error resilience: failures in one replica do not abort the rest.

### Bulk Operations (implemented)

- [X] Run an arbitrary shell command in each project directory.
- [X] Report job outcomes as text, JavaScript Object Notation (JSON) or Static Analysis Results Interchange Format (SARIF).
- [X] Stage tracked changes and commit across projects with a shared message.
- [X] Push a named branch across projects, with `main` as the default.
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

---

## Quick Start

Initialize a workspace in a directory placed beside the projects:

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
| [Dependency Graph](docs/guide/dependency-graph.md) | Edge sources, commit comparison and alignment |
| [Submodule Sync](docs/guide/submodule-sync.md) | Propagating commits across replicas |
| [Comparison](docs/guide/comparison.md) | Tree and file comparison commands |
| [Integration Policy](docs/guide/integration-policy.md) | Mechanisms, pinning, optional dependencies |

The API and the architectural decisions are listed in the [documentation index](docs/index.md).

---

## Contributing

Contribution guidelines are described in [CONTRIBUTING.md](CONTRIBUTING.md).

---

## Acknowledgments

### Authors

**Author**: @esther-poniatowski

For academic use, the bibliographic entry can be generated with the GitHub feature "Cite this repository".

### Third-Party Dependencies

- **[PyYAML](https://pyyaml.org/)** — YAML configuration parsing.
- **[Hodegos](https://github.com/esther-poniatowski/hodegos)** — Root of a workspace and places of `stelion.yml`, as stated in its [specification](https://github.com/esther-poniatowski/hodegos/blob/main/docs/specification.md).
- **[Elenchos profile](https://github.com/esther-poniatowski/elenchos/tree/main/packages/profile-python)** — Canonical SARIF reports for jobs.
- **[Typer](https://typer.tiangolo.com/)** — CLI interface.
- **[Rich](https://rich.readthedocs.io/)** — Terminal output formatting.

---

## License

This project is licensed under the terms of the [GNU General Public License v3.0](LICENSE).
