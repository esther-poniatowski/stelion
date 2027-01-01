# Submodule Synchronization

When multiple superprojects consume the same library as a git submodule, keeping every submodule pointer in sync requires a repetitive sequence of operations across repositories. The `stelion submodule sync` command automates this by reading the dependency graph and propagating a commit to all replicas of a dependency.

## Replicas

A dependency exists in up to three kinds of locations:

- **Local clone** --- the standalone repository where the library is developed.
- **Submodule instances** --- copies embedded in superprojects via `git
  submodule`, such as `alpha/vendor/library` and `beta/vendor/library`.
- **Remote** --- the upstream repository (e.g. GitHub).

The `--from` flag selects which replica is the **source** of the target commit. All other replicas become **targets** and are updated automatically.

## Usage

```sh
stelion submodule sync <dependency> [--from local|<superproject>|remote]
                                    [--no-commit] [--dry-run]
                                    [--remote origin] [--branch main]
                                    [--root PATH] [--config PATH]
```

## Source Modes

### From local (default)

The local HEAD supplies the commit for submodule checkouts. The push uses the branch named by `--branch`. To publish the same commit, point that branch at the local HEAD.

```sh
stelion submodule sync library
```

| Action | Target |
| --- | --- |
| Push | Remote (`origin/main`) |
| Update submodule pointer | Each superproject containing the dependency |

### From a superproject

The source is the commit recorded in the superproject's HEAD tree. Commit the new gitlink there before using that superproject as the source.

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
:   Preview the planned updates. With `--from remote`, Stelion runs `git fetch` even in a dry run. The fetch can update remote-tracking references.

`--no-commit`
:   Check out the selected commit in each submodule without staging or committing the gitlink. The parent repository can record the change separately.

`--remote NAME`
:   Name the remote for pushes and tracking references. The default is `origin`. With `--from remote`, Stelion runs `git fetch` without naming a remote. The local fast-forward always fetches from `origin`.

`--branch NAME`
:   Branch name for remote operations. Defaults to `main`.

## Execution Order

Within a single sync invocation, actions execute in a fixed order:

1. **Update local clone** (fetch + fast-forward merge)
2. **Push to remote**
3. **Update submodule pointers** (checkout + optional commit per superproject)

A push uses the named branch even after a failed local update. Submodule updates use the commit that the plan specifies.

## Error Handling

Each action is wrapped individually. A failure in one replica (e.g. a dirty working tree preventing a local merge, or a diverged remote rejecting a push) is recorded in the outcome but does not abort the remaining actions. The final output table highlights errors alongside successful updates.

## Prerequisites

Stelion builds the dependency graph from the current workspace. For each `git_submodule` edge, Stelion uses `integration_path` to locate the checkout.

- A dependency needs a Git submodule edge with a nonempty integration path. A generated `dependencies.yml` file is optional.
- The semantic kind may be `build/tooling` or `content/submodule`.
- Stelion resolves a superproject by directory name in `dependencies.superproject_paths`, then by member name in the inventory.
- The sources `local` and `remote` require a local clone in the [member inventory](members.md). A superproject can supply the source commit without a local clone.
