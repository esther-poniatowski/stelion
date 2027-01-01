# Jobs

A job is a configured command, run on selected workspace members and declared in the manifest under the key `jobs`. The executable of the command must be available for each selected member. Discovery and descriptions are covered in the [member guide](members.md), and unnamed shell commands in the [bulk guide](bulk-operations.md).

## Declaring a Job

Under the key `jobs`, the name of each job is mapped to five fields:

| Field | Required | Value |
| --- | --- | --- |
| `command` | yes | The program and its arguments, as a nonempty list of strings. |
| `description` | no | The purpose of the job, shown by `stelion job list`. |
| `members` | no | The filter that selects the members of the job. Without this field, the job runs on every member. |
| `exit_codes` | no | The exit statuses that mean success on a member, such as `[0, 1]`; `[0]` by default. |
| `log` | no | The file written by the command for each member. This file is checked only when it is declared by the job. |

The field `members` takes the keys of the filter options of the bulk commands:

| Key | Value |
| --- | --- |
| `names` | A list of member names. An unknown name stops the run. |
| `pattern` | A Python regular expression, matched against each member name with `re.search`. |
| `git_only` | `true` to keep only the members that hold a git repository. |
| `exclude` | A list of member names to skip. |

In the following manifest, a job checks the layout of each member whose name starts with `replay`. The checker exits with status 1 when it reports findings. Therefore, status 1 must be declared as a success:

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

The program is run without a shell. Therefore, each item of the list reaches the program as one argument, even when the item holds a space. To use a pipe or an operator such as `&&`, name a shell explicitly, as in `[sh, -c, "first && second"]`.

## Naming the Member in an Argument

The member of the current run can be named inside an argument by three fields, replaced before each run:

| Field | Value |
| --- | --- |
| `{name}` | The name of the member. |
| `{path}` | The absolute folder of the member. |
| `{root}` | The absolute root of the workspace, set by the option `--root` or located by default. |

A literal brace must be doubled, so `{{` gives `{`. These fields are checked when the manifest is read, before any run. The manifest is rejected when an argument holds another field, an unbalanced brace, or a conversion or format such as `{path!r}`. Every `stelion` command that reads this manifest then stops with status 2.

## Deciding the Success of a Member

A member succeeds when its program exits with a status of `exit_codes`. When the key `log` is declared by the job, that file must also be written by the command for the member. The value of `log` takes the same fields as an argument. For example, `"{root}/build/layout/{name}.sarif"` names one file per member. A relative path is resolved against the folder of the member.

Before the run on a member, its log is deleted and the folder of the log is created. Therefore, a log left by an earlier run never counts. When the program succeeds and the log is absent after the run, the member fails, and the reason `no-log` is given in its record.

Two members may share a name, such as two packages of one name in different folders. With the field `{name}`, their logs would be one file, and the log of the earlier member would be deleted by the run on the later one. Therefore, when `log` names one file for two members, the run stops with status 2 before any command. To tell such members apart, use the field `{path}` or a relative log.

## Running a Job

```sh
stelion job run <name> [FILTER OPTIONS] [--dry-run] [--format text|json|sarif] [--output PATH] [--root PATH] [--config PATH]
```

The command is run in the folder of each member of the job, in the order of the names of the members. These members can be narrowed by the filter options of the command line, which never add a member. Therefore, a job declared for some members cannot be run on another. To report the command of each member without running it, use the option `--dry-run`.

The outcome of the whole run is stated by the exit status of `stelion job run`:

- 0: the command succeeds on every member, apart from the skipped members.
- 1: the command fails on at least one member, no member is selected, or a filter holds an unknown name.
- 2: `stelion job run` stops before any member runs, in five cases:
  - no job of that name is declared in the manifest;
  - the configuration is invalid;
  - `log` names one file for two members;
  - the format of the report is unknown;
  - two options of the report conflict.

Status 2 is also returned after the run when the file of the option `--output` cannot be written.

A failure on one member does not stop the run on the others. The exit status of each member is the status of its program. As in a POSIX (Portable Operating System Interface) shell, the status is 127 when the program cannot be found, and 126 when the program cannot be run.

## Reading the Report

By default, the captured standard output and standard error of each member are shown under its name. Then the status and the exit status of each member are stated in a table, followed by the count of members that succeeded.

With the option `--format json`, the report is one JavaScript Object Notation (JSON) object on the standard output. The object has three keys: `job`, the name of the job; `dry_run`, whether the commands were only planned; and `members`, one record per member:

| Key | Value |
| --- | --- |
| `name` | The name of the member. |
| `path` | The folder of the member. |
| `status` | `success`, `failed`, or `skipped` in a dry run and for a submodule without checkout. |
| `arguments` | The program and its arguments, with each field replaced, or `null` when no program was planned or started. |
| `exit_status` | The exit status of the program, or `null` when the program did not run. |
| `stdout`, `stderr` | The captured output of the program, empty in a dry run. |
| `detail` | The reason of a skip, such as `uninitialized-project: no checkout`, or the reason `no-log` of a member whose program succeeded; empty otherwise. |

With the option `--format sarif`, the report is one Static Analysis Results Interchange Format (SARIF) log that follows the [findings profile of Elenchos](https://github.com/esther-poniatowski/elenchos/blob/main/docs/profile.md). The log holds one run of the driver `stelion`, with one result of level `error` per member that did not succeed:

| Rule | Case | Location |
| --- | --- | --- |
| `target/skipped` | The job did not run on the member, such as a submodule without checkout. | The folder of the member |
| `target/failed` | The program exited with a status outside `exit_codes`, or its log could not be prepared. | The folder of the member |
| `target/no-log` | The program succeeded, but wrote no log at the place of `log`. | The folder of the member |
| `job/no-members` | No member of the job passes the filters of the command line, or a filter holds an unknown name. | The configuration file |

The members not analyzed by the job are identified by the first three rules. To apply its policy to each of these resources, the gate can select the results with the prefix `target/`. A skipped member can yield a finding even when the job exits with status 0.

A folder is located relative to the root of the workspace, such as `path:projects/alpha/`. A member outside the root is located by its name, such as `id:alpha`. In these names, a `%` of a folder is written as `%25` and a `#` as `%23`, as required by the [findings profile](https://github.com/esther-poniatowski/elenchos/blob/main/docs/profile.md#45-logical-location-resource-and-locus). The text of the log is built by the package `elenchos-profile` in the canonical form of the profile, so two runs on unchanged members give the same bytes. A dry run only plans the commands and gives no findings. Therefore, the option `--dry-run` must not be combined with the format `sarif`: the command stops with status 2.

To write the report of format `json` or `sarif` to a file, use the option `--output PATH`. The folder of that file is created when it is absent. The report of the job can then be read by a gate beside the logs of the members. The option `--output` is not available for the text report.

## Listing the Jobs

```sh
stelion job list [--root PATH] [--config PATH]
```

Each job of the manifest is listed with its description, its command and its member filter.
