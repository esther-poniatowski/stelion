# Members and Providers

Stelion registers the members of a workspace, groups them in the editor workspace, and runs bulk commands and jobs on them. The section `discovery` of the manifest decides which folders are members. Then one provider reads each member, according to its packaging: Python, TeX, Node, or none.

## Finding the Members

Stelion lists the folders of each path of `discovery.scan_dirs`, relative to the root of the workspace. Stelion skips a folder named under `discovery.exclude` and a folder whose name starts with a dot. Each remaining folder is a member when it meets one of two conditions:

- With `discovery.markers` empty, the default, a provider recognizes the folder, as the next section describes.
- With `discovery.markers` set, the folder holds a file that matches one of the markers. A marker is a file name, such as `pyproject.toml`, or a glob pattern, such as `*.sty`.

The key `discovery.submodules` adds the submodules of the root: each submodule whose path in `.gitmodules` matches one of its patterns is a member. A pattern matches the path folder by folder, so `projects/*` selects `projects/alpha` and leaves out `projects/alpha/vendor`. Git reads `.gitmodules`, through `git config --file`. A submodule without a checkout remains a member, with the status `uninitialized`:

- the providers leave it unread;
- every bulk command and every job skips it, with the detail `uninitialized-project`.

```yaml
discovery:
  scan_dirs: []
  submodules: [projects/*]
```

An existing directory listed in `discovery.extra_paths` is a member. The key `discovery.include_self` adds the root to the editor workspace under the name `discovery.self_name`.

## Choosing the Provider of a Member

Each provider recognizes the files of its packaging and reads the metadata of the members that hold them:

| Provider | Recognizes | Reads |
| --- | --- | --- |
| `python` | `pyproject.toml` | the name, version and `urls.homepage` of the table `[project]` |
| `tex` | `build.lua`, or a `*.sty` or `*.cls` file at the root | the `module` and `packageversion` of the build file of l3build |
| `node` | `package.json` | the `name`, `version`, `homepage` and `repository` |
| `none` | any folder | no metadata file: the folder name and the remote only |

The key `discovery.providers` lists the providers in the order of trial, by default `[python, tex, node]`. The first provider that recognizes a member reads it, so a Python package that also ships a `.sty` file is read by `python`. A provider absent from the list reads only the members that `discovery.member_providers` assigns to it. The fallback `none` reads every member that the listed providers leave, and the list never holds it.

The key `discovery.member_providers` names the provider of one member, by the name of its folder, in place of the order. For example, the fallback can read a repository whose `pyproject.toml` is a template with placeholders:

```yaml
discovery:
  scan_dirs: [../]
  providers: [python, tex, node]
  member_providers:
    template: none
```

Every provider applies the same fallbacks to the fields that its file leaves out:

- The name falls back on the name of the folder. A build file of l3build that holds several packages sets `module = ""`, so its member takes the name of its folder.
- The homepage falls back on the remote `origin`, when that remote is on GitHub.

## Describing the Members

No provider reads a description. The description of a repository is the first line of prose of its README, by a rule that Architekta owns. The key `generate.projects_registry.description_job` names a job of the manifest that prints that description for each member, as `architekta description show` does:

```yaml
jobs:
  describe:
    description: Print the description of each member.
    command: [architekta, description, show, "{path}"]
generate:
  projects_registry:
    description_job: describe
```

Stelion runs the job whenever it generates artifacts or checks for drift. The commands `workspace sync` and `workspace status` both run the job. So do `workspace register` and `workspace init` with an existing manifest. Even a sync for a single artifact runs the job.

On status 0, Stelion takes the first output line as the member's description. Status 1 means the member has no description. For other statuses, Stelion records the failure in the member's `issue` field. Without `description_job`, the registry omits all descriptions.

## Reading the Registry

The command `stelion workspace sync` writes the registry `projects.yml`, with one entry per member:

| Field | Value |
| --- | --- |
| `status` | `current`: the provider read its metadata file; `missing_metadata`: the member holds no metadata file; `invalid_metadata`: the file cannot be parsed; `uninitialized`: the member is a submodule without a checkout |
| `provider` | the provider that read the member |
| `description` | the description that the description job prints |
| `version` | the declared version |
| `languages` | the languages of the source files, from their extensions |
| `path` | the folder of the member, relative to the root |
| `github`, `homepage` | the GitHub repository and the homepage |
| `issue` | the metadata file that is missing or unreadable, a failure of the description job, or `uninitialized-project` |

The registry omits absent values. For example, the fallback supplies no version. The registry uses each member name as a key. For duplicate names, the last entry wins.

## Recommending Editor Extensions

With the default editor settings, the workspace file, `dev-repos.code-workspace` by default, recommends two groups of extensions. A generic group, such as spelling and Git, comes first. Then come the extensions of each provider that reads at least one member, in the order of `discovery.providers`. For example, a workspace with a TeX member recommends LaTeX Workshop, and only a workspace with a Node member recommends ESLint. The overrides of `vscode.extensions_overrides` follow, and each extension appears once. With a settings file of its own, under `vscode.source`, the workspace recommends only its overrides.
