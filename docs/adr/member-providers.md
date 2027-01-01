# Member providers

**Status**: Accepted. Step A6 amended it on 2026-12-29: the descriptions come from a job.

## Problem

The researcher ruled on 2026-12-24 that Stelion serves projects of any kind. Its workspace code read every member as a Python package. As a result, the TeX package Diakosmos entered the registry with the status `missing_pyproject`, and the placeholder `<missing-pyproject>` replaced its version and homepage. The default editor extensions were those of Python. The key `discovery.markers` decided the members, and it also implied their packaging: a workspace listed `*.sty` to admit TeX packages.

The design must read each member through the packaging that it declares, without stating twice which file identifies which packaging.

## Decision drivers

- **One source of recognition**: the knowledge that `pyproject.toml` identifies a Python package must live in one place.
- **Separate membership**: the folders that are members vary with the workspace, and a later step adds members that a submodule pattern finds before their files exist.
- **Configurable precedence**: a member that two providers recognize, such as a Python package that ships a TeX style, must have a declared reader.
- **Tool independence of members**: a member must not hold a file for Stelion.

## Considered designs

### Recognition by the provider

Each provider recognizes its own files. The manifest states only the order in which the providers are tried and an exception for chosen members. Membership stays in the section `discovery`, and without markers a folder is a member when a provider recognizes it.

### Markers per provider

The key `discovery.markers` maps each provider to its markers, in order of precedence. One key decides both membership and reading. Therefore, when a submodule pattern finds a member before its files exist, no provider reads that member. The manifest also restates the files that each provider recognizes. When a marker disagrees with its provider, the reading is wrong, and no error reports it.

### Declaration by each member

Each member names its provider in a file of its own. The file restates the packaging that `pyproject.toml`, `build.lua` or `package.json` already declares. That declaration also puts a file of Stelion in every repository.

## Assessment

| Driver | Provider recognition | Markers per provider | Member declaration |
| --- | --- | --- | --- |
| One source of recognition | High, provider owns recognition | Low, repeated file rules | Low, repeated packaging |
| Separate membership | High, independent discovery | Low, marker required | Low, file required |
| Configurable precedence | High, order and exceptions | Medium, marker order | Medium, local choice |
| Tool independence | High, native files | High, workspace settings | Low, member file |

A provider needs a recognition rule and a metadata reader. A workspace can then change precedence without changing either. An explicit member override handles a repository whose files match several providers. Submodule selection can identify a member even before checkout.

The registry can obtain descriptions from a declared field, parse the README itself or run its owner's command. The first route permits stale copies. The second duplicates the prose selection rule. The job preserves one rule at the cost of a command per member.

## Decision

Four providers read the members:

- `python` reads the table `[project]` of `pyproject.toml`;
- `tex` reads the `module` and `packageversion` of `build.lua`, the build file of l3build, and also recognizes a `*.sty` or `*.cls` file at the root;
- `node` reads `package.json`;
- `none`, the fallback, reads no metadata file of a member that no other provider recognizes.

The key `discovery.providers` orders the first three, by default `[python, tex, node]`, and the key `discovery.member_providers` names the provider of a member by its folder. The default of `discovery.markers` becomes empty, and a folder is a member when a provider recognizes it. When a manifest sets markers, the markers decide membership, and the providers still choose the reader. Every provider applies the same fallbacks: the folder name and the GitHub remote.

The registry states the provider of each member. Its statuses are `current`, `missing_metadata` and `invalid_metadata` for every provider, and it omits an absent version instead of writing a placeholder. The default editor extensions split into a generic list and one list per provider. A workspace file recommends the lists of the providers that read its members.

No provider reads a description. The description of a repository is the first line of prose of its README, by the rule of `architekta description show`. The registry shows the description that a job prints, the job named by `generate.projects_registry.description_job`. Only `workspace sync` and `workspace status` run it, since one call of Architekta per member costs about 0.2 s. A declared field, such as the `description` of `pyproject.toml`, is a copy that Architekta aligns, so Stelion does not read it.

The environment reader checks the Conda file `environment.yml` for every provider. An absent file yields no environment. A separate reader would require a distinct environment format and a rule for merging its requirements.

## Consequences

- A new packaging enters as one provider and one extension list. The selector and the registry stay unchanged.
- A workspace that listed markers to admit other packagings can drop them, since the default membership follows the providers.
- The registry and GitHub show one description, since both take it from the rule of Architekta. Without the job, the registry omits the description.

## References

- [Provider and description decisions](https://github.com/esther-poniatowski/geonexus/blob/f53582f97cb392b6dfd288d7215be95cd074f6c1/_handoff_tool-boundaries.md#L846-L847) record the rejected alternatives and ownership of descriptions.
- [Provider tests](../../tests/test_stelion/test_providers.py) exercise recognition, precedence and fallbacks.
- [Description tests](../../tests/test_stelion/test_descriptions.py) distinguish the job output from the copy in package metadata.
