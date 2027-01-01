# Submodule Synchronization

When multiple superprojects consume the same library as a git submodule, keeping every submodule pointer in sync requires a repetitive sequence of operations across repositories. This sequence is automated by the command `stelion submodule sync`, which reads the dependency graph and propagates a commit to all replicas of a dependency.

## Replicas

A dependency exists in up to three kinds of locations:

- **Local clone** --- the standalone repository where the library is developed.
- **Submodule instances** --- copies embedded in superprojects via `git
  submodule`, such as `alpha/vendor/library` and `beta/vendor/library`.
- **Remote** --- the upstream repository (e.g. GitHub).

The replica that is the **source** of the target commit is selected by the option `--from`. All other replicas become **targets** and are updated automatically.

## Usage

```sh
stelion submodule sync <dependency> [--from local|<superproject>|remote]
                                    [--no-commit] [--dry-run]
                                    [--remote origin] [--branch main]
                                    [--root PATH] [--config PATH]
```

## Source Modes

### From local (default)

The local HEAD is checked out in the submodules, whereas the branch named by the option `--branch` is pushed. To publish the same commit, point that branch at the local HEAD.

```sh
stelion submodule sync library
```

| Action | Target |
| --- | --- |
| Push | Remote (`origin/main`) |
| Update submodule pointer | Each superproject containing the dependency |

### From a superproject

The source is the commit recorded in the HEAD tree of the superproject. Before using a superproject as the source, commit its new gitlink.

```sh
stelion submodule sync library --from alpha
```

| Action | Target |
| --- | --- |
| Fast-forward merge | Local clone |
| Push | Remote (`origin/main`) |
| Update submodule pointer | All superprojects except the source |

### From remote

After someone else has pushed to the remote, pull the change into the local clone and update all superproject submodule pointers.

```sh
stelion submodule sync library --from remote
```

| Action | Target |
| --- | --- |
| Fetch + fast-forward merge | Local clone |
| Update submodule pointer | Each superproject containing the dependency |

## Options

`--dry-run`
:   Preview the planned updates. With `--from remote`, the command `git fetch` is run even in a dry run, so the remote-tracking references can be updated.

`--no-commit`
:   Check out the selected commit in each submodule without staging or committing the gitlink. The change can be recorded separately in the superproject.

`--remote NAME`
:   Name the remote for pushes and tracking references. The default is `origin`. With `--from remote`, the command `git fetch` is run without naming a remote. For the local fast-forward, commits are always fetched from `origin`.

`--branch NAME`
:   Branch name for remote operations. Defaults to `main`.

## Execution Order

Within a single sync invocation, actions execute in a fixed order:

1. **Update local clone** (fetch + fast-forward merge)
2. **Push to remote**
3. **Update submodule pointers** (checkout + optional commit per superproject)

When the source is a superproject, a failed update of the local clone does not prevent the push of the branch named by the option `--branch`. The submodules are updated to the commit specified by the plan.

## Error Handling

Each action is wrapped individually. A failure in one replica (e.g. a dirty working tree preventing a local merge, or a diverged remote rejecting a push) is recorded in the outcome but does not abort the remaining actions. Errors are highlighted in the final output table, alongside successful updates.

## Prerequisites

The dependency graph is built from the current workspace. For each edge with the mechanism `git_submodule`, the path of the checkout is read from the field `integration_path`.

- A dependency needs a Git submodule edge with a nonempty integration path. A generated `dependencies.yml` file is optional.
- The semantic kind may be `build/tooling` or `content/submodule`.
- A superproject is looked up by directory name under the key `dependencies.superproject_paths`, then by member name in the inventory.
- For the sources `local` and `remote`, a local clone must be present in the [member inventory](members.md). When the source is a superproject, no local clone is needed.
