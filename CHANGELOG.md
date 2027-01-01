# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/), and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- The commands `stelion pins check` and `stelion pins raise` inspect physical declarations and apply explicit alignment policies through [configured owner commands](docs/guide/dependency-graph.md#pin-inspection). The check also reports copy differences when a copy reader is configured.
- The mechanism `pin` records the commit, resource identity and reader type in the dependency graph. A failed pin scan preserves the previous graph.
- The key `discovery.submodules`: patterns over the submodule paths of the root, read through `git config --file`, such as `projects/*`. Each matching submodule is a member. A submodule without a checkout takes the status `uninitialized` and the issue `uninitialized-project`, and the bulk commands and jobs skip it.
- The field `detail` of the JSON record of `stelion job run`: the reason of a skip, or the reason `no-log` of a member whose program succeeded.
- The fields `exit_codes` and `log` of a job. A member succeeds when its program exits with a status of `exit_codes`, `[0]` by default. When the job declares `log`, the command must also write that file for the member. Stelion deletes the log before the run, and a member whose log is absent after the run fails. A run stops with status 2 before any command when `log` names one file for two members.
- The report `stelion job run --format sarif`: one log of the findings profile of Elenchos. The log holds one result per member that was skipped (`target/skipped`), failed (`target/failed`) or wrote no log (`target/no-log`). A run whose filters exclude every member gives the result `job/no-members`. The option `--output PATH` writes the JSON or SARIF report to a file. The option `--dry-run` gives no SARIF report.
- The providers that read the members of a workspace: `python` reads `pyproject.toml`, `tex` reads `build.lua` of l3build, `node` reads `package.json`, and the fallback `none` reads no metadata file. The key `discovery.providers` orders the providers, and the key `discovery.member_providers` names the provider of one member. The registry `projects.yml` states the provider of each member.
- The key `generate.projects_registry.description_job`: the job that prints the description of each member, such as `architekta description show`. Stelion runs the job during generation and drift checks.
- The editor recommendations of each provider: the workspace file recommends LaTeX Workshop for a TeX member and ESLint for a Node member, after the generic extensions.
- The key `jobs` of the manifest and the commands `stelion job run` and `stelion job list`. A job holds the command of another tool as a list of arguments. Stelion runs that command in the folder of each selected member. In each argument, the fields `{name}`, `{path}` and `{root}` name that member. The report states each exit status in text, or in one record per member with `--format json`. When the command fails on one member, the exit status of the run is 1.

- **Cross-project comparison**: New `stelion compare` command group with two subcommands:
  - `stelion compare tree` --- Compares directory structures across projects with hierarchical matching (directories first, then files within). Uses three-pass matching (exact, case-insensitive, fuzzy) and reports per-project presence/absence for every matched node.
  - `stelion compare files` --- Compares file contents across projects. Structured files (TOML, YAML, JSON) are diffed field by field with dotted paths. Unstructured files are compared by variant grouping with pairwise similarity scores.
  - Declarative YAML instruction files for complex comparisons with path overrides, field selectors, and parser hints.
  - Both terminal (Rich tables) and machine-parseable (YAML) output formats.
  - Per-file error resilience: read or parse failures do not abort other files.
- **Submodule synchronization**: New `stelion submodule sync` command that propagates a commit across all replicas of a dependency (local clone, superproject submodule pointers, and remote). Supports three source modes (`--from local`, `--from <superproject>`, `--from remote`), dry-run inspection, and optional auto-commit. Per-action error resilience ensures failures in one replica do not abort the rest.

### Fixed

- The report `stelion job run --format sarif` writes the characters `%` and `#` of the folder of a member as `%25` and `%23` in the name that locates the member. Before, a folder holding either character broke the findings profile, and a gate refused the whole log.
- A submodule checkout counts as a Git repository, although its `.git` is a file.
- The table of a bulk command keeps the brackets of a captured output. Before, Rich read a text such as `[x]` as markup and dropped it.
- When the program of a bulk operation cannot be found, the operation fails on that project with status 127. When the program cannot run, the status is 126. Before, the error stopped the command.
- `-v`/`--version` prints the version without a command. The option was not eager, so the command line stopped with "Missing command" and status 2.

### Changed

