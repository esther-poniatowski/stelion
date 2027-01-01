<a id="workspace-infrastructure"></a>

# Workspace Infrastructure

Infrastructure implementations of the application-layer protocols: filesystem, git, parsers, renderers, and other concrete collaborators.

<a id="module-stelion.workspace.infrastructure.file_ops"></a>

<a id="file-operations"></a>

## File Operations

File system operations: read, write, copy, hash.

<a id="stelion.workspace.infrastructure.file_ops.LocalFileReader"></a>

### *class* stelion.workspace.infrastructure.file_ops.LocalFileReader

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Read file content from the local filesystem.

<a id="stelion.workspace.infrastructure.file_ops.LocalFileReader.read"></a>

#### read(path)

Read the full text content of a file.

* **Parameters:**
  **path** (*Path*) – File to read.
* **Returns:**
  UTF-8 decoded file content.
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="stelion.workspace.infrastructure.file_ops.LocalFileWriter"></a>

### *class* stelion.workspace.infrastructure.file_ops.LocalFileWriter

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Write file content to the local filesystem.

<a id="stelion.workspace.infrastructure.file_ops.LocalFileWriter.write"></a>

#### write(path, content)

Write text content to a file, creating parent directories as needed.

* **Parameters:**
  * **path** (*Path*) – Destination file path.
  * **content** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Text to write.

<a id="stelion.workspace.infrastructure.file_ops.SHA256Hasher"></a>

### *class* stelion.workspace.infrastructure.file_ops.SHA256Hasher

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Compute SHA-256 hash of string content for drift detection.

<a id="stelion.workspace.infrastructure.file_ops.SHA256Hasher.hash_content"></a>

#### hash_content(content)

Compute a SHA-256 hex digest of *content*.

* **Parameters:**
  **content** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Text to hash.
* **Returns:**
  Hexadecimal SHA-256 digest.
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="module-stelion.workspace.infrastructure.command_runner"></a>

<a id="command-runner"></a>

## Command Runner

Subprocess-based command runner for bulk operations.

<a id="stelion.workspace.infrastructure.command_runner.SubprocessCommandRunner"></a>

### *class* stelion.workspace.infrastructure.command_runner.SubprocessCommandRunner

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Run commands via subprocess with captured output.

<a id="stelion.workspace.infrastructure.command_runner.SubprocessCommandRunner.run"></a>

#### run(args, cwd)

Execute *args* in *cwd* and return the captured result.

