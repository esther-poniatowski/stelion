# Bulk Operations

When managing a multi-project workspace, routine git operations --- committing a shared change, pushing all repositories, or running a diagnostic command --- must be repeated in each project directory. This repetition is automated by the bulk commands of `stelion workspace`, which iterate over the discovered projects and report the outcome of each project.

## Commands

### exec

```sh
stelion workspace exec <command> [FILTER OPTIONS] [--dry-run] [--root PATH] [--config PATH]
```

Run an arbitrary shell command in each project directory. The command is passed to the shell (`sh -c`), so compound expressions and pipes work:

```sh
stelion workspace exec "git log --oneline -3"
stelion workspace exec "git stash list | head -5"
```

A repeated command, such as the check of another tool, can also be declared as a job in the manifest. The fields of a job are stated in the [guide to jobs](jobs.md).

### commit

```sh
stelion workspace commit -m <message> [FILTER OPTIONS] [--dry-run] [--root PATH] [--config PATH]
```

Stage tracked changes (`git add --update`) and commit with the given message. Projects without a git repository or with a clean working tree are skipped automatically. Untracked files are not staged --- use `exec "git add -A && git
commit -m '...'"` when untracked files must be included.

```sh
stelion workspace commit -m "chore: update CI configuration"
stelion workspace commit -m "build: bump dependency versions" --names stelion,morpha,glossa
```

### push

```sh
stelion workspace push [--remote origin] [--branch main] [FILTER OPTIONS] [--dry-run] [--root PATH] [--config PATH]
```

Push the named branch in each project. The default is `main` on `origin`, even when the checkout has another branch selected.

```sh
stelion workspace push
stelion workspace push --remote upstream --branch develop --git-only
```

## Filter Options

A subset of the discovered projects can be selected with the same filter options in all bulk commands.

| Option | Description |
| --- | --- |
| `--names a,b,c` / `-n a,b,c` | Restrict to the named projects (comma-separated). Unknown names produce an error. |
| `--pattern REGEX` / `-p REGEX` | Match project names by Python regular expression (`re.search`). |
| `--git-only` | Keep projects with a Git repository, including submodule checkouts whose `.git` is a file. |
| `--exclude x,y` / `-e x,y` | Exclude the named projects (comma-separated). |
| `--dry-run` | Preview planned operations without executing. |
| `--root PATH` / `-r` | Root of the workspace. Defaults to `STELION_ROOT`, else to the nearest folder, from the current one upward, holding `stelion.yml` at one of its places, else to the current directory. |
| `--config PATH` / `-c` | Configuration file. Defaults to `stelion.yml` at the root, in `.config/`, or in `config/`, as stated in the [specification of Hodegos](https://github.com/esther-poniatowski/hodegos/blob/main/docs/specification.md). |

Filters compose as an intersection: `--names a,b,c --git-only` selects only the named projects that also have git. Projects are always processed in alphabetical order.

If no filter is specified, all discovered projects are included.

## Output

The outcomes of every bulk command are printed in a table with one row per project. For the command `exec`, the exit status of the shell command in each project is also stated:

```
                    exec: git log --oneline -1
┏━━━━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Project    ┃ Status  ┃ Exit status ┃ Detail                               ┃
┡━━━━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ architekta │ success │           0 │ 838983b docs: Rewrite project desc... │
│ glossa     │ success │           0 │ a1f2c3d feat: Add format command      │
│ morpha     │ failed  │         128 │ fatal: not a git repository           │
│ stelion    │ success │           0 │ d0b8141 docs: Add integration policy  │
└────────────┴─────────┴─────────────┴──────────────────────────────────────┘

exec: git log --oneline -1: 3 of 4 succeeded, 1 failed
```

Three statuses are possible:

| Status | Meaning |
| --- | --- |
| **success** | The operation executed and returned exit code 0. |
| **skipped** | The operation was not applicable (no git repo, clean working tree, or dry-run mode). |
| **failed** | The operation executed but returned a non-zero exit code. The error message is shown in the detail column. |

Submodules without a checkout are skipped. An unknown project name, an empty set of projects or a failed command gives status 1, and a configuration error gives status 2. Otherwise, the command exits with status 0.

## Error Handling

Each project is processed independently. A failure in one project (e.g. a merge conflict preventing a commit, or a rejected push) is recorded in the outcome table but does not abort the remaining projects. The command `stelion submodule sync` behaves in the same way: an error in one replica is captured without stopping the operation.

## Structured Operations vs. Generic exec

Before the operation, each project is checked by the commands `commit` and `push`, but not by the command `exec`:

- **commit**: a clean repository is skipped, and tracked changes are staged with `git add --update`. A tree with only untracked files can still reach the commit step.
- **push**: a project without a Git repository is skipped.

For operations beyond commit and push, use the command `exec` with the full shell command. The structured commands serve the most common workflows, in which the validation and the report of skipped projects are useful.

## Examples

Commit a shared change across all projects, excluding the workspace hub:

```sh
stelion workspace commit -m "chore: update license year" --exclude dev
```

Push all git-enabled projects whose names start with `s`:

```sh
stelion workspace push --pattern "^s" --git-only
```

Check the current branch across all projects:

```sh
stelion workspace exec "git branch --show-current"
```

Preview a bulk commit without executing:

```sh
stelion workspace commit -m "refactor: rename module" --dry-run
```
