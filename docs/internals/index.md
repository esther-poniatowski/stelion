# Internals

A [CLI adapter](../api/workspace-adapters.md) loads the manifest and calls the [composition root](../api/workspace-composition.md). The root supplies the services for the requested command. The adapter reports the result.

- [Domain](../api/workspace-domain.md) defines members, dependency edges, jobs and pin policies.
- [Application](../api/workspace-application.md) selects members, builds graphs and coordinates commands through protocols.
- [Infrastructure](../api/workspace-infrastructure.md) reads manifests and project metadata, runs programs and writes generated files.

For a pin check, follow `pins_check` to `scan_workspace_pins`. Stelion selects repositories and validates reader reports. The check compares the commits across members. A raise starts with a fresh scan. After each write, Stelion reads the file again to verify the new commits. The [pin decision](../adr/workspace-pins.md) explains why the workspace calls external programs. The [reader contract](../guide/dependency-graph.md#reader-contract) defines the reports.
