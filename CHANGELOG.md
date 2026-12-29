# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/), and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- The key `discovery.submodules`: patterns over the submodule paths of the root, read through `git config --file`, such as `projects/*`. Each matching submodule is a member. A submodule without a checkout takes the status `uninitialized` and the issue `uninitialized-project`, and the bulk commands and jobs skip it.
- The field `detail` of the JSON record of `stelion job run`: the reason of a skip.
- The providers that read the members of a workspace: `python` reads `pyproject.toml`, `tex` reads `build.lua` of l3build, `node` reads `package.json`, and the fallback `none` reads no metadata file. The key `discovery.providers` orders the providers, and the key `discovery.member_providers` names the provider of one member. The registry `projects.yml` states the provider of each member.
- The key `generate.projects_registry.description_job`: the job that prints the description of each member, such as `architekta description show`. The commands `workspace sync` and `workspace status` run that job before they write or check the registry.
- The editor recommendations of each provider: the workspace file recommends LaTeX Workshop for a TeX member and ESLint for a Node member, after the generic extensions.
- The key `jobs` of the manifest and the commands `stelion job run` and `stelion job list`. A job holds the command of another tool as a list of arguments. Stelion runs that command in the folder of each selected member. In each argument, the fields `{name}`, `{path}` and `{root}` name that member. The report states each exit status in text, or in one record per member with `--format json`. When the command fails on one member, the exit status of the run is 1.
- The command `stelion layout check`, which checks a repository against a layout that its consumer declares, in the new format `stelion:layout@1`, and reports twelve rules: missing kinds of file, the placement, role and sections of a kind of file, the roles admitted per area, the forbidden link directions between areas, the retired paths, and the root entries, placements, untracked paths and size limit of the tree. The report is text or a findings log in the profile of Elenchos. The package ships the schema of the format and the default layout `project`, which a layout extends by name.
- The schema registry `specs/schema-registry.yml`, which exports the contract `stelion:layout@1`. A consumer selects the schema of its layout from it through Kleisis.
- The extra `layout`, which installs the read package of Anagraphe and `jsonschema`, and the extra `test`, which installs Elenchos.
- The option `--anagraphe-config PATH` of `stelion layout check`, which names a configuration of Anagraphe kept outside the places that Anagraphe searches, such as `settings/anagraphe.yml`. The check then reads the metadata, links and shared exclusions declared in that file. A missing file stops the check with status 2. Without the option, the check is unchanged.

- The condition `when: {file: …, index_type: …}` of a kind of folder, which holds when Anagraphe resolves that type for the index of the folder, from its location, its declaration or the default.
- The key `by_name` of the section `roles` of a layout, which states the roles that a file name admits and the roles that it reserves. The new rule `role/name` reports a file that breaks either list.
- A kind of file may omit `in`. Every folder then admits it, the root of the repository included.
- The option `--report-from PATH` of `stelion layout check`, which states the paths of the report from a folder that holds the root, such as the repository that composes it as a submodule.
- The environment variable `STELION_ANAGRAPHE_CONFIG`, read when `--anagraphe-config` is absent.
- **Cross-project comparison**: New `stelion compare` command group with two subcommands:
  - `stelion compare tree` --- Compares directory structures across projects with hierarchical matching (directories first, then files within). Uses three-pass matching (exact, case-insensitive, fuzzy) and reports per-project presence/absence for every matched node.
  - `stelion compare files` --- Compares file contents across projects. Structured files (TOML, YAML, JSON) are diffed field by field with dotted paths. Unstructured files are compared by variant grouping with pairwise similarity scores.
  - Declarative YAML instruction files for complex comparisons with path overrides, field selectors, and parser hints.
  - Both terminal (Rich tables) and machine-parseable (YAML) output formats.
  - Per-file error resilience: read or parse failures do not abort other files.
- **Submodule synchronization**: New `stelion submodule sync` command that propagates a commit across all replicas of a dependency (local clone, superproject submodule pointers, and remote). Supports three source modes (`--from local`, `--from <superproject>`, `--from remote`), dry-run inspection, and optional auto-commit. Per-action error resilience ensures failures in one replica do not abort the rest.

### Fixed

- A submodule checkout counts as a Git repository, although its `.git` is a file.
- The table of a bulk command keeps the brackets of a captured output. Before, Rich read a text such as `[x]` as markup and dropped it.
- When the program of a bulk operation cannot be found, the operation fails on that project with status 127. When the program cannot run, the status is 126. Before, the error stopped the command.
- `-v`/`--version` prints the version without a command. The option was not eager, so the command line stopped with "Missing command" and status 2.

### Changed

- **Breaking.** The providers read no description. The registry shows only the description that the description job prints, and omits it without that job. Before, the registry showed the `description` of `pyproject.toml`, else the first line of the README.
- **Breaking.** The statuses `missing_pyproject` and `invalid_pyproject` of the registry become `missing_metadata` and `invalid_metadata`, for every provider. The registry omits an absent version instead of writing `0.0.0` or `<missing-pyproject>`.
- **Breaking.** The default of `discovery.markers` becomes empty. Then a folder is a member when a provider recognizes it. A manifest that sets markers keeps its members.
- The default extension list holds only the generic extensions. The Python extensions are recommended when a Python member exists.
- The table of `stelion workspace exec` states the exit status of the command in each project.
- **Breaking.** The path of a `skeleton` starts from the folder of the layout that names it, as the path of `extends` does, and no longer from the root of the checked repository. A missing skeleton stops the check with status 2.
- **Breaking.** The section `metadata` leaves the format `stelion:layout@1`. The key that names the role of a file comes from the configuration of Anagraphe, which binds it under `indexes.field_keys`, so a consumer states it once.
- **Breaking.** In `stelion layout check`, the shared exclusions of Anagraphe apply only to the rules that judge the metadata or the links of a file: `kind/role`, `role/area` and `link/direction`. Before, an excluded file also escaped `folder/missing-kind`, `kind/placement`, `kind/sections` and `path/retired`. Anagraphe always excludes the hidden files, so a check can report new findings on them. To exempt a file from every rule, name it under `exclude` in the layout.
- **Breaking.** Stelion requires Hodegos, and its extra `layout` requires `anagraphe-read`, by version ranges instead of Git commits. pip finds these tools on no index, so a consumer that installs through pip names each of them at a commit of its own, together with Kleisis and Merismos, which `anagraphe-read` requires. The conda recipe now names no Git URL, which conda rejects.
- The first commit of a bootstrapped project names the template that the manifest configures, the folder of `template.source`, instead of a fixed template name.
- **Breaking:** The extra `layout` requires `anagraphe-read` 0.13 or later. Therefore, `stelion layout check` reads a configuration of Anagraphe in the format `anagraphe:configuration@4`. The check reads `anagraphe.yml` at the root, in `.config/` or in `config/`, and no longer in `config/tools/`. A file left in `config/tools/` is ignored, so the repository is read without shared exclusions. A root that holds the file at two places stops the check with status 2.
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

- `--manifest`/`-m` (replaced by `--config`/`-c` and `--root`/`-r`), `workspace new
  --destination`/`-d` (replaced by `--parent`), `workspace render-manifest --manifest-dir` (replaced by `--root`), `workspace sync --force` (the generated files are always rewritten when they change), the short forms `compare --format -f` and `compare files --reference -r`, and the format value `table` (replaced by `text`). The former names are rejected.
