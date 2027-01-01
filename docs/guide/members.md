# Members and Providers

The members of a workspace are the projects that are registered, grouped in the editor workspace, and processed by bulk commands and jobs. The folders that are members are selected in the section `discovery` of the manifest. Each member is then read by one provider, according to its packaging: Python, TeX, Node, or none.

## Finding the Members

The folders to scan are listed under the key `discovery.scan_dirs`, by paths relative to the root of the workspace. Among their direct subfolders, those listed under the key `discovery.exclude` and those whose name starts with a dot are skipped. Each remaining folder is a member when it meets the condition set by the key `discovery.markers`:

- With `discovery.markers` empty, the default, the folder must be recognized by a provider, as described in the next section.
- With `discovery.markers` set, the folder must hold a file that matches one of the markers. A marker is a file name, such as `pyproject.toml`, or a glob pattern, such as `*.sty`.

To add submodules of the root, list patterns under the key `discovery.submodules`: each submodule whose path in `.gitmodules` matches one of these patterns is a member. A pattern is matched with the path folder by folder, so `projects/*` selects `projects/alpha` and leaves out `projects/alpha/vendor`. The file `.gitmodules` is read by Git, through `git config --file`. A submodule without a checkout remains a member, with the status `uninitialized`:

- it is left unread by the providers;
- it is skipped by every bulk command and every job, with the detail `uninitialized-project`.

```yaml
discovery:
  scan_dirs: []
  submodules: [projects/*]
```

An existing directory listed under the key `discovery.extra_paths` is a member. The root itself is added to the editor workspace by default, under the name given by the key `discovery.self_name`. To leave the root out, set the key `discovery.include_self` to `false`.

## Choosing the Provider of a Member

Each member is recognized by the files present in its folder, and its metadata are read from the metadata file of the provider:

| Provider | Recognizes | Reads |
| --- | --- | --- |
| `python` | `pyproject.toml` | the name, version and `urls.homepage` of the table `[project]` |
| `tex` | `build.lua`, or a `*.sty` or `*.cls` file at the root | the `module` and `packageversion` of the build file of l3build |
| `node` | `package.json` | the `name`, `version`, `homepage` and `repository` |
| `none` | any folder | no metadata file: the folder name, the remote and the languages only |

The order in which the providers are tried is set by the key `discovery.providers`, by default `[python, tex, node]`. Each member is read by the first provider that recognizes it, so a Python package that also ships a `.sty` file is read by the provider `python`. A provider absent from the list reads only the members assigned to it under the key `discovery.member_providers`. Every member recognized by none of the listed providers is read by the fallback `none`, which must not be listed.

To assign a provider to one member regardless of this order, map the name of its folder to the name of the provider under the key `discovery.member_providers`. For example, a repository whose `pyproject.toml` is a template with placeholders can be read by the fallback:

```yaml
discovery:
  scan_dirs: [../]
  providers: [python, tex, node]
  member_providers:
    template: none
```

For the fields left out of the metadata file, the same fallbacks are applied by every provider:

- The name falls back on the name of the folder. For a repository of several packages, the build file of l3build sets `module = ""`, so the member takes the name of its folder.
- The homepage falls back on the remote `origin`, when that remote is on GitHub.

## Describing the Members

The description of a member is read by no provider. The description of a repository is the first line of prose of its README, according to a rule of Architekta. To add the descriptions to the registry, declare a job whose command prints the description of a member, such as `architekta description show`, and name this job under the key `generate.projects_registry.description_job`:

```yaml
jobs:
  describe:
    description: Print the description of each member.
    command: [architekta, description, show, "{path}"]
generate:
  projects_registry:
    description_job: describe
```

The job is run whenever artifacts are generated or checked for drift: by the commands `workspace sync`, `workspace status` and `workspace register`, and by the command `workspace init` with an existing manifest. The job is run even when a single artifact is synchronized.

On status 0, the first output line is taken as the description of the member. Status 1 means that the member has no description. For other statuses, the failure is recorded in the field `issue` of the member. Without the key `description_job`, all descriptions are omitted from the registry.

## Reading the Registry

The registry `projects.yml` is written with the other artifacts, for instance by the command `stelion workspace sync`. It holds one entry per member name:

| Field | Value |
| --- | --- |
| `status` | `current`: the metadata file was read by the provider; `missing_metadata`: the member holds no metadata file; `invalid_metadata`: the file cannot be parsed; `uninitialized`: the member is a submodule without a checkout |
| `provider` | the provider that read the member |
| `description` | the description printed by the description job |
| `version` | the declared version |
| `languages` | the languages of the source files, from their extensions |
| `path` | the folder of the member, relative to the root |
| `github`, `homepage` | the GitHub repository and the homepage |
| `issue` | the metadata file that is missing or unreadable, a failure of the description job, or `uninitialized-project` |

Absent values are omitted from the registry. For example, no version is supplied by the fallback. Each entry is keyed by the name of the member. When two members have the same name, only the last entry is kept.

## Recommending Editor Extensions

With the default editor settings, two groups of extensions are recommended in the workspace file, `dev-repos.code-workspace` by default. A generic group, such as spelling and Git, comes first. Then come the extensions of each provider that reads at least one member, in the order of the key `discovery.providers`; those of a provider absent from this key come last. For example, LaTeX Workshop is recommended in a workspace with a TeX member, and ESLint only in a workspace with a Node member. The overrides listed under the key `vscode.extensions_overrides` follow, and each extension appears once. When a settings file is named under the key `vscode.source`, only the extensions listed under the key `vscode.extensions_overrides` are recommended.
