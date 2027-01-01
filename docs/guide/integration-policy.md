# Integration Policy

The consumer must choose the delivery route of each dependency and record this choice. The use of the dependencies by each project is recorded in the [dependency graph](dependency-graph.md). The tool responsible for each step is identified in the [repository roles](../adr/repository-roles.md).

## 1. Integration Mechanisms

The delivery route depends on where the consumer reads the resource.

| Resource | Delivery | Evidence |
| --- | --- | --- |
| Python library under active development | Editable pip entry in the environment | Local checkout path |
| Published Python package | Conda or pip installation | Package requirement and environment pin |
| TeX package | Installation through Ktisma | Package declaration in `ktisma.toml` |
| File managed in the consumer's tree | Copier template | Template revision and saved answers |
| Repository incorporated as a submodule | Git checkout | Path in `.gitmodules` and commit in the gitlink |

The role of a submodule is not established by its folder name alone. The kind of the folder is assigned by the repository layout, and the component is checked within that repository by Architekta. A submodule commit can be propagated across consumers by Stelion, through [submodule synchronization](submodule-sync.md).

## 2. Version Selection

A range of supported versions can be declared by a package, and one Git commit of that package can be pinned in a development environment. An editable install follows the local checkout.

The commit of a submodule is recorded by its gitlink in the parent repository. The source of a rendering is identified by a template revision, but the resulting files also depend on the saved answers and on local edits. Therefore, equal revisions alone cannot establish equal file contents.

## 3. Optional Dependencies

### 3.1 When to Declare

Declare optional dependencies in `pyproject.toml` under `[project.optional-dependencies]` when:

- A library provides integration modules for another ecosystem package.
- The integration is meaningful to external users (not just internal development).
- The dependency is importable at runtime (not just `TYPE_CHECKING`).

### 3.2 When NOT to Declare

Do not declare optional dependencies when:

- The integration is experimental or undocumented.
- The dependency is only used in tests (use dev extras instead).
- The library is solely a development tool with no runtime integration.

## 4. Integration Module Pattern

### 4.1 Structure

Cross-library integrations should use a dedicated `integration/` subpackage within the consuming library:

```
src/<package>/
    integration/
        __init__.py
        <library_a>.py
        <library_b>.py
```

In each integration module, the domain of the consuming library is connected to the API of one external library. The package `integration/` is part of the source tree of the consuming library, not a separate package.

### 4.2 Import Strategy

Use `TYPE_CHECKING` guards for type annotations and lazy runtime imports for actual usage:

```python
from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from external_library.io import ExternalType

class IntegrationHandler:
    def process(self, data: ExternalType, path: Path) -> None:
        from external_library.io import get_handler  # lazy runtime import
        handler = get_handler(path.suffix)
        handler.process(data, path)
```

Three properties are ensured by this pattern:

- **No hard dependency**: the consuming library can be installed and used without the external library.
- **Type safety**: annotations are resolved by type checkers through the `TYPE_CHECKING` block.
- **Graceful degradation**: runtime `ImportError` can be caught and logged, or the integration module can simply remain unused.

### 4.3 Testing Integration Modules

Integration tests should:

- Live in `tests/test_<package>/test_integration/`.
- Mock the external library to avoid adding it as a test dependency.
- Include at least one test that exercises the lazy import path.
- Include at least one test that exercises the graceful degradation path (import failure).

## 5. Redundancy and Consistency

### 5.1 Single Declaration Rule

Declare each package once per environment. Runtime dependencies must be listed in the distribution, for its users, whereas the packages to install locally must be selected in the development environment.

- A Python package must be declared either in the pip section or in the Conda dependencies of an environment.
- The path of a submodule is recorded by Git in `.gitmodules`, and its revision in the gitlink.
- The runtime requirements of a published Python package must be declared in `pyproject.toml`. The corresponding installations can be pinned in its development environment.

### 5.2 Path Conventions for Editable Installs

Editable pip installs can be declared in `environment.yml` by absolute or relative paths:

```yaml
pip:
  - -e ../morpha[dev]
```

Absolute paths may be used in single-developer workflows. If portability becomes a requirement, switch to relative paths from the consumer's root.
