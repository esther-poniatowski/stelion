# Job commands

**Status**: Accepted

## Problem

A workspace runs the command of one tool on several members, such as a layout check on each research project of a vault. The researcher ruled on 2026-12-24 that Stelion composes such a run from the command of the tool that owns the check. By the same ruling, the code of Stelion names no such tool, apart from Copier. Before this decision, a workspace repeated the command in one entry per member of its gate. The command `stelion workspace exec` ran an unnamed shell string, and its report dropped the exit status of each member.

The design must let a manifest declare the command and its members once. Each run must report the exit status of each member, and the report must be readable by a program as well as by a person.

## Decision drivers

- **Tool independence**: the code of Stelion must not name the tool whose command a job runs.
- **Robust arguments**: a member folder that holds a space or a quote must reach the program as one argument.
- **Per-member arguments**: one job must pass the folder, the name and the workspace root of each member, as a gate entry does today.
- **Machine-readable outcomes**: a consumer must read the status and the output of each member without parsing a table.
- **Bounded selection**: a run must not reach a member that the job does not declare.
- **One meaning per name**: the name must not repeat a term of another tool of the ecosystem.

## Considered designs

### Shell string

The job holds one string, run through `sh -c`, as `workspace exec` runs its command. Pipes and `&&` work directly. However, a replaced folder with a space splits into two arguments unless every job quotes it.

### List of arguments

The job holds the program and its arguments as a list, run without a shell. Each replaced value stays one argument. A pipe requires an explicit `[sh, -c, "..."]`.

### Environment variables for the member

Stelion sets one variable per member property and runs the command unchanged. An argument can use a variable only through a shell. The list form excludes a shell.

### Fields replaced in each argument

Stelion replaces `{name}`, `{path}` and `{root}` in each argument before the run. The reader of the manifest rejects any other field.

### Streamed output

The output of each member streams to the terminal. Stelion captures no output, so a consumer cannot read the output of a member as data.

### The name task

The first version named the entries `tasks`, after Visual Studio Code, Taskfile and Copier. However, in Horai a task is a unit of planned work, with a priority and a schedule. With that name, the commands `stelion task run` and `stelion task list` would sit beside the Horai commands that select the next task. The name `jobs` has no defined use in the other tools of the ecosystem.

## Assessment

| Decision | Alternatives | Assessment |
| --- | --- | --- |
| Invocation | Shell string or argument list | The list preserves argument boundaries and supports any configured program. A shell remains available when the job names it explicitly. |
| Member values | Environment variables or argument fields | Fields support direct execution. Variables would require the program or a shell to interpret them. |
| Member scope | Replace or intersect the declared selection | Intersection keeps the declared set as an upper bound. Replacement could run a command on an undeclared member. |
| Outcomes | Stream output or capture each run | Capture retains arguments, output and exit status for a program. It requires storage proportional to the captured output. |
| Naming | Tasks or jobs | The term job identifies a command invocation. The term task already identifies planned work. |

**Gate integration.** A workspace adapter would duplicate a reusable operation. A separate collector would introduce another component for one producer and one gate. A writer that merged member logs inside Stelion would couple every job to the gate's validation rules. Separate jobs for each policy group would duplicate membership. The chosen design keeps the member outcomes in Stelion and leaves log validation and resource policy to the gate.

## Decision

Each entry under `jobs` holds five fields.

- `command`, a nonempty list of strings, run without a shell in the folder of each member;
- `description`, optional, shown by `stelion job list`;
- `members`, optional, a filter with the keys `names`, `pattern`, `git_only` and `exclude` of the bulk filter options;
- `exit_codes`, optional, the exit statuses that mean success, `[0]` by default (amended on 2026-12-30);
- `log`, optional, the file written by the command for each member, named by the same fields as an argument. A member whose log is absent after the run fails (amended on 2026-12-30).

Each argument of the command may hold the fields `{name}`, `{path}` and `{root}`, and a doubled brace gives a literal brace. Stelion checks the fields when it reads the manifest. The check rejects any other field, an unbalanced brace, a conversion and a format.

The filter options of `stelion job run` narrow the members that the job declares and never add one. Stelion captures the output of each member and reports the run in three formats.

- the text report shows the output of each member under its name, followed by a table of statuses and exit statuses;
- the report `--format json` gives one record per member. The record holds the name, path and status of the member, the arguments and exit status of the program, its standard output and standard error, and the reason of a skip;
- the report `--format sarif` gives one log of the findings profile of Elenchos, with one result per member that was skipped, failed or wrote no log, located at the folder of the member (amended on 2026-12-30).

The SARIF report identifies skipped members by `target/skipped`, failed commands by `target/failed` and missing logs by `target/no-log`. The rule `job/no-members` identifies an empty selection at the configuration file. The writer of the findings profile supplies the canonical log. A job that declares member logs must give each member a distinct path before execution.

When the program of a member cannot be found, its exit status is 127. When the program cannot run, its exit status is 126. A POSIX (Portable Operating System Interface) shell gives the same two statuses. The exit status of `stelion job run` states the outcome of the whole run.

- 0: every member that ran succeeds. A skipped member does not change the exit status.
- 1: one member fails, or no member is selected.
- 2: the job is unknown, the configuration is invalid, two members share one log path or the reporting options conflict.

The command `stelion workspace exec` keeps its shell string for an unnamed command. Stelion runs that command with the code that runs a job, so the table of `exec` also states the exit status of each member.

## Consequences

- A consumer names a tool only in its manifest. Therefore, running the command of a new tool requires no change of Stelion.
- The vault can replace its gate entries per member with one job, reading the record of each member to apply its own policy on blocking findings.
- A gate reads one job as one check (amended on 2026-12-30). The gate reads the log of each member, and the report `--format sarif` of the job. In that report, a skipped or failed member, or a member without its log, is a finding at the folder of the member. Then, the gate blocks or relaxes each member by its own policy.
- A registry can use the standard output of a job as data. The [member provider decision](member-providers.md) assigns repository descriptions to this route.
- A job with a pipe declares the shell explicitly.

## References

- [Job naming and reporting decisions](https://github.com/esther-poniatowski/geonexus/blob/f53582f97cb392b6dfd288d7215be95cd074f6c1/_handoff_tool-boundaries.md#L845-L852) record the name, the gate alternatives and the rule namespace.
- [Findings profile](https://github.com/esther-poniatowski/elenchos/blob/b4dce7bf2a4b2c78103cf19696597565170ac784/docs/profile.md#41-ruleid) defines the namespace for unanalyzed targets.
- [Job tests](../../tests/test_stelion/test_jobs.py) cover selection, report formats, output paths and exit statuses.
