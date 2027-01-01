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

In the commands that load a manifest, the workspace and its configuration file can be specified with the options `--root` and `--config`. In the command `workspace render-manifest`, the overlay path is given as an argument, and the workspace can be specified with the option `--root`.

| Option | Description |
| ------ | ----------- |
| `--root PATH` / `-r` | Root of the workspace: the folder in which the configuration file is looked up, and from which the paths written in that file are resolved. |
| `--config PATH` / `-c` | Configuration file. A file named by this option must exist. |

The root and the configuration file are resolved by Hodegos, as stated in its [specification](https://github.com/esther-poniatowski/hodegos/blob/main/docs/specification.md).

The root is the first of these answers: the option `--root`; the environment variable `STELION_ROOT`; the nearest folder, from the current folder upward, that holds `stelion.yml` at one of its places; the current folder. A command can therefore be run from any subfolder of the workspace.

The places of `stelion.yml` are, in order, the root itself, its subfolder `.config/`, and its subfolder `config/`. No other folder is searched. When the configuration file is kept in another folder, such as `config/tools/`, name the file with the option `--config`:

```sh
stelion workspace status --config config/tools/stelion.yml
```

When the file is present at two places, the command stops with status 2 and names both files. Without any configuration file, the canonical defaults of Stelion are used. To write the file `stelion.yml` at the root, run the command `workspace init`. A path written in the configuration file is relative to the root, so the file can be moved between its places without an edit. A path given on the command line is relative to the current folder.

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

Initialize or regenerate a workspace. Without a configuration file, the file `stelion.yml` is written at the root with consumer-agnostic defaults, and the names of the discovered projects are printed. With a configuration file, all workspace artifacts are generated.

```sh
stelion workspace init [--root/-r PATH] [--config/-c PATH] [--dry-run]
```

### `stelion workspace sync`

Re-scan projects and update generated files. The generated files are derived, so each file whose content changes is overwritten, and the others are left untouched.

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

The project name must start with a lowercase letter and continue with lowercase letters, digits or underscores. An existing template directory must be given under the key `template.source`, and the target must not exist. After creating the project, regenerate the workspace files with the command `stelion workspace register`, applied to the new directory, or with the command `stelion workspace sync`.

### `stelion workspace register`

Register an existing project and regenerate workspace artifacts. A project that is not found by the discovery needs an entry under the key `discovery.extra_paths`. This entry is added by the command after a confirmation. The manifest is then rewritten in its canonical form, and its comments are lost. To authorize the rewrite in advance, use the option `--yes`. When the confirmation is required, the command exits with status 2 without a terminal and without the option `--yes`.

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

No confirmation is asked by the bulk commands, since the action is already stated on the command line (a shell command, a commit of the tracked changes, a push).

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

Each job is declared in the manifest under the key `jobs`, as a command of another tool and a filter of members. The fields of a job and the report of a run are stated in the [guide to jobs](jobs.md).

### `stelion job run`

Run a job in the folder of each of its members, without a shell. The members of the job can be narrowed, but never extended, with the filter options of the bulk commands. With the option `--format json`, the report holds one record per member, with its arguments, exit status and captured output. With the option `--format sarif`, the report holds one finding per member that did not succeed. To write either report to a file, use the option `--output PATH`.

```sh
stelion job run <name> [FILTER OPTIONS] [--dry-run] [--format text|json|sarif] [--output PATH]
```

The outcome of the whole run is stated by the exit status:

- 0: all executed commands succeed. Skipped members can still appear in the report.
- 1: the command fails on at least one member, or no member is selected.
- 2: an unknown job, an invalid configuration, a shared log path or conflicting report options prevent the run.

### `stelion job list`

List the jobs of the manifest, with their descriptions, commands and members.

```sh
stelion job list
```

## Pin Commands

The owner commands and the alignment policy are defined in the [pin inspection guide](dependency-graph.md#pin-inspection).

### `stelion pins check`

```sh
stelion pins check [--root/-r PATH] [--config/-c PATH]
```

Report the divergent commits, the changed copies and the planned raises. A successful check exits with status 0 even when commits or copies differ. Incomplete coverage or an invalid plan gives status 1.

### `stelion pins raise`

```sh
stelion pins raise [--root/-r PATH] [--config/-c PATH]
```

Apply the planned raises. The key `alignment` and a write command for every affected pin type must be configured. The plan is validated before any edit. The run stops with status 1 after a failed write or an unverified commit. Earlier verified updates remain applied.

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
| `--dry-run` | Preview updates. With `--from remote`, the command `git fetch` is still run before planning. | Off |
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
