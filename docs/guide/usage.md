# Usage

Projects of any kind can be coordinated with Stelion. The examples assume an [installed command](installation.md) and a workspace root beside the projects. The configuration lookup and the exit statuses are defined in the [CLI reference](cli-reference.md).

The selection of repositories and of their providers is explained in the [member guide](members.md), and the scope of each operation in the [repository roles](../adr/repository-roles.md).

## Workspace Management

Initialize a workspace by scanning a directory for sibling projects:

```sh
stelion workspace init
```

On the first run, a default manifest is written at the workspace root. By default, the parent directory is scanned for projects. The workspace folder is excluded from this scan, but included in the editor workspace. To generate all four artifacts, run the command `workspace init` again.

### Consumer overlays

A consumer overlay should record only the values that differ from the canonical manifest of Stelion. The output filenames, the empty lists and objects, the bundled editor settings and the names derived from the workspace path then remain owned by Stelion.

An overlay is merged with the canonical manifest according to four rules:

- an omitted field inherits its canonical value;
- a nonempty YAML object is merged recursively;
- an empty YAML object clears the corresponding default object;
- a scalar or a sequence replaces the corresponding default value.

The YAML value `null` is invalid because an omitted field already inherits its default. Unknown fields and invalid values are also rejected, before the complete manifest is written.

To render and validate an overlay, run the following command:

```sh
stelion workspace render-manifest workspace.overlay.yml --output stelion.yml
```

Without the option `--output`, the manifest is written to the standard output. Some defaults are derived from the path of the workspace. When the output is a staging file, the final workspace directory can be specified with the option `--root`. The resulting `stelion.yml` is an ordinary complete manifest, accepted by every workspace command.

To update the editor workspace, the registry, the dependency graph and the shared Conda environment, run the synchronization command:

```sh
stelion workspace sync
```

To create a member, set the key `template.source` to an existing template directory. The project is created in the first scan directory, unless another one is selected by the option `--parent`.

```sh
stelion workspace new myproject "One-line description."
```

To include the new project in the generated files, register its directory. The example uses the default scan directory.

```sh
stelion workspace register ../myproject
```

To check for drift, run the status command. Status 1 indicates at least one stale or missing artifact, or a failed check.

```sh
stelion workspace status
```

## Workspace Jobs

List the jobs and run one by name. The example assumes a job named `layout` and access to its executable. Member filters, log paths and report formats are explained in the [job guide](jobs.md).

```sh
stelion job list
stelion job run layout --format sarif --output build/layout.sarif
```

## Dependency Pins

To inspect recorded commits, configure the [pin readers](dependency-graph.md#pin-inspection) for the workspace. Differences and planned raises are reported by the command `pins check`. To update the pins, configure an alignment policy and a write command for each affected pin type, then run the command `pins raise`.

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

To select the local clone, a superproject or the remote as the source, use the option `--from`. With the option `--from remote`, the remote is fetched before the updates are planned, even during a dry run. [Submodule synchronization](submodule-sync.md)

## Bulk Operations

Commit a shared change across all projects:

```sh
stelion workspace commit -m "chore: update CI config"
```

Push the branch `main` to the remote `origin` in the members with a Git repository:

```sh
stelion workspace push --git-only
```

To inspect selected members, run a shell command with the name filter.

```sh
stelion workspace exec "git status --short" --names alpha,beta,gamma
```

The members can be filtered in all bulk commands with the options `--names`, `--pattern`, `--git-only` and `--exclude`, and the operations can be previewed with the option `--dry-run`. See [Bulk Operations](bulk-operations.md) for the full reference.

## Cross-Project Comparison

Compare directory structures:

```sh
stelion compare tree --names alpha,beta,gamma --subtree docs/
```

Compare a specific configuration file field by field:

```sh
stelion compare files pyproject.toml --names alpha,beta
```

For machine-parseable output, add the option `--format yaml`. For complex comparisons with path overrides and field selectors, use a declarative instruction file:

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
