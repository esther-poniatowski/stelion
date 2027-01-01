# Usage

Stelion coordinates projects of any kind. The examples assume an [installed command](installation.md) and a workspace root beside the projects. The [CLI reference](cli-reference.md) defines configuration lookup and exit statuses.

The [member guide](members.md) explains how to select repositories and their providers. The [repository roles](../adr/repository-roles.md) explain the scope of each operation.

## Workspace Management

Initialize a workspace by scanning a directory for sibling projects:

```sh
stelion workspace init
```

The first run writes a default manifest at the workspace root. Stelion scans the parent directory and excludes the workspace folder from the scan. The editor workspace includes that folder. Run `workspace init` again to generate all four artifacts.

### Consumer overlays

A consumer overlay records only the values that differ from Stelion's canonical manifest. This boundary keeps output filenames, empty lists and objects, bundled editor settings and names derived from the workspace path under Stelion ownership.

Stelion applies four merge rules:

- an omitted field inherits its canonical value;
- a nonempty YAML object merges recursively;
- an empty YAML object clears the corresponding default object;
- a scalar or sequence replaces the corresponding default.

The YAML value `null` is invalid because an omitted field already inherits its default. Unknown fields and invalid values also fail before Stelion writes the complete manifest.

Render and validate an overlay with the following command:

```sh
stelion workspace render-manifest workspace.overlay.yml --output stelion.yml
```

Without `--output`, the manifest goes to the standard output. When the output is a staging file, the option `--root` supplies the final workspace directory for the path-derived defaults. The resulting `stelion.yml` is an ordinary complete manifest accepted by every workspace command.

Run the synchronization command to update the editor workspace, registry, dependency graph and shared Conda environment.

```sh
stelion workspace sync
```

To create a member, set the key `template.source` to an existing template directory. The command creates the project in the first scan directory unless the option `--parent` selects another one.

```sh
stelion workspace new myproject "One-line description."
```

To include the new project in the generated files, register its directory. The example uses the default scan directory.

```sh
stelion workspace register ../myproject
```

To check for drift, run the status command. Status 1 indicates at least one stale or missing artifact.

```sh
stelion workspace status
```

## Workspace Jobs

List the jobs and run one by name. The example assumes a job named `layout` and access to its executable. The [job guide](jobs.md) explains member filters, log paths and report formats.

```sh
stelion job list
stelion job run layout --format sarif --output build/layout.sarif
```

## Dependency Pins

To inspect recorded commits, configure the [pin readers](dependency-graph.md#pin-inspection) for the workspace. The check reports differences and any planned raises. An update requires an alignment policy and the corresponding owner commands.

```sh
stelion pins check
stelion pins raise
```

## Submodule Synchronization

After committing changes in a library consumed as a git submodule, propagate the commit to all replicas:

```sh
stelion submodule sync library --dry-run   # preview
stelion submodule sync library             # apply
```

Use `--from` to select the local clone, a superproject or the remote. With `--from remote`, Stelion fetches before planning, even during a dry run. [Submodule synchronization](submodule-sync.md)

## Bulk Operations

Commit a shared change across all projects:

```sh
stelion workspace commit -m "chore: update CI config"
```

Push `main` to `origin` on members with a Git repository.

```sh
stelion workspace push --git-only
```

To inspect selected members, run a shell command with the name filter.

```sh
stelion workspace exec "git status --short" --names alpha,beta,gamma
```

All bulk commands accept filter options (`--names`, `--pattern`, `--git-only`, `--exclude`) and `--dry-run`. See [Bulk Operations](bulk-operations.md) for the full reference.

## Cross-Project Comparison

Compare directory structures:

```sh
stelion compare tree --names alpha,beta,gamma --subtree docs/
```

Compare a specific configuration file field by field:

```sh
stelion compare files pyproject.toml --names alpha,beta
```

For machine-parseable output, add `--format yaml`. For complex comparisons with path overrides and field selectors, use a declarative instruction file:

```sh
stelion compare files --instruction compare-instructions.yml
```

See [Comparison](comparison.md) for the full reference.

## Next Steps

- [CLI Reference](cli-reference.md) — Full command registry and options.
- [Members and Providers](members.md) — Discovery of members and the providers that read them.
- [Bulk Operations](bulk-operations.md) — exec, commit, push across projects.
- [Jobs](jobs.md) — Commands of other tools declared in the manifest.
- [Dependency graph](dependency-graph.md) — Edge sources, pin inspection and alignment.
- [Submodule Sync](submodule-sync.md) — Propagating commits across replicas.
- [Comparison](comparison.md) — Tree and file comparison commands.
- [Integration Policy](integration-policy.md) — Mechanisms, pinning, optional deps.