- The writer of the package `elenchos-profile` builds the report `stelion job run --format sarif`, and Stelion requires that package. The report takes the canonical form of the findings profile. Hence the driver declares `isComprehensive`, a run without results omits `columnKind`, and the URI of a folder leaves `@` and the sub-delimiters unencoded.
- **Breaking.** Remove `names_in_use`, `references` and `integrations.reference_implementations` from existing manifests and overlays. Regenerate manifests with the updated schema. [Migration](docs/adr/workspace-pins.md#acceptance-and-migration)
- **Breaking.** The providers read no description. The registry shows only the description that the description job prints, and omits it without that job. Before, the registry showed the `description` of `pyproject.toml`, else the first line of the README.
- **Breaking.** The statuses `missing_pyproject` and `invalid_pyproject` of the registry become `missing_metadata` and `invalid_metadata`, for every provider. The registry omits an absent version instead of writing `0.0.0` or `<missing-pyproject>`.
- **Breaking.** The default of `discovery.markers` becomes empty. Then a folder is a member when a provider recognizes it. A manifest that sets markers keeps its members.
- The default extension list holds only the generic extensions. The Python extensions are recommended when a Python member exists.
- The table of `stelion workspace exec` states the exit status of the command in each project.
- **Breaking.** Stelion requires Hodegos by a version range instead of a Git commit. pip finds Hodegos on no index, so a consumer that installs through pip names it at a commit of its own. The conda recipe now names no Git URL, since conda rejects one.
- The first commit of a bootstrapped project names the template that the manifest configures, the folder of `template.source`, instead of a fixed template name.
- **Breaking:** Stelion requires Hodegos 0.1 or later. Therefore, Stelion searches `config/stelion.yml`, and no longer searches a folder that a file `hodegos.yml` lists. A file `hodegos.yml` left at the root is ignored, so an invalid one no longer stops a command. A root that holds both `config/stelion.yml` and another place of the file stops the command with status 2.
- **Breaking:** Hodegos locates the root of a command and the file `stelion.yml`, as its [specification](https://github.com/esther-poniatowski/hodegos/blob/main/docs/specification.md) states. The file lies at the root, in its subfolder `.config/`, or in its subfolder `config/`. Stelion no longer reads `config/tools/stelion.yml`: the option `--config` names a file kept in that folder or in any other folder. Hodegos reads `STELION_ROOT`, and the option `--root` no longer reads it. `workspace render-manifest` stops with status 2 when its root holds two competing configuration files. The places named in the next entry are replaced by these places.
- The command line follows the conventions shared by the tools of the workspace:
  - every command that reads the configuration file takes `-r`/`--root` and `-c`/`--config`; the root comes from `--root`, else `STELION_ROOT`, else the nearest ancestor holding `stelion.yml` in `config/tools/` or at its level, else the current folder;
  - the configuration file is read from `config/tools/stelion.yml` or `stelion.yml` below the root; two competing files stop the command with status 2; without a configuration file, Stelion runs on its canonical defaults;
  - the paths written in the configuration file are relative to the root, no longer to the folder of the file;
  - `workspace render-manifest` writes to the standard output without `--output`, and takes the final workspace from `--root`;
  - `workspace new --parent PATH`, read from the current folder, selects the scan directory that receives the new project;
  - `workspace register` asks for a confirmation before it rewrites an existing configuration file; `--yes` answers it, and without a terminal and without `--yes` the command stops with status 2;
  - `compare --format` takes `text` or `yaml`;
  - an absent or invalid configuration file is a configuration error, with status 2.
- The modules of `stelion.workspace` pass the formatter, the linter and the type checker of the CI. The linter bounds the size of functions and classes by the largest values that the code reaches. The behaviour of the commands is unchanged.
- The tests and the docstrings replace the samples taken from consumers by neutral ones. The test layout no longer reproduces the areas, folders, kinds and roles of a consumer repository, the dependency tests name the projects `alpha` to `delta`, and the manifest tests use the account `lab`. Each test keeps the case that it checks, and no behaviour changes.

### Removed

- The command `stelion layout check`, its extra `layout` and its default layout `project`. They move to Architekta, as `architekta layout check` and the format `architekta:layout@1`. The format `stelion:layout@1` stays published at the commits that export it. Stelion owns no schema since, so its schema registry and its configuration of Kleisis are removed.
- `--manifest`/`-m` (replaced by `--config`/`-c` and `--root`/`-r`), `workspace new
  --destination`/`-d` (replaced by `--parent`), `workspace render-manifest --manifest-dir` (replaced by `--root`), `workspace sync --force` (the generated files are always rewritten when they change), the short forms `compare --format -f` and `compare files --reference -r`, and the format value `table` (replaced by `text`). The former names are rejected.