* **Parameters:**
  * **args** ([*tuple*](https://docs.python.org/3/builtins/stdtypes.html#tuple) *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,*  *...* *]*) – Command and arguments to execute.
  * **cwd** (*Path*) – Working directory for the subprocess.
* **Returns:**
  Captured stdout, stderr, and return code. A program that cannot be found returns 127
  and one that cannot run returns 126, the statuses that a POSIX shell gives them, with
  the error of the system as stderr.
* **Return type:**
  [CommandResult](workspace-application.md#stelion.workspace.application.protocols.CommandResult)

<a id="module-stelion.workspace.infrastructure.data_loader"></a>

<a id="data-loader"></a>

## Data Loader

Load bundled package data resources via importlib.resources.

<a id="stelion.workspace.infrastructure.data_loader.StelionDataLoader"></a>

### *class* stelion.workspace.infrastructure.data_loader.StelionDataLoader

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Load files from the stelion.data package.

<a id="stelion.workspace.infrastructure.data_loader.StelionDataLoader.load_text"></a>

#### load_text(resource_path)

Load a text resource from the data directory.

* **Parameters:**
  **resource_path** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Dot-separated or slash-separated path relative to stelion/data/.
  Examples: `"references/design-principles.md"`,
  `"vscode/settings.json"`.
* **Returns:**
  UTF-8 decoded text content of the resource.
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="stelion.workspace.infrastructure.data_loader.StelionDataLoader.load_json"></a>

#### load_json(resource_path)

Load and parse a JSON resource from the data directory.

* **Parameters:**
  **resource_path** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Slash-separated path relative to stelion/data/.
* **Returns:**
  Deserialized JSON content.
* **Return type:**
  Any

<a id="module-stelion.workspace.infrastructure.template_engine"></a>

<a id="template-engine"></a>

## Template Engine

Simple placeholder substitution engine for template instantiation.

Replaces `{{ key }}` patterns in text files while respecting exclusion
patterns (GitHub Actions `${{ }}`, Conda Jinja2 `{{ pyproject.* }}`).

This is a standalone Phase 1 implementation. When stelion’s full template
engine is built, this module can be replaced via the protocol interface.

<a id="stelion.workspace.infrastructure.template_engine.substitute_in_file"></a>

### stelion.workspace.infrastructure.template_engine.substitute_in_file(path, bindings, delimiters=('{{ ', ' }}'), exclude_patterns=None)

Replace placeholder strings in a single file.

* **Parameters:**
  * **path** (*Path*) – File to process.
  * **bindings** ([*dict*](https://docs.python.org/3/builtins/stdtypes.html#dict) *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* [*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]*) – Mapping from placeholder name to replacement value.
  * **delimiters** ([*tuple*](https://docs.python.org/3/builtins/stdtypes.html#tuple) *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* [*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]*) – Opening and closing placeholder delimiters.
  * **exclude_patterns** (*Sequence* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]*  *|* *None*) – Regex patterns whose matches should be protected from substitution.
* **Returns:**
  Number of replacements made.
* **Return type:**
  [int](https://docs.python.org/3/builtins/functions.html#int)

<a id="stelion.workspace.infrastructure.template_engine.substitute_in_directory"></a>

### stelion.workspace.infrastructure.template_engine.substitute_in_directory(root, bindings, delimiters=('{{ ', ' }}'), exclude_patterns=None)

Replace placeholders in all text files under a directory.

* **Parameters:**
  * **root** (*Path*) – Directory to process recursively.
  * **bindings** ([*dict*](https://docs.python.org/3/builtins/stdtypes.html#dict) *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* [*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]*) – Mapping from placeholder name to replacement value.
  * **delimiters** ([*tuple*](https://docs.python.org/3/builtins/stdtypes.html#tuple) *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* [*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]*) – Opening and closing placeholder delimiters.
  * **exclude_patterns** (*Sequence* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]*  *|* *None*) – Regex patterns whose matches should be protected from substitution.
* **Returns:**
  Total number of replacements across all files.
* **Return type:**
  [int](https://docs.python.org/3/builtins/functions.html#int)

<a id="stelion.workspace.infrastructure.template_engine.copy_template"></a>

### stelion.workspace.infrastructure.template_engine.copy_template(source, target)

Copy a template directory, excluding .git.

* **Parameters:**
  * **source** (*Path*) – Template directory to copy from.
  * **target** (*Path*) – Destination directory (must not already exist).

<a id="stelion.workspace.infrastructure.template_engine.rename_paths"></a>

### stelion.workspace.infrastructure.template_engine.rename_paths(root, renames, bindings, delimiters=('{{ ', ' }}'))

Rename directories and files according to the rename mapping.

The rename values may contain placeholder references that are resolved
against `bindings`.

* **Parameters:**
  * **root** (*Path*) – Base directory containing the paths to rename.
  * **renames** (*Mapping* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* [*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]*) – Mapping from old relative path to new relative path template.
  * **bindings** ([*dict*](https://docs.python.org/3/builtins/stdtypes.html#dict) *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* [*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]*) – Placeholder values used to resolve templates in rename targets.
  * **delimiters** ([*tuple*](https://docs.python.org/3/builtins/stdtypes.html#tuple) *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* [*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]*) – Opening and closing placeholder delimiters.
* **Returns:**
  Number of renames performed.
* **Return type:**
  [int](https://docs.python.org/3/builtins/functions.html#int)

<a id="module-stelion.workspace.infrastructure.tree_scanner"></a>

<a id="tree-scanner"></a>

## Tree Scanner

Filesystem tree scanner for cross-project comparison.

<a id="stelion.workspace.infrastructure.tree_scanner.LocalTreeScanner"></a>

### *class* stelion.workspace.infrastructure.tree_scanner.LocalTreeScanner

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Scan a project directory and return a `TreeSnapshot`.

Uses `Path.iterdir()` recursively.  Respects include/exclude
glob patterns via [`fnmatch.fnmatch()`](https://docs.python.org/3/library/fnmatch.html#fnmatch.fnmatch).  Skips permission errors
and symlink cycles.

<a id="stelion.workspace.infrastructure.tree_scanner.LocalTreeScanner.scan"></a>

#### scan(project_dir, subtree, include, exclude, \*, project_name=None)

Scan a project directory and return a tree snapshot.

* **Parameters:**
  * **project_dir** (*Path*) – Root directory of the project.
  * **subtree** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Optional subdirectory to restrict the scan to.
  * **include** ([*tuple*](https://docs.python.org/3/builtins/stdtypes.html#tuple) *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,*  *...* *]*) – Glob patterns for files to include (empty means all).
  * **exclude** ([*tuple*](https://docs.python.org/3/builtins/stdtypes.html#tuple) *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,*  *...* *]*) – Glob patterns for entries to skip.
  * **project_name** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Override for the project key (defaults to directory name).
* **Returns:**
  Snapshot of the scanned file tree.
* **Return type:**
  [TreeSnapshot](workspace-domain.md#stelion.workspace.domain.comparison.TreeSnapshot)

<a id="module-stelion.workspace.infrastructure.manifest_loader"></a>

<a id="manifest-loader"></a>

## Manifest Loader

Parse stelion.yml into a WorkspaceManifest.

<a id="stelion.workspace.infrastructure.manifest_loader.load_manifest_mapping"></a>

### stelion.workspace.infrastructure.manifest_loader.load_manifest_mapping(path, \*, label='Manifest')

Load a YAML mapping used as a manifest or manifest overlay.

* **Parameters:**
  * **path** (*Path*) – YAML file to load.
  * **label** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Object name used in validation errors.
* **Returns:**
  Parsed top-level mapping.
* **Return type:**
  Mapping[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [object](https://docs.python.org/3/builtins/functions.html#object)]
* **Raises:**
  * [**FileNotFoundError**](https://docs.python.org/3/builtins/exceptions.html#FileNotFoundError) – If *path* does not exist.
  * [**ManifestValidationError**](workspace-exceptions.md#stelion.workspace.exceptions.ManifestValidationError) – If the YAML is invalid or its top level is not a mapping.

<a id="stelion.workspace.infrastructure.manifest_loader.load_manifest"></a>

### stelion.workspace.infrastructure.manifest_loader.load_manifest(path, root=None)

Load and validate a workspace manifest from a YAML file.

* **Parameters:**
  * **path** (*Path*) – Absolute or relative path to `stelion.yml`.
  * **root** (*Path* *|* *None*) – Root of the workspace, against which the paths written in the manifest are resolved.
    Defaults to the folder of the manifest, for a manifest placed at the root.
* **Returns:**
  Fully parsed and typed manifest.
* **Return type:**
  [WorkspaceManifest](workspace-domain.md#stelion.workspace.domain.manifest.WorkspaceManifest)
* **Raises:**
  * [**FileNotFoundError**](https://docs.python.org/3/builtins/exceptions.html#FileNotFoundError) – If the manifest file does not exist.
  * [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If required fields are missing or invalid.

<a id="module-stelion.workspace.infrastructure.settings_locator"></a>

<a id="settings-locator"></a>

## Settings Locator

Locate the root of a workspace and the configuration file of Stelion, through Hodegos.

Hodegos resolves both, as its specification states
([https://github.com/esther-poniatowski/hodegos/blob/main/docs/specification.md](https://github.com/esther-poniatowski/hodegos/blob/main/docs/specification.md)). The root is the
folder from which Stelion finds its configuration file and resolves the paths written in that
file. It is resolved in this order, which stops at the first answer:

1. the folder given by the option `--root`;
2. the folder named by the environment variable `STELION_ROOT`;
3. the nearest folder, from the current folder upward, that holds `stelion.yml` at one of its
   places;
4. the current folder.

The places of `stelion.yml` in a folder are, in order, the folder itself, its subfolder
`.config/`, and its subfolder `config/`. A configuration file kept in any other folder is named
by the option `--config`. When two places hold the file, the location is ambiguous and
`SettingsError` names both files. A configuration file named explicitly must exist. Without
any configuration file, Stelion runs on its built-in defaults.

<a id="stelion.workspace.infrastructure.settings_locator.TOOL"></a>

### stelion.workspace.infrastructure.settings_locator.TOOL *= Tool(name='stelion', extensions=('yml',), pyproject=False, stacked=False)*

the file `stelion.yml` and the variable `STELION_ROOT`.

* **Type:**
  Convention of Stelion for Hodegos

<a id="stelion.workspace.infrastructure.settings_locator.SETTINGS_FILE_NAME"></a>

### stelion.workspace.infrastructure.settings_locator.SETTINGS_FILE_NAME *= 'stelion.yml'*

Name of the configuration file of Stelion, written at the root when none exists.

<a id="stelion.workspace.infrastructure.settings_locator.SettingsLocation"></a>

### *class* stelion.workspace.infrastructure.settings_locator.SettingsLocation(root, settings_path)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Resolved root of a workspace and the configuration file found for it.

<a id="stelion.workspace.infrastructure.settings_locator.SettingsLocation.root"></a>

#### root *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

Absolute root of the workspace.

<a id="stelion.workspace.infrastructure.settings_locator.SettingsLocation.settings_path"></a>

#### settings_path *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path) | [None](https://docs.python.org/3/builtins/constants.html#None)*

Absolute path of the configuration file, or `None` when Stelion runs on its defaults.

<a id="stelion.workspace.infrastructure.settings_locator.SettingsLocation.target_path"></a>

#### *property* target_path *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

the existing one, else root `stelion.yml`.

* **Type:**
  Return the configuration file to write

<a id="stelion.workspace.infrastructure.settings_locator.locate_settings"></a>

### stelion.workspace.infrastructure.settings_locator.locate_settings(root, config, \*, cwd)

Resolve the root and the configuration file of a workspace through Hodegos.

* **Parameters:**
  * **root** (*Path* *|* *None*) – Folder given by `--root`, relative to *cwd* when relative; `None` to take the root
    from `STELION_ROOT` or to search for it.
  * **config** (*Path* *|* *None*) – Configuration file given by `--config`, relative to *cwd* when relative.
  * **cwd** (*Path*) – Current folder.
* **Returns:**
  The root, resolved, and the configuration file: *config* when named, otherwise the single
  place of the root holding `stelion.yml`, or `None` when no place holds it.
* **Return type:**
  [SettingsLocation](#stelion.workspace.infrastructure.settings_locator.SettingsLocation)
* **Raises:**
  [**SettingsError**](workspace-exceptions.md#stelion.workspace.exceptions.SettingsError) – If the file named by *config* does not exist, or if two places of the root hold a
      configuration file.

<a id="module-stelion.workspace.infrastructure.manifest_codec"></a>

<a id="manifest-codec"></a>

## Manifest Codec

Manifest parsing, defaulting, and rendering infrastructure.

<a id="stelion.workspace.infrastructure.manifest_codec.default_workspace_manifest"></a>

### stelion.workspace.infrastructure.manifest_codec.default_workspace_manifest(manifest_dir, github_user='')

Create the canonical default manifest model for a new workspace.

* **Parameters:**
  * **manifest_dir** (*Path*) – Directory that will contain `stelion.yml`.
  * **github_user** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – GitHub username for ecosystem defaults.
* **Returns:**
  Manifest with all fields set to their canonical defaults.
* **Return type:**
  [WorkspaceManifest](workspace-domain.md#stelion.workspace.domain.manifest.WorkspaceManifest)

<a id="stelion.workspace.infrastructure.manifest_codec.parse_workspace_manifest"></a>

### stelion.workspace.infrastructure.manifest_codec.parse_workspace_manifest(raw, manifest_dir)

Parse a raw manifest mapping into a typed workspace manifest.

* **Parameters:**
  * **raw** (*Mapping* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* *Any* *]*) – Raw YAML-loaded mapping.
  * **manifest_dir** (*Path*) – Directory containing the manifest file.
* **Returns:**
  Fully typed and validated manifest.
* **Return type:**
  [WorkspaceManifest](workspace-domain.md#stelion.workspace.domain.manifest.WorkspaceManifest)

<a id="stelion.workspace.infrastructure.manifest_codec.manifest_to_dict"></a>

### stelion.workspace.infrastructure.manifest_codec.manifest_to_dict(manifest)

Serialize a manifest model into YAML-safe primitives.

* **Parameters:**
  **manifest** ([*WorkspaceManifest*](workspace-domain.md#stelion.workspace.domain.manifest.WorkspaceManifest)) – Fully typed manifest model.
* **Returns:**
  Nested dictionary suitable for `yaml.safe_dump`.
* **Return type:**
  [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), Any]

<a id="stelion.workspace.infrastructure.manifest_codec.render_manifest"></a>

### stelion.workspace.infrastructure.manifest_codec.render_manifest(manifest)

Render a workspace manifest to YAML.

* **Parameters:**
  **manifest** ([*WorkspaceManifest*](workspace-domain.md#stelion.workspace.domain.manifest.WorkspaceManifest)) – Fully typed manifest model.
* **Returns:**
  YAML text representation.
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="module-stelion.workspace.infrastructure.spec_loader"></a>

<a id="spec-loader"></a>

## Spec Loader

Loader for comparison instruction files.

<a id="stelion.workspace.infrastructure.spec_loader.YamlSpecLoader"></a>

### *class* stelion.workspace.infrastructure.spec_loader.YamlSpecLoader

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Load and validate a comparison instruction YAML file.

Follows the validation pattern of `manifest_loader.py`.

<a id="stelion.workspace.infrastructure.spec_loader.YamlSpecLoader.load"></a>

#### load(path)

Load and validate a comparison spec from a YAML file.

* **Parameters:**
  **path** (*Path*) – Path to the instruction YAML file.
* **Returns:**
  Typed comparison specification.
* **Return type:**
  [ComparisonSpec](workspace-domain.md#stelion.workspace.domain.comparison.ComparisonSpec)

<a id="module-stelion.workspace.infrastructure.providers.common"></a>

<a id="providers-common"></a>

## Providers — Common

Readings shared by every provider: the languages, Git and the homepage.

<a id="stelion.workspace.infrastructure.providers.common.detect_languages"></a>

### stelion.workspace.infrastructure.providers.common.detect_languages(member_dir)

Return the languages of the source files of a member, in a fixed order.

The search covers `src/` when it exists, else the whole member.

* **Parameters:**
  **member_dir** (*Path*) – Folder of the member.
* **Returns:**
  Language names found by file extension.
* **Return type:**
  [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), …]

<a id="stelion.workspace.infrastructure.providers.common.has_git"></a>

### stelion.workspace.infrastructure.providers.common.has_git(member_dir)

Return whether the member is a Git checkout.

A submodule checkout holds a `.git` file instead of a folder, so both count.

<a id="stelion.workspace.infrastructure.providers.common.remote_homepage"></a>

### stelion.workspace.infrastructure.providers.common.remote_homepage(member_dir)

Return the GitHub page of the remote `origin` of a member, or `None`.

* **Parameters:**
  **member_dir** (*Path*) – Folder of the member.
* **Returns:**
  `https://github.com/<owner>/<repo>` when `origin` is a GitHub URL, else `None`.
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str) | None

<a id="stelion.workspace.infrastructure.providers.common.member_metadata"></a>

### stelion.workspace.infrastructure.providers.common.member_metadata(member_dir, provider, \*, name=None, version=None, homepage=None, github=None, status=MetadataStatus.CURRENT, issue='')

Return the metadata of a member from the fields that its metadata file states.

The fallbacks are shared by every provider: the folder name for the name, the GitHub remote for
the homepage, and the homepage for the GitHub repository. A provider reads no description: the
registry takes it from a job.

* **Parameters:**
  * **member_dir** (*Path*) – Folder of the member.
  * **provider** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Name of the provider that read the member.
  * **name** (*optional*) – Fields that the metadata file states; an absent field takes its fallback.
  * **version** (*optional*) – Fields that the metadata file states; an absent field takes its fallback.
  * **homepage** (*optional*) – Fields that the metadata file states; an absent field takes its fallback.
  * **github** (*optional*) – Fields that the metadata file states; an absent field takes its fallback.
  * **status** ([*MetadataStatus*](workspace-domain.md#stelion.workspace.domain.project.MetadataStatus)) – Status of the reading of the metadata file.
  * **issue** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Description of a missing or unreadable metadata file.
* **Returns:**
  Metadata of the member.
* **Return type:**
  [ProjectMetadata](workspace-domain.md#stelion.workspace.domain.project.ProjectMetadata)

<a id="module-stelion.workspace.infrastructure.providers.python"></a>

<a id="providers-python"></a>

## Providers — Python

Provider of Python members: reads `pyproject.toml`.

<a id="stelion.workspace.infrastructure.providers.python.PythonProvider"></a>

### *class* stelion.workspace.infrastructure.providers.python.PythonProvider

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Read the name, the version and the homepage of `[project]` in `pyproject.toml`.

<a id="stelion.workspace.infrastructure.providers.python.PythonProvider.name"></a>

#### name *= 'python'*

<a id="stelion.workspace.infrastructure.providers.python.PythonProvider.recognizes"></a>

#### recognizes(member_dir)

Return whether the member holds `pyproject.toml`.

<a id="stelion.workspace.infrastructure.providers.python.PythonProvider.read"></a>

#### read(member_dir)

Return the metadata of the member.

The homepage falls back on the GitHub remote. A file that cannot be parsed gives the status
`invalid_metadata`.

* **Parameters:**
  **member_dir** (*Path*) – Folder of the member.
* **Returns:**
  Metadata of the member.
* **Return type:**
  [ProjectMetadata](workspace-domain.md#stelion.workspace.domain.project.ProjectMetadata)

<a id="module-stelion.workspace.infrastructure.providers.tex"></a>

<a id="providers-tex"></a>

## Providers — TeX

Provider of TeX members: reads `build.lua` of l3build.

<a id="stelion.workspace.infrastructure.providers.tex.TexProvider"></a>

### *class* stelion.workspace.infrastructure.providers.tex.TexProvider

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Read the module and the version of a TeX package from `build.lua`.

A member with a `.sty` or `.cls` file at its root and no `build.lua` is a TeX package
without a metadata file, so it gets the status `missing_metadata`.

<a id="stelion.workspace.infrastructure.providers.tex.TexProvider.name"></a>

#### name *= 'tex'*

<a id="stelion.workspace.infrastructure.providers.tex.TexProvider.recognizes"></a>

#### recognizes(member_dir)

Return whether the member holds `build.lua`, or a `.sty` or `.cls` at its root.

<a id="stelion.workspace.infrastructure.providers.tex.TexProvider.read"></a>

#### read(member_dir)

Return the metadata of the member.

The name is the `module` of `build.lua`, or the folder name when the module is empty,
as in a repository of several packages. The homepage comes from the GitHub remote.

* **Parameters:**
  **member_dir** (*Path*) – Folder of the member.
* **Returns:**
  Metadata of the member.
* **Return type:**
  [ProjectMetadata](workspace-domain.md#stelion.workspace.domain.project.ProjectMetadata)

<a id="module-stelion.workspace.infrastructure.providers.node"></a>

<a id="providers-node"></a>

## Providers — Node

Provider of Node members: reads `package.json`.

<a id="stelion.workspace.infrastructure.providers.node.NodeProvider"></a>

### *class* stelion.workspace.infrastructure.providers.node.NodeProvider

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Read the name, the version and the repository of `package.json`.

<a id="stelion.workspace.infrastructure.providers.node.NodeProvider.name"></a>

#### name *= 'node'*

<a id="stelion.workspace.infrastructure.providers.node.NodeProvider.recognizes"></a>

#### recognizes(member_dir)

Return whether the member holds `package.json`.

<a id="stelion.workspace.infrastructure.providers.node.NodeProvider.read"></a>

#### read(member_dir)

Return the metadata of the member.

The GitHub repository comes from `homepage`, else from `repository`, else from the
remote. A file that cannot be parsed gives the status `invalid_metadata`.

* **Parameters:**
  **member_dir** (*Path*) – Folder of the member.
* **Returns:**
  Metadata of the member.
* **Return type:**
  [ProjectMetadata](workspace-domain.md#stelion.workspace.domain.project.ProjectMetadata)

<a id="module-stelion.workspace.infrastructure.providers.fallback"></a>

<a id="providers-fallback"></a>

## Providers — Fallback

Fallback provider: reads a member that no other provider recognizes, without a metadata file.

<a id="stelion.workspace.infrastructure.providers.fallback.FallbackProvider"></a>

### *class* stelion.workspace.infrastructure.providers.fallback.FallbackProvider

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Read the folder name, the remote and the languages of a member without known packaging.

The member has no metadata file of a provider, so its status is `missing_metadata`.

<a id="stelion.workspace.infrastructure.providers.fallback.FallbackProvider.name"></a>

#### name *= 'none'*

<a id="stelion.workspace.infrastructure.providers.fallback.FallbackProvider.recognizes"></a>

#### recognizes(member_dir)

Return `True`: the fallback reads any member.

<a id="stelion.workspace.infrastructure.providers.fallback.FallbackProvider.read"></a>

#### read(member_dir)

Return the metadata of the member, without a version.

* **Parameters:**
  **member_dir** (*Path*) – Folder of the member.
* **Returns:**
  Metadata of the member.
* **Return type:**
  [ProjectMetadata](workspace-domain.md#stelion.workspace.domain.project.ProjectMetadata)

<a id="module-stelion.workspace.infrastructure.environment_parser"></a>

<a id="environment-parser"></a>

## Environment Parser

Parse Conda environment.yml files into EnvironmentSpec.

<a id="stelion.workspace.infrastructure.environment_parser.CondaEnvironmentReader"></a>

### *class* stelion.workspace.infrastructure.environment_parser.CondaEnvironmentReader

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Read and parse a project’s environment.yml.

<a id="stelion.workspace.infrastructure.environment_parser.CondaEnvironmentReader.read"></a>

#### read(project_dir)

Parse environment.yml from a project directory.

* **Parameters:**
  **project_dir** (*Path*) – Root directory of the project.
* **Returns:**
  Parsed environment, or `None` if the file does not exist.
* **Return type:**
  [EnvironmentSpec](workspace-domain.md#stelion.workspace.domain.environment.EnvironmentSpec) | None

<a id="module-stelion.workspace.infrastructure.structured_parsers"></a>

<a id="structured-parsers"></a>

## Structured Parsers

Structured-file parsers for cross-project comparison.

All parsers consume **text content** (not file paths) and return a
nested `dict`.  The [`DispatchingParser`](#stelion.workspace.infrastructure.structured_parsers.DispatchingParser) maps file extensions
to concrete parsers – the extension seam for new formats.

<a id="stelion.workspace.infrastructure.structured_parsers.ContentParser"></a>

### *class* stelion.workspace.infrastructure.structured_parsers.ContentParser(\*args, \*\*kwargs)

Bases: [`Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol)

Protocol for parsing text content into a dict.

<a id="stelion.workspace.infrastructure.structured_parsers.ContentParser.parse"></a>

#### parse(content)

Parse text content and return a dictionary.

* **Parameters:**
  **content** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Raw text to parse.
* **Returns:**
  Parsed content as a dictionary.
* **Return type:**
  [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)

<a id="stelion.workspace.infrastructure.structured_parsers.TomlParser"></a>

### *class* stelion.workspace.infrastructure.structured_parsers.TomlParser

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Parse TOML text into a dict.

<a id="stelion.workspace.infrastructure.structured_parsers.TomlParser.parse"></a>

#### parse(content)

Parse TOML text and return a dictionary.

* **Parameters:**
  **content** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Raw TOML text.
* **Returns:**
  Parsed TOML data.
* **Return type:**
  [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)

<a id="stelion.workspace.infrastructure.structured_parsers.YamlParser"></a>

### *class* stelion.workspace.infrastructure.structured_parsers.YamlParser

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Parse YAML text into a dict.

<a id="stelion.workspace.infrastructure.structured_parsers.YamlParser.parse"></a>

#### parse(content)

Parse YAML text and return a dictionary.

* **Parameters:**
  **content** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Raw YAML text.
* **Returns:**
  Parsed YAML mapping.
* **Return type:**
  [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)

<a id="stelion.workspace.infrastructure.structured_parsers.JsonParser"></a>

### *class* stelion.workspace.infrastructure.structured_parsers.JsonParser

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Parse JSON text into a dict.

<a id="stelion.workspace.infrastructure.structured_parsers.JsonParser.parse"></a>

#### parse(content)

Parse JSON text and return a dictionary.

* **Parameters:**
  **content** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Raw JSON text.
* **Returns:**
  Parsed JSON object.
* **Return type:**
  [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)

<a id="stelion.workspace.infrastructure.structured_parsers.MarkdownSectionParser"></a>

### *class* stelion.workspace.infrastructure.structured_parsers.MarkdownSectionParser

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Parse Markdown into a nested dict keyed by header text.

The H1 title (`# Project`) is discarded — it always varies across
projects.  Text before the first H2 header is stored under
`_preamble`.  Leaf sections hold their body text as the value.
Sections with both body text and subsections store the body under a
`_body` key.

Example:

```default
## Overview            →  {"Overview": {"Motivation": "...", "Advantages": "..."}}
### Motivation
...
### Advantages
...
## Features            →  {"Features": "- [X] item\n..."}
```

<a id="stelion.workspace.infrastructure.structured_parsers.MarkdownSectionParser.parse"></a>

#### parse(content)

Parse Markdown text into a section-keyed dictionary.

* **Parameters:**
  **content** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Raw Markdown text.
* **Returns:**
  Nested dictionary keyed by section headers.
* **Return type:**
  [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)

<a id="stelion.workspace.infrastructure.structured_parsers.DispatchingParser"></a>

### *class* stelion.workspace.infrastructure.structured_parsers.DispatchingParser(parsers)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Route parsing to the correct backend based on file extension or hint.

* **Parameters:**
  **parsers** ([*dict*](https://docs.python.org/3/builtins/stdtypes.html#dict) *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* [*ContentParser*](#stelion.workspace.infrastructure.structured_parsers.ContentParser) *]*) – Mapping from extension (including dot, e.g. `".toml"`) to a parser
  instance.

<a id="stelion.workspace.infrastructure.structured_parsers.DispatchingParser.parse"></a>

#### parse(content, \*, extension='', hint=None)

Parse *content* using the parser identified by *hint* or *extension*.

* **Parameters:**
  * **content** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Raw file text.
  * **extension** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – File extension including the dot (e.g. `".toml"`).
  * **hint** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Parser name override (e.g. `"toml"`), takes precedence over
    *extension*.
* **Returns:**
  Parsed content as a nested dictionary.
* **Return type:**
  [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)

<a id="module-stelion.workspace.infrastructure.gitmodules_reader"></a>

<a id="gitmodules-reader"></a>

## Gitmodules Reader

Read the submodules that a repository declares in `.gitmodules`, through `git config`.

Git owns the format of `.gitmodules`, with its quoting, its case rules and its includes, so the
file is read by `git config --file` instead of a parser of Stelion.

<a id="stelion.workspace.infrastructure.gitmodules_reader.GitConfigSubmoduleReader"></a>

### *class* stelion.workspace.infrastructure.gitmodules_reader.GitConfigSubmoduleReader

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Read the submodule paths of a repository with `git config --file .gitmodules`.

<a id="stelion.workspace.infrastructure.gitmodules_reader.GitConfigSubmoduleReader.paths"></a>

#### paths(repo_dir, \*, strict=False)

Return the path of each submodule of *repo_dir*, by the name of the submodule.

* **Parameters:**
  * **repo_dir** (*Path*) – Folder that holds `.gitmodules`.
  * **strict** ([*bool*](https://docs.python.org/3/builtins/functions.html#bool)) – Require a readable declaration and a successful enumeration for pin coverage.
* **Returns:**
  Submodule paths, relative to *repo_dir*, keyed by submodule name; empty when the
  repository declares no submodule or Git is unavailable.
* **Return type:**
  [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]

<a id="module-stelion.workspace.infrastructure.gitmodules_parser"></a>

<a id="gitmodules-parser"></a>

## Gitmodules Parser

Parse .gitmodules files to detect git submodule dependency edges.

<a id="stelion.workspace.infrastructure.gitmodules_parser.scan_gitmodules"></a>

### stelion.workspace.infrastructure.gitmodules_parser.scan_gitmodules(project_dir, all_project_names)

Scan a project’s .gitmodules for ecosystem-internal submodule dependencies.

Only submodules whose name matches a known ecosystem project are returned.

* **Parameters:**
  * **project_dir** (*Path*) – Root directory of the project containing `.gitmodules`.
  * **all_project_names** ([*set*](https://docs.python.org/3/builtins/stdtypes.html#set) *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]*) – Known project names in the ecosystem.
* **Returns:**
  Dependency edges for submodules that reference ecosystem projects.
* **Return type:**
  [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[DependencyEdge](workspace-domain.md#stelion.workspace.domain.dependency.DependencyEdge)]

<a id="module-stelion.workspace.infrastructure.git_operations"></a>

<a id="git-operations"></a>

## Git Operations

Concrete git operations for submodule synchronization.

<a id="stelion.workspace.infrastructure.git_operations.SubprocessGitOperations"></a>

### *class* stelion.workspace.infrastructure.git_operations.SubprocessGitOperations

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Git operations implemented via subprocess calls.

<a id="stelion.workspace.infrastructure.git_operations.SubprocessGitOperations.head_commit"></a>

#### head_commit(repo_dir)

Read HEAD commit SHA from a repository.

* **Parameters:**
  **repo_dir** (*Path*) – Path to the git repository.
* **Returns:**
  Full SHA of the HEAD commit.
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="stelion.workspace.infrastructure.git_operations.SubprocessGitOperations.submodule_commit"></a>

#### submodule_commit(superproject_dir, submodule_path)

Read the recorded commit SHA for a submodule in a superproject.

* **Parameters:**
  * **superproject_dir** (*Path*) – Root directory of the superproject.
  * **submodule_path** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Relative path to the submodule within the superproject.
* **Returns:**
  Commit SHA recorded in the superproject tree.
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="stelion.workspace.infrastructure.git_operations.SubprocessGitOperations.fetch_remote"></a>

#### fetch_remote(repo_dir)

Fetch from the default remote.

* **Parameters:**
  **repo_dir** (*Path*) – Path to the git repository.

<a id="stelion.workspace.infrastructure.git_operations.SubprocessGitOperations.remote_head"></a>

#### remote_head(repo_dir, remote, branch)

Read the commit SHA of a remote tracking branch.

* **Parameters:**
  * **repo_dir** (*Path*) – Path to the git repository.
  * **remote** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Remote name (e.g. `"origin"`).
  * **branch** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Branch name on the remote.
* **Returns:**
  Full SHA of the remote tracking branch.
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="stelion.workspace.infrastructure.git_operations.SubprocessGitOperations.update_submodule_pointer"></a>

#### update_submodule_pointer(superproject_dir, submodule_path, commit)

Update a submodule to point at a specific commit.

* **Parameters:**
  * **superproject_dir** (*Path*) – Root directory of the superproject.
  * **submodule_path** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Relative path to the submodule.
  * **commit** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Target commit SHA.

<a id="stelion.workspace.infrastructure.git_operations.SubprocessGitOperations.commit_submodule_update"></a>

#### commit_submodule_update(superproject_dir, submodule_path, dependency, commit_short)

Stage and commit the submodule pointer change in the superproject.

* **Parameters:**
  * **superproject_dir** (*Path*) – Root directory of the superproject.
  * **submodule_path** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Relative path to the submodule.
  * **dependency** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Name of the dependency project for the commit message.
  * **commit_short** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Abbreviated commit SHA for the commit message.

<a id="stelion.workspace.infrastructure.git_operations.SubprocessGitOperations.is_clean"></a>

#### is_clean(repo_dir)

Check whether the working tree has no uncommitted changes.

* **Parameters:**
  **repo_dir** (*Path*) – Path to the git repository.
* **Returns:**
  `True` if the working tree is clean.
* **Return type:**
  [bool](https://docs.python.org/3/builtins/functions.html#bool)

<a id="stelion.workspace.infrastructure.git_operations.SubprocessGitOperations.update_local_clone"></a>

#### update_local_clone(repo_dir, commit)

Update local clone to the target commit via fast-forward merge.

* **Parameters:**
  * **repo_dir** (*Path*) – Path to the local clone.
  * **commit** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Target commit SHA to fast-forward to.
* **Returns:**
  The previous HEAD commit SHA.
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)
* **Raises:**
  [**SyncError**](workspace-exceptions.md#stelion.workspace.exceptions.SyncError) – If the working tree is dirty or fast-forward merge fails.

<a id="stelion.workspace.infrastructure.git_operations.SubprocessGitOperations.push_to_remote"></a>

#### push_to_remote(repo_dir, remote, branch)

Push the current HEAD to a remote branch.

* **Parameters:**
  * **repo_dir** (*Path*) – Path to the git repository.
  * **remote** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Remote name (e.g. `"origin"`).
  * **branch** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Branch to push.

<a id="module-stelion.workspace.infrastructure.bootstrap_git"></a>

<a id="bootstrap-git"></a>

## Bootstrap Git

Git-backed bootstrap helpers.

<a id="stelion.workspace.infrastructure.bootstrap_git.read_git_identity"></a>

### stelion.workspace.infrastructure.bootstrap_git.read_git_identity()

Read author identity from git config when available.

* **Returns:**
  A `(name, email)` pair, both empty if git config is unavailable.
* **Return type:**
  [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]

<a id="stelion.workspace.infrastructure.bootstrap_git.init_repository"></a>

### stelion.workspace.infrastructure.bootstrap_git.init_repository(target_dir, template)

Initialize a git repository for a bootstrapped project.

* **Parameters:**
  * **target_dir** (*Path*) – Root directory of the newly created project.
  * **template** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Name of the configured template, written in the message of the first commit.

<a id="module-stelion.workspace.infrastructure.bulk_operations"></a>

<a id="bulk-operations"></a>

## Bulk Operations

Concrete bulk operation implementations.

<a id="stelion.workspace.infrastructure.bulk_operations.CommandOperation"></a>

### *class* stelion.workspace.infrastructure.bulk_operations.CommandOperation(label, arguments_for, runner, exit_codes=frozenset({0}), log_for=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Run one command in the folder of each project, without a shell.

The outcome of each project carries the run, with its exit status and its captured output. The
command succeeds when its program exits with a status of success and, when the operation
declares a log for the project, writes that log. Before the run, the operation deletes an
earlier log and creates the folder of the log, so that a log left by an earlier run never
counts.

* **Parameters:**
  * **label** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Label of the operation, such as `exec: <command>` or `job: <name>`.
  * **arguments_for** (*Callable* *[* *[*[*ProjectMetadata*](workspace-domain.md#stelion.workspace.domain.project.ProjectMetadata) *]* *,* [*tuple*](https://docs.python.org/3/builtins/stdtypes.html#tuple) *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,*  *...* *]* *]*) – Program and arguments to run for a project.
  * **runner** ([*CommandRunner*](workspace-application.md#stelion.workspace.application.protocols.CommandRunner)) – Backend used to invoke processes.
  * **exit_codes** ([*frozenset*](https://docs.python.org/3/builtins/stdtypes.html#frozenset) *[*[*int*](https://docs.python.org/3/builtins/functions.html#int) *]* *,* *default frozenset* *(* *{0}* *)*) – Exit statuses of success.
  * **log_for** (*Callable* *[* *[*[*ProjectMetadata*](workspace-domain.md#stelion.workspace.domain.project.ProjectMetadata) *]* *,* *Path* *|* *None* *]*  *|* *None* *,* *default None*) – Log that the command must write for a project, or None when it must write none.

<a id="stelion.workspace.infrastructure.bulk_operations.CommandOperation.label"></a>

#### *property* label *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

Human-readable label describing this operation.

* **Returns:**
  Label given at construction.
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="stelion.workspace.infrastructure.bulk_operations.GitCommitOperation"></a>

### *class* stelion.workspace.infrastructure.bulk_operations.GitCommitOperation(message, runner)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Stage tracked changes and commit, skipping clean working trees.

* **Parameters:**
  * **message** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Commit message to use.
  * **runner** ([*CommandRunner*](workspace-application.md#stelion.workspace.application.protocols.CommandRunner)) – Backend used to invoke git processes.

<a id="stelion.workspace.infrastructure.bulk_operations.GitCommitOperation.label"></a>

#### *property* label *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

Human-readable label describing this operation.

* **Returns:**
  Formatted label prefixed with `commit:`.
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="stelion.workspace.infrastructure.bulk_operations.GitPushOperation"></a>

### *class* stelion.workspace.infrastructure.bulk_operations.GitPushOperation(remote, branch, runner)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Push the named branch to a remote.

* **Parameters:**
  * **remote** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Remote name (e.g. `"origin"`).
  * **branch** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Branch to push.
  * **runner** ([*CommandRunner*](workspace-application.md#stelion.workspace.application.protocols.CommandRunner)) – Backend used to invoke git processes.

<a id="stelion.workspace.infrastructure.bulk_operations.GitPushOperation.label"></a>

#### *property* label *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

Human-readable label describing this operation.

* **Returns:**
  Formatted label prefixed with `push:`.
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="module-stelion.workspace.infrastructure.dependency_scanners"></a>

<a id="dependency-scanners"></a>

## Dependency Scanners

Concrete dependency scanners used by the workspace graph builder.

<a id="stelion.workspace.infrastructure.dependency_scanners.EditablePipDependencyScanner"></a>

### *class* stelion.workspace.infrastructure.dependency_scanners.EditablePipDependencyScanner(env_reader)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Detect editable pip dependencies from environment.yml files.

* **Parameters:**
  **env_reader** ([*EnvironmentReader*](workspace-application.md#stelion.workspace.application.protocols.EnvironmentReader)) – Reader used to load environment specs from disk.

<a id="stelion.workspace.infrastructure.dependency_scanners.EditablePipDependencyScanner.scan"></a>

#### scan(project_name, project_dir, all_project_names)

Scan a project directory for editable pip dependency edges.

* **Parameters:**
  * **project_name** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Name of the project to scan.
  * **project_dir** (*Path*) – Root directory of the project.
  * **all_project_names** ([*set*](https://docs.python.org/3/builtins/stdtypes.html#set) *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]*) – Known project names in the ecosystem.
* **Returns:**
  Detected editable pip dependency edges.
* **Return type:**
  [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[DependencyEdge](workspace-domain.md#stelion.workspace.domain.dependency.DependencyEdge)]

<a id="stelion.workspace.infrastructure.dependency_scanners.EditablePipDependencyScanner.scan_with_spec"></a>

#### scan_with_spec(project_name, env_spec, all_project_names)

Scan using a pre-read environment spec instead of reading from disk.

* **Parameters:**
  * **project_name** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Name of the project to scan.
  * **env_spec** ([*EnvironmentSpec*](workspace-domain.md#stelion.workspace.domain.environment.EnvironmentSpec) *|* *None*) – Pre-read environment spec, or `None` to skip.
  * **all_project_names** ([*set*](https://docs.python.org/3/builtins/stdtypes.html#set) *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]*) – Known project names in the ecosystem.
* **Returns:**
  Detected editable pip dependency edges.
* **Return type:**
  [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[DependencyEdge](workspace-domain.md#stelion.workspace.domain.dependency.DependencyEdge)]

<a id="stelion.workspace.infrastructure.dependency_scanners.GitmodulesDependencyScanner"></a>

### *class* stelion.workspace.infrastructure.dependency_scanners.GitmodulesDependencyScanner

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Detect git submodule dependencies.

<a id="stelion.workspace.infrastructure.dependency_scanners.GitmodulesDependencyScanner.scan"></a>

#### scan(project_name, project_dir, all_project_names)

Scan a project for git submodule dependency edges.

* **Parameters:**
  * **project_name** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Name of the project to scan.
  * **project_dir** (*Path*) – Root directory of the project.
  * **all_project_names** ([*set*](https://docs.python.org/3/builtins/stdtypes.html#set) *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]*) – Known project names in the ecosystem.
* **Returns:**
  Detected submodule dependency edges.
* **Return type:**
  [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[DependencyEdge](workspace-domain.md#stelion.workspace.domain.dependency.DependencyEdge)]

<a id="module-stelion.workspace.infrastructure.renderers.comparison"></a>

<a id="renderers-comparison"></a>

## Renderers — Comparison

YAML serialization for comparison reports.

Terminal rendering (Rich tables) lives in the adapters layer. This module
handles only the machine-parseable YAML output, consistent with the
existing split where `renderers/yaml.py` serializes workspace artifacts.

<a id="stelion.workspace.infrastructure.renderers.comparison.render_tree_yaml"></a>

### stelion.workspace.infrastructure.renderers.comparison.render_tree_yaml(report)

Serialize a `TreeReport` to YAML.

* **Parameters:**
  **report** ([*TreeReport*](workspace-domain.md#stelion.workspace.domain.comparison.TreeReport)) – Aggregated tree comparison report.
* **Returns:**
  YAML text with a descriptive header comment.
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="stelion.workspace.infrastructure.renderers.comparison.render_file_yaml"></a>

### stelion.workspace.infrastructure.renderers.comparison.render_file_yaml(report)

Serialize a `FileReport` to YAML.

* **Parameters:**
  **report** ([*FileReport*](workspace-domain.md#stelion.workspace.domain.comparison.FileReport)) – Aggregated file comparison report.
* **Returns:**
  YAML text with a descriptive header comment.
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="module-stelion.workspace.infrastructure.renderers.vscode"></a>

<a id="renderers-vs-code"></a>

## Renderers — VS Code

Render VS Code .code-workspace files (JSON with comments).

<a id="stelion.workspace.infrastructure.renderers.vscode.VSCodeWorkspaceFileRenderer"></a>

### *class* stelion.workspace.infrastructure.renderers.vscode.VSCodeWorkspaceFileRenderer(loader, reader=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Render a VS Code workspace file using injected package data loading.

* **Parameters:**
  * **loader** ([*PackageDataLoader*](workspace-application.md#stelion.workspace.application.protocols.PackageDataLoader)) – Loader for bundled package data files.
  * **reader** ([*FileReader*](workspace-application.md#stelion.workspace.application.protocols.FileReader) *|* *None*) – Optional file reader for custom settings sources.

<a id="module-stelion.workspace.infrastructure.renderers.yaml"></a>

<a id="renderers-yaml"></a>

## Renderers — YAML

Render YAML workspace artifacts: dependencies.yml, projects.yml, environment.yml.

<a id="stelion.workspace.infrastructure.renderers.yaml.render_dependency_yaml"></a>

### stelion.workspace.infrastructure.renderers.yaml.render_dependency_yaml(graph)

Generate dependencies.yml as a structured YAML file.

* **Parameters:**
  **graph** ([*DependencyGraph*](workspace-domain.md#stelion.workspace.domain.dependency.DependencyGraph)) – Detected and manual dependency edges.
* **Returns:**
  YAML text with a descriptive header comment.
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="stelion.workspace.infrastructure.renderers.yaml.render_projects_yaml"></a>

### stelion.workspace.infrastructure.renderers.yaml.render_projects_yaml(inventory, manifest_dir)

Generate projects.yml as a structured YAML registry.

* **Parameters:**
  * **inventory** ([*ProjectInventory*](workspace-domain.md#stelion.workspace.domain.project.ProjectInventory)) – Discovered projects with metadata.
  * **manifest_dir** (*Path*) – Directory containing the workspace manifest, used for relative paths.
* **Returns:**
  YAML text with a descriptive header comment.
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="stelion.workspace.infrastructure.renderers.yaml.render_environment"></a>

### stelion.workspace.infrastructure.renderers.yaml.render_environment(environment)

Generate a shared Conda environment.yml.

* **Parameters:**
  **environment** ([*EnvironmentSpec*](workspace-domain.md#stelion.workspace.domain.environment.EnvironmentSpec)) – Merged environment specification.
* **Returns:**
  YAML text, prefixed with warning comments if issues were detected.
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)
