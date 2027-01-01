# Integration Policy

The consumer chooses how to obtain each dependency and records the policy. The [dependency graph](dependency-graph.md) records how each project uses its dependencies. The [repository roles](../adr/repository-roles.md) identify the tool responsible for each step.

## 1. Integration Mechanisms

The delivery route depends on where the consumer reads the resource.

| Resource | Delivery | Evidence |
| --- | --- | --- |
| Python library under active development | Editable pip entry in the environment | Local checkout path |
| Published Python package | Conda or pip installation | Package requirement and environment pin |
| TeX package | Installation through Ktisma | Package declaration in `ktisma.toml` |
| File managed in the consumer's tree | Copier template | Template revision and saved answers |
| Repository incorporated as a submodule | Git checkout | Path in `.gitmodules` and commit in the gitlink |

A folder name alone does not establish a submodule's role. The repository layout assigns the folder kind. Architekta checks the component within that repository. Stelion can propagate a submodule commit across consumers through [submodule synchronization](submodule-sync.md).

## 2. Version Selection

A package can declare a range of supported versions. A development environment can pin one Git commit of that package. An editable install follows the local checkout.

A submodule's gitlink records its commit in the parent repository. A template revision identifies the source of a rendering. The saved answers and local edits also affect the resulting files. Therefore, equal revisions alone cannot establish equal file contents.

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

Each integration module bridges the consuming library's domain with the external library's API. The `integration/` package is part of the consuming library's source tree, not a separate package.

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

This pattern ensures:

- **No hard dependency**: the consuming library installs and works without the external library present.
- **Type safety**: type checkers resolve annotations via the `TYPE_CHECKING` block.
- **Graceful degradation**: runtime `ImportError` can be caught and logged, or the integration module can simply remain unused.

### 4.3 Testing Integration Modules

Integration tests should:

- Live in `tests/test_<package>/test_integration/`.
- Mock the external library to avoid adding it as a test dependency.
- Include at least one test that exercises the lazy import path.
- Include at least one test that exercises the graceful degradation path (import failure).

## 5. Redundancy and Consistency

### 5.1 Single Declaration Rule

Declare each package once per environment. A distribution lists runtime dependencies for its users. A development environment selects the packages to install locally.

- Python packages use either the pip section or the Conda dependencies of an environment.
- Git records a submodule path in `.gitmodules` and its revision in the gitlink.
- A published Python package declares its runtime requirements in `pyproject.toml`. Its development environment can pin the corresponding installations.

### 5.2 Path Conventions for Editable Installs

Editable pip installs in `environment.yml` use absolute or relative paths:

```yaml
pip:
  - -e ../morpha[dev]
```

Absolute paths are acceptable for single-developer workflows. If portability becomes a requirement, switch to relative paths from the consumer's root.
