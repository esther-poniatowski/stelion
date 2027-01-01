# CLI Reference

## Global Options

```
stelion [OPTIONS] COMMAND [ARGS]
```

| Option | Description |
| ------ | ----------- |
| `--version` / `-v` | Display the version and exit. |
| `--help` | Display the help message and exit. |

## Root and Configuration File

Commands that load a manifest accept `--root` and `--config`. Both options are optional. The command `workspace render-manifest` takes the overlay path directly. The option `--root` specifies the workspace.

| Option | Description |
| ------ | ----------- |
| `--root PATH` / `-r` | Root of the workspace: the folder from which Stelion finds its configuration file and resolves the paths written in that file. |
| `--config PATH` / `-c` | Configuration file. A file named by this option must exist. |

Hodegos resolves the root and the configuration file, as its [specification](https://github.com/esther-poniatowski/hodegos/blob/main/docs/specification.md) states.

The root is the first of these answers: the option `--root`; the environment variable `STELION_ROOT`; the nearest folder, from the current folder upward, that holds `stelion.yml` at one of its places; the current folder. A command can therefore run from any subfolder of the workspace.

The places of `stelion.yml` are, in order, the root itself, its subfolder `.config/`, and its subfolder `config/`. Stelion searches no other folder. A workspace that keeps its configuration file in another folder, such as `config/tools/`, names the file with `--config`:

```sh
stelion workspace status --config config/tools/stelion.yml
```

When two places hold the file, the command stops with status 2 and names both files. Without any configuration file, Stelion runs on its canonical defaults, and `workspace init` writes `stelion.yml` at the root. A path written in the configuration file is relative to the root, so the file moves between its places without an edit. A path given on the command line is relative to the current folder.

## Exit Statuses

| Status | Meaning |
| ------ | ------- |
| 0 | Success. |
| 1 | A check found a problem (drift for `workspace status`), an operation failed in a project, or a confirmation was declined. |
| 2 | A usage or configuration error: an unknown option or value, an unknown job, an absent or invalid configuration file, two competing configuration files, or a confirmation required without a terminal and without `--yes`. |

## Workspace Commands

### `stelion workspace render-manifest`

Compose canonical defaults with a consumer overlay, validate the complete manifest and write it to the selected output.

```sh
stelion workspace render-manifest OVERLAY [--output/-o PATH] [--root/-r PATH] [--dry-run]
```

| Option | Description | Default |
| ------ | ----------- | ------- |
| `--output PATH` / `-o` | File that receives the complete manifest. The manifest is derived from the overlay, so an existing file is overwritten. | Standard output |
| `--root PATH` / `-r` | Root of the workspace that the manifest configures; it supplies the path-derived defaults, such as the workspace name, when the output is staged elsewhere. | Resolved root |
| `--dry-run` | Print the complete manifest without writing it. | Off |

### `stelion workspace init`

Initialize or regenerate a workspace. Without a configuration file, the command writes `stelion.yml` at the root, with auto-discovered projects and consumer-agnostic defaults. With a configuration file, the command generates all workspace artifacts.

```sh
stelion workspace init [--root/-r PATH] [--config/-c PATH] [--dry-run]
```

### `stelion workspace sync`

Re-scan projects and update generated files. The generated files are derived, so the command overwrites each one whose content changes, and leaves the others untouched.

```sh
stelion workspace sync [--root/-r PATH] [--config/-c PATH] [--target/-t TARGET] [--dry-run]
```

| Option | Description | Default |
| ------ | ----------- | ------- |
| `--target TARGET` / `-t` | Limit to a single artifact (`workspace-file`, `projects`, `dependencies`, `environment`). | All |
| `--dry-run` | Show the drift without writing. | Off |

### `stelion workspace new`

Bootstrap a new project from the template: copy, substitute placeholders, rename directories, and optionally initialize git.

```sh
stelion workspace new <name> "<description>" [--root/-r PATH] [--config/-c PATH] [--parent PATH] [--no-git] [--dry-run]
```

| Option | Description | Default |
| ------ | ----------- | ------- |
| `--parent PATH` | Folder that receives the new project, read from the current folder. It must be one of the discovery scan directories, so that the new project stays discoverable. | First scan directory |
| `--no-git` | Skip `git init`. | Off |
| `--dry-run` | Show the target folder without writing. | Off |

The project name starts with a lowercase letter and continues with lowercase letters, digits or underscores. The command requires an existing template directory under `template.source` and refuses an existing target. After creating the project, regenerate the workspace files with `stelion workspace register` with the new directory.

### `stelion workspace register`

Register an existing project and regenerate workspace artifacts. A project outside the scan roots needs an entry in `discovery.extra_paths`. Stelion asks before rewriting the manifest. The rewrite adds the path. Stelion writes the canonical form without comments. The option `--yes` authorizes the rewrite. Without a terminal or `--yes`, the command exits with status 2.

```sh
stelion workspace register <path> [--root/-r PATH] [--config/-c PATH] [--yes]
```

### `stelion workspace status`

Show which generated files are out of date. Exit code 0 if all current, 1 if drift detected.

```sh
stelion workspace status [--root/-r PATH] [--config/-c PATH]
```

## Bulk Commands

All bulk commands share the same filter options:

| Option | Description |
| ------ | ----------- |
| `--names a,b,c` / `-n` | Restrict to the named projects. |
| `--pattern REGEX` / `-p` | Match project names by regular expression. |
| `--git-only` | Only projects with a git repository. |
| `--exclude x,y` / `-e` | Exclude the named projects. |
| `--dry-run` | Preview without executing. |
| `--root PATH` / `-r`, `--config PATH` / `-c` | Root and configuration file (see [Root and Configuration File](#root-and-configuration-file)). |

The bulk commands perform the action that the command line states (a shell command, a commit of the tracked changes, a push), so they ask for no confirmation.

### `stelion workspace exec`

Run an arbitrary shell command in each project directory.

```sh
stelion workspace exec <command> [FILTER OPTIONS] [--dry-run]
```

### `stelion workspace commit`

Stage tracked changes and commit with a shared message.

```sh
stelion workspace commit -m <message> [FILTER OPTIONS] [--dry-run]
```

### `stelion workspace push`

Push the selected branch to a remote in each project. The default branch is `main`.

```sh
stelion workspace push [--remote origin] [--branch main] [FILTER OPTIONS] [--dry-run]
```

## Job Commands

The manifest declares each job under the key `jobs`, as a command of another tool and a filter of members. The [guide to jobs](jobs.md) states the fields of a job and the report of a run.

### `stelion job run`

Run a job in the folder of each of its members, without a shell. The filter options of the bulk commands narrow the members of the job and never add one. The option `--format json` writes one record per member, with its arguments, exit status and captured output. The option `--format sarif` writes one finding per member that did not succeed. The option `--output PATH` writes either report to a file.

```sh
stelion job run <name> [FILTER OPTIONS] [--dry-run] [--format text|json|sarif] [--output PATH]
```

The exit status states the outcome of the whole run:

- 0: all executed commands succeed. Skipped members can still appear in the report.
- 1: the command fails on at least one member, or no member is selected.
- 2: an unknown job, an invalid configuration, a shared log path or conflicting report options prevent the run.

### `stelion job list`

List the jobs of the manifest, with their descriptions, commands and members.

```sh
stelion job list
```

## Pin Commands

The [pin inspection guide](dependency-graph.md#pin-inspection) defines the owner commands and the alignment policy.

### `stelion pins check`

```sh
stelion pins check [--root/-r PATH] [--config/-c PATH]
```

The command reports divergent commits, changed copies and planned raises. A successful check exits with status 0 even when commits or copies differ. Incomplete coverage or an invalid plan gives status 1.

### `stelion pins raise`

```sh
stelion pins raise [--root/-r PATH] [--config/-c PATH]
```

The command requires `alignment` and a write command for every affected pin type. Stelion validates the plan before editing. A failed write stops the run with status 1. An unverified commit gives the same status. Earlier verified updates remain applied.

## Submodule Commands

### `stelion submodule sync`

Propagate a commit across all replicas of a dependency.

```sh
stelion submodule sync <dependency> [--from local|<superproject>|remote]
                                    [--no-commit] [--dry-run]
                                    [--root/-r PATH] [--config/-c PATH]
                                    [--remote origin] [--branch main]
```

| Option | Description | Default |
| ------ | ----------- | ------- |
| `--from` | Source replica: `local`, a superproject name, or `remote`. | `local` |
| `--no-commit` | Update the submodule checkout without staging or committing the gitlink. | Off |
| `--dry-run` | Preview updates. With `--from remote`, Stelion still runs `git fetch` before planning. | Off |
| `--remote` | Remote for pushes and tracking references. | `origin` |
| `--branch` | Branch for pushes and tracking references. | `main` |

## Comparison Commands

### `stelion compare tree`

Compare directory structures across projects.

```sh
stelion compare tree [--subtree/-s PATH] [--include GLOB] [--exclude-pattern GLOB]
                     [--instruction/-i FILE] [--format text|yaml] [--output/-o FILE]
                     [--names/-n a,b] [--pattern/-p REGEX] [--git-only]
                     [--exclude/-e x,y] [--root/-r PATH] [--config/-c PATH]
```

| Option | Description |
| ------ | ----------- |
| `--subtree PATH` / `-s` | Limit the scan to a subdirectory. |
| `--include GLOB` | Comma-separated glob patterns to include. |
| `--exclude-pattern GLOB` | Comma-separated glob patterns to exclude. |
| `--instruction FILE` / `-i` | Load comparison spec from a YAML instruction file. Mutually exclusive with target/filter options. |
| `--format FORMAT` | Format of the report: `text` or `yaml`. Default: `text`. |
| `--output FILE` / `-o` | Save report to a file instead of printing. YAML files (`.yml`/`.yaml`) force YAML format. |
| `--names a,b` / `-n` | Comma-separated project names to include. |
| `--pattern REGEX` / `-p` | Regex pattern to match project names. |
| `--git-only` | Only projects with a git repository. |
| `--exclude x,y` / `-e` | Comma-separated project names to exclude. |

### `stelion compare files`

Compare specific files across projects.

```sh
stelion compare files <paths...> [--granularity/-g survey|detail] [--reference PROJECT]
                      [--instruction/-i FILE] [--format text|yaml] [--output/-o FILE]
                      [--names/-n a,b] [--pattern/-p REGEX] [--git-only]
                      [--exclude/-e x,y] [--root/-r PATH] [--config/-c PATH]
```

| Option | Description | Default |
| ------ | ----------- | ------- |
| `--granularity` / `-g` | `survey` (variant grouping) or `detail` (unified diffs). | `survey` |
| `--reference PROJECT` | Reference project for detail-mode diffs. | None |
| `--instruction FILE` / `-i` | Load comparison spec from a YAML instruction file. Mutually exclusive with target/filter options. | None |
| `--format FORMAT` | Format of the report: `text` or `yaml`. | `text` |
| `--output FILE` / `-o` | Save report to a file instead of printing. YAML files (`.yml`/`.yaml`) force YAML format. | None |
| `--names a,b` / `-n` | Comma-separated project names to include. | None |
| `--pattern REGEX` / `-p` | Regex pattern to match project names. | None |
| `--git-only` | Only projects with a git repository. | Off |
| `--exclude x,y` / `-e` | Comma-separated project names to exclude. | None |

## Global Commands

### `stelion info`

Display version and platform diagnostics.

```sh
stelion info
```
