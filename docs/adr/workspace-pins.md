# Workspace pins and manifest policy

**Status**: Accepted

## Problem

Workspace pins identify the exact commits of a dependency in each consumer. Those commits can differ across consumers. The graph records the source of each edge and its version policy. The policy `pinned_commit` alone leaves the commit unknown.

Two consumers can supply different answers for the same template commit. A consumer can also edit a rendered file. The check compares the file with the template output for that consumer's saved answers.

The previous manifest held three unused keys. Stelion parsed their values and wrote them back. Each key needed a reader or removal from the schema.

## Decision drivers

- **Independence**. A change to a native format must stay with its owner.
- **Scope**. The workspace must select the repositories to inspect without changing membership in unrelated operations.
- **Evidence**. Each pin must identify its consumer, dependency, commit and declaring file. A reader failure must yield a different result from agreement.
- **Control**. A workspace must be able to inspect pins without authorizing updates.
- **Manifest ownership**. Each setting must serve an operation of Stelion or belong to the consumer's own documentation.

## Considered designs

### File patterns and key paths

A manifest could select files and give a key path for each value. The workspace would have to parse the native syntax. For example, a package requirement can hold a repository address, a commit and a subdirectory.

### Imported readers

Each owner could publish a library. An import would couple Stelion to the owner's runtime and release cycle. The repository boundary decision of 2026-12-24 assigns operations on one repository to the owner and excludes imports between the tools.

### Owner commands

The manifest can name the owner's command for each operation, following the precedent of [job commands](job-commands.md). The owner can change a native format while preserving the command's output contract.

## Assessment

| Driver | File patterns | Imported readers | Owner commands |
| --- | --- | --- | --- |
| Independence | Low, native syntax in the workspace | Medium, library dependency | High, versioned output |
| Scope | Medium, file selection | High, caller selects members | High, configured member filter |
| Evidence | Low, values lack native interpretation | High, typed declarations | High, explicit coverage and source |
| Control | Medium, separate editing rules | Medium, imported write API | High, distinct read and raise commands |
| Manifest ownership | Low, repeated parsing rules | Medium, settings for each library | High, command and policy only |

The owner interprets each pin. Stelion runs a process per selected repository and validates its output. An empty list from a successful reader establishes coverage for its scope. A failed reader leaves the result indeterminate.

## Decision

### Reading and comparing pins (S5)

Each format owner must read the pins in one repository. Stelion selects consumers and runs their commands. Stelion compares the results across consumers. The rule covers `tex.dependencies` in `ktisma.toml`, Git requirements in `environment.yml` and Copier answers files.

Each pin edge must identify its consumer, dependency, exact commit and declaring file. The commit supplements the policy defined by the [dependency edge schema](dependency-edge-schema.md). The reader must resolve template tags and abbreviated revisions to full commits before comparison. [Copier revision references](https://copier.readthedocs.io/en/stable/configuring/#vcs_ref)

For each resource with distinct commits, `stelion pins check` must report all pins together. Equal commits yield no divergence report. Stelion must report incomplete coverage when a reader is missing, a command fails or a repository is unavailable.

The copy check must report the rendered files that differ. A check for a newer template release establishes only whether an update is available. [Copier update checks](https://copier.readthedocs.io/en/stable/updating/#checking-for-updates)

### Planning and applying raises (S6)

Without `alignment`, `stelion pins check` reports only divergent commits and copy drift. For each resource under `alignment`, the workspace must specify a target commit and the members to check. The plan includes one raise per pin that differs from the target.

The command `stelion pins raise` must use the command configured for the pin type. The owner must make the native edit. Stelion must coordinate the plan and report the outcome of each raise.

### Removing unused manifest keys (S8)

Stelion removes three keys independently of the pin work.

- `names_in_use` listed reserved names. The consumer's register owns that list. A check for new names needs a separate policy.
- `references.expected` listed files without defining a base directory. The dev manifest supplied an empty list.
- `integrations.reference_implementations` described an example. The consumer's documentation can link to the implementation's API.

## Consequences

### Implementation

The [pin inspection guide](../guide/dependency-graph.md#pin-inspection) defines the manifest keys and the version 1 command contracts.

- **Scope**. The scan combines discovered members, `dependencies.scan_paths` and the selected submodules of each root. The [member selection rules](../guide/members.md) govern the inventory. The pin scope can extend that inventory for inspection alone.
- **Identity**. Stelion identifies repositories by resolved path and rejects ambiguous names. Each reader identifies a declaration by file and locator. The reader supplies a resource identifier that distinguishes independently installable packages from the same repository.
- **Precedence**. The check compares physical declarations before manual edges replace automatic edges in the effective graph.
- **Coverage**. A reader must return a versioned collection, including an explicit empty collection for a repository without pins. An incomplete scan preserves the previous graph.
- **Copies**. A separate command reports differences against the rendering at the recorded revision and saved answers. Graph generation needs only the declarations.
- **Writes**. The owner receives all observed revisions and targets for one file in a single request. Stelion reads back the declarations and reports applied, failed and pending raises.

The Git requirement reader still needs an owner. The environment reader collects package requirements. A repository command could use the installer's parser. The installer could also publish its own command for reading pins.

### Acceptance and migration

Stelion supplies the command protocol. The workspace supplies the native readers and writers. The tests exercise the protocol with controlled owners, including a separate executable. Without a configured reader, `stelion pins check` reports incomplete coverage.

The workspace acceptance check for S5 requires five distinct Diakosmos consumers at two commits. The automated tests use three consumers and cover copy drift at equal commits. The S6 tests cover several edits to one file and a stale plan.

For S8, remove `names_in_use`, the `references` section and `integrations.reference_implementations` from manifests and overlays. The Oikos overlay must omit its two populated keys. Upgrade the generator before regenerating the complete dev manifest. The [manifest overlay decision](manifest-overlay-ownership.md) governs validation.

## References

- [Repository roles](repository-roles.md) assigns native operations to their owners and cross-member comparison to Stelion.
- [Workspace migration](https://github.com/esther-poniatowski/geonexus/blob/f53582f97cb392b6dfd288d7215be95cd074f6c1/_handoff_tool-boundaries.md#L233-L236) records the acceptance conditions for pin evidence, alignment and manifest keys.
- [Pin tests](../../tests/test_stelion/test_pins.py) exercise the command boundary with a controlled owner.
- [Manifest tests](../../tests/test_stelion/test_architecture_fixes.py) verify that the removed keys are absent from defaults and rejected on input.
