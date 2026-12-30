<a id="workspace-adapters"></a>

# Workspace Adapters

CLI adapters exposing workspace use-cases as Typer commands.

<a id="module-stelion.workspace.adapters.commands"></a>

<a id="commands"></a>

## Commands

Typer command group for workspace management.

<a id="stelion.workspace.adapters.commands.workspace_render_manifest"></a>

### stelion.workspace.adapters.commands.workspace_render_manifest(overlay=<typer.models.ArgumentInfo object>, output=<typer.models.OptionInfo object>, root=<typer.models.OptionInfo object>, dry_run=<typer.models.OptionInfo object>)

Compose canonical defaults with a consumer overlay.

The root of the workspace that the manifest configures determines its path-sensitive
defaults, such as the workspace name; it may differ from the folder of *output* when the
output is staged elsewhere.

* **Parameters:**
  * **overlay** (*Path*) – YAML mapping containing consumer-specific values.
  * **output** (*Path* *|* *None*) – Destination for the complete validated manifest, or `None` for the standard output.
  * **root** (*Path* *|* *None*) – Root of the workspace that the manifest configures.
  * **dry_run** ([*bool*](https://docs.python.org/3/builtins/functions.html#bool)) – Print the result without writing *output*.

<a id="stelion.workspace.adapters.commands.workspace_init"></a>

### stelion.workspace.adapters.commands.workspace_init(root=<typer.models.OptionInfo object>, config=<typer.models.OptionInfo object>, dry_run=<typer.models.OptionInfo object>)

Initialize or regenerate a workspace from its configuration file.

Without a configuration file, the command writes `stelion.yml` at the root with the
auto-discovered projects. With a configuration file, it regenerates every workspace artifact.

* **Parameters:**
  * **root** (*Path* *|* *None*) – Root of the workspace.
  * **config** (*Path* *|* *None*) – Configuration file of the workspace.
  * **dry_run** ([*bool*](https://docs.python.org/3/builtins/functions.html#bool)) – Preview actions without writing.

<a id="stelion.workspace.adapters.commands.workspace_sync"></a>

### stelion.workspace.adapters.commands.workspace_sync(root=<typer.models.OptionInfo object>, config=<typer.models.OptionInfo object>, target=<typer.models.OptionInfo object>, dry_run=<typer.models.OptionInfo object>)

Re-scan projects and update generated workspace files.

The generated files are derived from the configuration file and the projects, so the command
overwrites them whenever their content changes.

* **Parameters:**
  * **root** (*Path* *|* *None*) – Root of the workspace.
  * **config** (*Path* *|* *None*) – Configuration file of the workspace.
  * **target** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Single generation target to sync.
  * **dry_run** ([*bool*](https://docs.python.org/3/builtins/functions.html#bool)) – Preview without writing.

<a id="stelion.workspace.adapters.commands.workspace_register"></a>

### stelion.workspace.adapters.commands.workspace_register(path=<typer.models.ArgumentInfo object>, root=<typer.models.OptionInfo object>, config=<typer.models.OptionInfo object>, yes=<typer.models.OptionInfo object>)

Register an existing project into workspace artifacts.

When the project lies outside the discovery scan directories, the command adds it to
`discovery.extra_paths` and rewrites the configuration file in canonical form, which drops its
comments. It asks for a confirmation on a terminal before that rewrite.

* **Parameters:**
  * **path** (*Path*) – Path to the project directory.
  * **root** (*Path* *|* *None*) – Root of the workspace.
  * **config** (*Path* *|* *None*) – Configuration file of the workspace.
  * **yes** ([*bool*](https://docs.python.org/3/builtins/functions.html#bool)) – Answer yes to the confirmation.

<a id="stelion.workspace.adapters.commands.workspace_new"></a>

### stelion.workspace.adapters.commands.workspace_new(name=<typer.models.ArgumentInfo object>, description=<typer.models.ArgumentInfo object>, root=<typer.models.OptionInfo object>, config=<typer.models.OptionInfo object>, parent=<typer.models.OptionInfo object>, dry_run=<typer.models.OptionInfo object>, no_git=<typer.models.OptionInfo object>)

Bootstrap a new project from the template.

* **Parameters:**
  * **name** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Project name (lowercase, underscores).
  * **description** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – One-line project description.
  * **root** (*Path* *|* *None*) – Root of the workspace.
  * **config** (*Path* *|* *None*) – Configuration file of the workspace.
  * **parent** (*Path* *|* *None*) – Folder that receives the new project, read from the current folder.
  * **dry_run** ([*bool*](https://docs.python.org/3/builtins/functions.html#bool)) – Preview without writing.
  * **no_git** ([*bool*](https://docs.python.org/3/builtins/functions.html#bool)) – Skip git init.

<a id="stelion.workspace.adapters.commands.workspace_status"></a>

### stelion.workspace.adapters.commands.workspace_status(root=<typer.models.OptionInfo object>, config=<typer.models.OptionInfo object>)

Show which generated files are out of date, and exit with status 1 when one is.

* **Parameters:**
  * **root** (*Path* *|* *None*) – Root of the workspace.
  * **config** (*Path* *|* *None*) – Configuration file of the workspace.

<a id="module-stelion.workspace.adapters.bulk_commands"></a>

<a id="bulk-commands"></a>

## Bulk Commands

Typer commands for bulk operations across workspace projects.

<a id="stelion.workspace.adapters.bulk_commands.workspace_exec"></a>

### stelion.workspace.adapters.bulk_commands.workspace_exec(command=<typer.models.ArgumentInfo object>, names=<typer.models.OptionInfo object>, pattern=<typer.models.OptionInfo object>, git_only=<typer.models.OptionInfo object>, exclude=<typer.models.OptionInfo object>, dry_run=<typer.models.OptionInfo object>, root=<typer.models.OptionInfo object>, config=<typer.models.OptionInfo object>)

Run an arbitrary shell command in each project directory.

* **Parameters:**
  * **command** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Shell command to run in each project.
  * **names** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Comma-separated project names to include.
  * **pattern** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Regex pattern to match project names.
  * **git_only** ([*bool*](https://docs.python.org/3/builtins/functions.html#bool)) – Only include projects with a git repository.
  * **exclude** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Comma-separated project names to exclude.
  * **dry_run** ([*bool*](https://docs.python.org/3/builtins/functions.html#bool)) – Preview without executing.
  * **root** (*Path* *|* *None*) – Root of the workspace.
  * **config** (*Path* *|* *None*) – Configuration file of the workspace.

<a id="stelion.workspace.adapters.bulk_commands.workspace_commit"></a>

### stelion.workspace.adapters.bulk_commands.workspace_commit(message=<typer.models.OptionInfo object>, names=<typer.models.OptionInfo object>, pattern=<typer.models.OptionInfo object>, git_only=<typer.models.OptionInfo object>, exclude=<typer.models.OptionInfo object>, dry_run=<typer.models.OptionInfo object>, root=<typer.models.OptionInfo object>, config=<typer.models.OptionInfo object>)

Stage tracked changes and commit across projects.

* **Parameters:**
  * **message** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Commit message to use.
  * **names** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Comma-separated project names to include.
  * **pattern** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Regex pattern to match project names.
  * **git_only** ([*bool*](https://docs.python.org/3/builtins/functions.html#bool)) – Only include projects with a git repository.
  * **exclude** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Comma-separated project names to exclude.
  * **dry_run** ([*bool*](https://docs.python.org/3/builtins/functions.html#bool)) – Preview without executing.
  * **root** (*Path* *|* *None*) – Root of the workspace.
  * **config** (*Path* *|* *None*) – Configuration file of the workspace.

<a id="stelion.workspace.adapters.bulk_commands.workspace_push"></a>

### stelion.workspace.adapters.bulk_commands.workspace_push(remote=<typer.models.OptionInfo object>, branch=<typer.models.OptionInfo object>, names=<typer.models.OptionInfo object>, pattern=<typer.models.OptionInfo object>, git_only=<typer.models.OptionInfo object>, exclude=<typer.models.OptionInfo object>, dry_run=<typer.models.OptionInfo object>, root=<typer.models.OptionInfo object>, config=<typer.models.OptionInfo object>)

Push the current branch to a remote across projects.

* **Parameters:**
  * **remote** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Remote name to push to.
  * **branch** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Branch to push.
  * **names** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Comma-separated project names to include.
  * **pattern** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Regex pattern to match project names.
  * **git_only** ([*bool*](https://docs.python.org/3/builtins/functions.html#bool)) – Only include projects with a git repository.
  * **exclude** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Comma-separated project names to exclude.
  * **dry_run** ([*bool*](https://docs.python.org/3/builtins/functions.html#bool)) – Preview without executing.
  * **root** (*Path* *|* *None*) – Root of the workspace.
  * **config** (*Path* *|* *None*) – Configuration file of the workspace.

<a id="module-stelion.workspace.adapters.job_commands"></a>

<a id="job-commands"></a>

## Job Commands

Typer commands for the jobs that the manifest of a workspace declares under `jobs`.

<a id="stelion.workspace.adapters.job_commands.FORMATS"></a>

### stelion.workspace.adapters.job_commands.FORMATS *= ('text', 'json', 'sarif')*

Formats of the report of `job run`.

<a id="stelion.workspace.adapters.job_commands.FILE_FORMATS"></a>

### stelion.workspace.adapters.job_commands.FILE_FORMATS *= ('json', 'sarif')*

Formats of the report that `--output` may write to a file.

<a id="stelion.workspace.adapters.job_commands.console"></a>

### stelion.workspace.adapters.job_commands.console *= <console width=80 None>*

Report of a run, on the standard output.

<a id="stelion.workspace.adapters.job_commands.job_run"></a>

### stelion.workspace.adapters.job_commands.job_run(name=<typer.models.ArgumentInfo object>, names=<typer.models.OptionInfo object>, pattern=<typer.models.OptionInfo object>, git_only=<typer.models.OptionInfo object>, exclude=<typer.models.OptionInfo object>, dry_run=<typer.models.OptionInfo object>, output_format=<typer.models.OptionInfo object>, output=<typer.models.OptionInfo object>, root=<typer.models.OptionInfo object>, config=<typer.models.OptionInfo object>)

Run a job of the manifest in the folder of each of its members.

The filter options narrow the members that the job declares. The exit status is 0 when the
command succeeds on every member, 1 when it fails on one or when no member is selected, and 2
when the job is unknown or the configuration is invalid. A member is skipped, and fails no
run, when it is a submodule without checkout.

<a id="stelion.workspace.adapters.job_commands.job_list"></a>

### stelion.workspace.adapters.job_commands.job_list(root=<typer.models.OptionInfo object>, config=<typer.models.OptionInfo object>)

List the jobs of the manifest, with their purposes, commands and members.

<a id="module-stelion.workspace.adapters.job_sarif"></a>

<a id="job-report"></a>

## Job Report

SARIF report of a run of a job: one run of driver `stelion`, one result per member that did not
succeed.

The report follows the findings profile of Elenchos, so that a gate reads it beside the logs that
the command of the job writes for each member. A member is located by its folder relative to the
root of the workspace, `path:<folder>/`; a member outside the root is located by its name,
`id:<name>`. Every result has the level `error`. The rules on a member take the namespace
`target/`, which the profile reserves for a target that a producer could not analyze.

<a id="stelion.workspace.adapters.job_sarif.SARIF_VERSION"></a>

### stelion.workspace.adapters.job_sarif.SARIF_VERSION *= '2.1.0'*

Version of SARIF written by the report.

<a id="stelion.workspace.adapters.job_sarif.SARIF_SCHEMA"></a>

### stelion.workspace.adapters.job_sarif.SARIF_SCHEMA *= 'https://docs.oasis-open.org/sarif/sarif/v2.1.0/errata01/os/schemas/sarif-schema-2.1.0.json'*

Schema URI of SARIF 2.1.0 errata 01, written in `$schema`.

<a id="stelion.workspace.adapters.job_sarif.TOOL"></a>

### stelion.workspace.adapters.job_sarif.TOOL *= 'stelion'*

Name of the driver of the run.

<a id="stelion.workspace.adapters.job_sarif.MEMBER_SKIPPED"></a>

### stelion.workspace.adapters.job_sarif.MEMBER_SKIPPED *= 'target/skipped'*

the job did not run on a member, such as a submodule without checkout.

* **Type:**
  Rule

<a id="stelion.workspace.adapters.job_sarif.MEMBER_FAILED"></a>

### stelion.workspace.adapters.job_sarif.MEMBER_FAILED *= 'target/failed'*

the command of the job exited on a member with a status outside its exit statuses.

* **Type:**
  Rule

<a id="stelion.workspace.adapters.job_sarif.MEMBER_NO_LOG"></a>

### stelion.workspace.adapters.job_sarif.MEMBER_NO_LOG *= 'target/no-log'*

the command of the job succeeded on a member, but wrote no log at the declared place.

* **Type:**
  Rule

<a id="stelion.workspace.adapters.job_sarif.JOB_NO_MEMBERS"></a>

### stelion.workspace.adapters.job_sarif.JOB_NO_MEMBERS *= 'job/no-members'*

no member of the job passes the filters of the command line.

* **Type:**
  Rule

<a id="stelion.workspace.adapters.job_sarif.RULES"></a>

### stelion.workspace.adapters.job_sarif.RULES *= {'job/no-members': 'No member of the job passes the filters of the command line.', 'target/failed': 'The command of the job exited on a member with a status of failure.', 'target/no-log': 'The command of the job wrote no log for a member at the declared place.', 'target/skipped': 'The job did not run on a member, such as a submodule without checkout.'}*

Short description of each rule, written in the descriptors of the driver.

<a id="stelion.workspace.adapters.job_sarif.LEVEL"></a>

### stelion.workspace.adapters.job_sarif.LEVEL *= 'error'*

Level of every result.

<a id="stelion.workspace.adapters.job_sarif.sarif_report"></a>

### stelion.workspace.adapters.job_sarif.sarif_report(result, root)

Return the SARIF log of a run of a job: one result per member that did not succeed.

* **Parameters:**
  * **result** ([*BulkResult*](workspace-domain.md#stelion.workspace.domain.bulk.BulkResult)) – Outcomes of the job, which ran without `--dry-run`.
  * **root** (*Path*) – Root of the workspace, against which the folders of the members are located.
* **Returns:**
  A SARIF log of one run, holding a result of `target/skipped`, `target/failed` or
  `target/no-log` for each member that did not succeed.
* **Return type:**
  [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), Any]

<a id="stelion.workspace.adapters.job_sarif.no_members_report"></a>

### stelion.workspace.adapters.job_sarif.no_members_report(job, message, manifest, root)

Return the SARIF log of a job that selects no member, located at the manifest.

* **Parameters:**
  * **job** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Name of the job.
  * **message** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Reason given by the selection of the members.
  * **manifest** (*Path* *|* *None*) – Configuration file that declares the job; the root locates the result when the file is
    absent or lies outside the root.
  * **root** (*Path*) – Root of the workspace.
* **Returns:**
  A SARIF log of one run, holding one result of `job/no-members`.
* **Return type:**
  [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), Any]

<a id="module-stelion.workspace.adapters.comparison_commands"></a>

<a id="comparison-commands"></a>

## Comparison Commands

Typer commands for cross-project comparison.

<a id="stelion.workspace.adapters.comparison_commands.ReportFormat"></a>

### *class* stelion.workspace.adapters.comparison_commands.ReportFormat

Bases: [`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`Enum`](https://docs.python.org/3/library/enum.html#enum.Enum)

Formats of a comparison report.

<a id="stelion.workspace.adapters.comparison_commands.ReportFormat.TEXT"></a>

#### TEXT *= 'text'*

<a id="stelion.workspace.adapters.comparison_commands.ReportFormat.YAML"></a>

#### YAML *= 'yaml'*

<a id="stelion.workspace.adapters.comparison_commands.compare_tree"></a>

### stelion.workspace.adapters.comparison_commands.compare_tree(subtree=<typer.models.OptionInfo object>, include=<typer.models.OptionInfo object>, exclude_pattern=<typer.models.OptionInfo object>, names=<typer.models.OptionInfo object>, pattern=<typer.models.OptionInfo object>, git_only=<typer.models.OptionInfo object>, exclude=<typer.models.OptionInfo object>, instruction=<typer.models.OptionInfo object>, fmt=<typer.models.OptionInfo object>, output=<typer.models.OptionInfo object>, root=<typer.models.OptionInfo object>, config=<typer.models.OptionInfo object>)

Compare directory structures across projects.

* **Parameters:**
  * **subtree** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Limit scan to a subdirectory.
  * **include** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Comma-separated include glob patterns.
  * **exclude_pattern** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Comma-separated exclude glob patterns.
  * **names** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Comma-separated project names to include.
  * **pattern** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Regex pattern to match project names.
  * **git_only** ([*bool*](https://docs.python.org/3/builtins/functions.html#bool)) – Only include projects with a git repository.
  * **exclude** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Comma-separated project names to exclude.
  * **instruction** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Path to instruction YAML file.
  * **fmt** ([*ReportFormat*](#stelion.workspace.adapters.comparison_commands.ReportFormat)) – Format of the report (`text` or `yaml`).
  * **output** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Save report to a file instead of printing.
  * **root** (*Path* *|* *None*) – Root of the workspace.
  * **config** (*Path* *|* *None*) – Configuration file of the workspace.

<a id="stelion.workspace.adapters.comparison_commands.compare_files_cmd"></a>

### stelion.workspace.adapters.comparison_commands.compare_files_cmd(paths=<typer.models.ArgumentInfo object>, granularity=<typer.models.OptionInfo object>, reference=<typer.models.OptionInfo object>, names=<typer.models.OptionInfo object>, pattern=<typer.models.OptionInfo object>, git_only=<typer.models.OptionInfo object>, exclude=<typer.models.OptionInfo object>, instruction=<typer.models.OptionInfo object>, fmt=<typer.models.OptionInfo object>, output=<typer.models.OptionInfo object>, root=<typer.models.OptionInfo object>, config=<typer.models.OptionInfo object>)

Compare specific files across projects.

* **Parameters:**
  * **paths** ([*list*](https://docs.python.org/3/builtins/stdtypes.html#list) *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]*) – Relative file paths to compare across projects.
  * **granularity** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Comparison granularity (`"survey"` or `"detail"`).
  * **reference** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Reference project for detail-mode diffs.
  * **names** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Comma-separated project names to include.
  * **pattern** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Regex pattern to match project names.
  * **git_only** ([*bool*](https://docs.python.org/3/builtins/functions.html#bool)) – Only include projects with a git repository.
  * **exclude** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Comma-separated project names to exclude.
  * **instruction** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Path to instruction YAML file.
  * **fmt** ([*ReportFormat*](#stelion.workspace.adapters.comparison_commands.ReportFormat)) – Format of the report (`text` or `yaml`).
  * **output** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Save report to a file instead of printing.
  * **root** (*Path* *|* *None*) – Root of the workspace.
  * **config** (*Path* *|* *None*) – Configuration file of the workspace.

<a id="module-stelion.workspace.adapters.submodule_commands"></a>

<a id="submodule-commands"></a>

## Submodule Commands

Typer command group for submodule operations.

<a id="stelion.workspace.adapters.submodule_commands.submodule_sync"></a>

### stelion.workspace.adapters.submodule_commands.submodule_sync(dependency=<typer.models.ArgumentInfo object>, from_source=<typer.models.OptionInfo object>, no_commit=<typer.models.OptionInfo object>, dry_run=<typer.models.OptionInfo object>, root=<typer.models.OptionInfo object>, config=<typer.models.OptionInfo object>, remote=<typer.models.OptionInfo object>, branch=<typer.models.OptionInfo object>)

Propagate a commit across all replicas of a submodule dependency.

* **Parameters:**
  * **dependency** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Name of the dependency to synchronize.
  * **from_source** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Sync source: `"local"`, `"remote"`, or a superproject name.
  * **no_commit** ([*bool*](https://docs.python.org/3/builtins/functions.html#bool)) – Update submodule pointers without committing.
  * **dry_run** ([*bool*](https://docs.python.org/3/builtins/functions.html#bool)) – Preview updates without applying.
  * **root** (*Path* *|* *None*) – Root of the workspace.
  * **config** (*Path* *|* *None*) – Configuration file of the workspace.
  * **remote** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Remote name (for remote origin).
  * **branch** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Branch name (for remote origin).
