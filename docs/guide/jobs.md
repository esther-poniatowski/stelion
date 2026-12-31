# Jobs

A job runs the command of another tool on chosen members of a workspace. The manifest declares each job once, under the key `jobs`. The section `discovery` of the manifest finds the members of the workspace. Stelion itself names no other tool in its code, since each command comes from the manifest. A command without a job runs through `stelion workspace exec`, as the [guide to bulk operations](bulk-operations.md) describes. A job can also print the descriptions of the registry, as the [guide to members](members.md) describes.

## Declaring a Job

Each entry of the key `jobs` maps the name of a job to five fields:

| Field | Required | Value |
| --- | --- | --- |
| `command` | yes | The program and its arguments, as a nonempty list of strings. |
| `description` | no | The purpose of the job, shown by `stelion job list`. |
| `members` | no | The filter that selects the members of the job. Without this field, the job runs on every member. |
| `exit_codes` | no | The exit statuses that mean success on a member, such as `[0, 1]`; `[0]` by default. |
| `log` | no | The file written by the command for each member. Stelion checks that file only when the job declares it. |

The field `members` takes the keys of the filter options of the bulk commands:

| Key | Value |
| --- | --- |
| `names` | A list of member names. An unknown name stops the run. |
| `pattern` | A Python regular expression, matched against each member name with `re.search`. |
| `git_only` | `true` to keep only the members that hold a git repository. |
| `exclude` | A list of member names to skip. |

The following manifest declares a job that checks the layout of each member whose name starts with `replay`. The checker exits 1 when it reports findings. Therefore, the job declares that status as a success:

```yaml
jobs:
  layout:
    description: Check the layout of each member.
    command:
      [architekta, layout, check, --root, "{path}", --layout, "{root}/specs/project-layout.yml",
       --format, sarif, --output, "{root}/build/layout/{name}.sarif"]
    members:
      pattern: "^replay"
    exit_codes: [0, 1]
    log: "{root}/build/layout/{name}.sarif"
```

Stelion runs the program without a shell. Therefore, each item of the list reaches the program as one argument, even when the item holds a space. A pipe or an operator such as `&&` requires an explicit shell, as in `[sh, -c, "first && second"]`.

## Naming the Member in an Argument

Three fields name, inside an argument, the member of the current run. Stelion replaces each field before each run:

| Field | Value |
| --- | --- |
| `{name}` | The name of the member. |
| `{path}` | The absolute folder of the member. |
| `{root}` | The absolute root of the workspace, the folder that `--root` names. |

A doubled brace gives a literal brace, so `{{` gives `{`. Stelion checks these fields when it reads the manifest, before any run. The check rejects a job when an argument holds another field, an unbalanced brace, or a conversion or format such as `{path!r}`. A rejected manifest stops the command with status 2.

## Deciding the Success of a Member

A member succeeds when its program exits with a status of `exit_codes`. When the job declares `log`, the command must also write that file for the member. The field `log` takes the same fields as an argument. For example, `"{root}/build/layout/{name}.sarif"` names one file per member. A relative path lies in the folder of the member.

Before the run on a member, Stelion deletes its log and creates the folder of the log. Therefore, a log left by an earlier run never counts. When the program succeeds and the log is absent after the run, the member fails. Its record gives the reason `no-log`.

Two members may share a name, such as two packages of one name in different folders. With the field `{name}`, their logs would be one file, and the run on the later member would delete the log of the earlier one. Therefore, Stelion stops the run with status 2 before any command when `log` names one file for two members. The field `{path}`, or a relative log, tells such members apart.

## Running a Job

```sh
stelion job run <name> [FILTER OPTIONS] [--dry-run] [--format text|json|sarif] [--output PATH] [--root PATH] [--config PATH]
```

The command runs in the folder of each member of the job. The members run in the order of their names. The filter options of the command line narrow these members and never add one. Therefore, a job declared for some members cannot run on another. The option `--dry-run` reports the command of each member without running it.

The exit status of `stelion job run` states the outcome of the whole run:

- 0: the command succeeds on every member, apart from the skipped members.
- 1: the command fails on at least one member, or no member is selected.
- 2: `stelion job run` stops before any member runs, in four cases:
  - the manifest declares no job of that name;
  - the configuration is invalid;
  - `log` names one file for two members;
  - two options of the report conflict.

A failure on one member does not stop the run on the others. The exit status of each member is the status of its program. When the program cannot be found, the status is 127. When the program cannot run, the status is 126. A POSIX (Portable Operating System Interface) shell gives the same two statuses.

## Reading the Report

By default, the report shows the captured standard output and standard error of each member under its name. Then a table states the status and the exit status of each member, followed by the count of members that succeeded.

With `--format json`, the report is one JavaScript Object Notation (JSON) object on the standard output. Its key `job` holds the name of the job. Its key `dry_run` states whether the run only planned the commands. Its key `members` holds one record per member:

| Key | Value |
| --- | --- |
| `name` | The name of the member. |
| `path` | The folder of the member. |
| `status` | `success`, `failed`, or `skipped` in a dry run and for a submodule without checkout. |
| `arguments` | The program and its arguments, with each field replaced. |
| `exit_status` | The exit status of the program, or `null` in a dry run. |
| `stdout`, `stderr` | The captured output of the program, empty in a dry run. |
| `detail` | The reason of a skip, such as `uninitialized-project: no checkout`, or the reason `no-log` of a member whose program succeeded; empty otherwise. |

With `--format sarif`, the report is one Static Analysis Results Interchange Format (SARIF) log that follows the [findings profile of Elenchos](https://github.com/esther-poniatowski/elenchos/blob/main/docs/profile.md). The log holds one run of the driver `stelion`, with one result of level `error` per member that did not succeed:

| Rule | Case | Location |
| --- | --- | --- |
| `target/skipped` | The job did not run on the member, such as a submodule without checkout. | The folder of the member |
| `target/failed` | The program exited with a status outside `exit_codes`. | The folder of the member |
| `target/no-log` | The program succeeded, but wrote no log at the place of `log`. | The folder of the member |
| `job/no-members` | No member of the job passes the filters of the command line. | The configuration file |

The first three rules report a member left unanalyzed by the job. The [findings profile](https://github.com/esther-poniatowski/elenchos/blob/main/docs/profile.md#41-ruleid) reserves their namespace `target/` for such results, so a gate selects them by the prefix `target/`. The other members keep their results.

A folder is located relative to the root of the workspace, such as `path:projects/alpha/`. A member outside the root is located by its name, such as `id:alpha`. In these names, Stelion writes a `%` of a folder as `%25` and a `#` as `%23`. The [findings profile](https://github.com/esther-poniatowski/elenchos/blob/main/docs/profile.md#45-logical-location-resource-and-locus) requires both escapes. The package `elenchos-profile` writes the log in the canonical form of the profile. Hence two runs on unchanged members write the same bytes. A dry run plans the commands and gives no findings. Therefore, `--dry-run` with the format `sarif` stops the command with status 2.

The option `--output PATH` writes the report of format `json` or `sarif` to a file. Stelion creates the folder of that file when it is absent. Then, a gate can read the report of the job beside the logs of the members. The text report has no such option.

## Listing the Jobs

```sh
stelion job list [--root PATH] [--config PATH]
```

The command lists each job of the manifest with its description, its command and its member filter.
