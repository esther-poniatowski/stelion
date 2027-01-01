# Cross-Project Comparison

Directory structures and file contents can be compared across several projects with the comparison commands of Stelion. Any number of projects can be compared at once, unlike with standard diff tools. In a tree comparison, corresponding files are inferred from the similarity of their names, and the presence of each file is reported per project.

## Commands

### `stelion compare tree`

Compare the directory structure of selected projects.

```sh
stelion compare tree [--subtree PATH] [--include GLOB] [--exclude-pattern GLOB] [FILTERS]
```

| Option | Effect |
| --- | --- |
| `--subtree PATH` | Limit the scan to a subdirectory (e.g. `src/`, `docs/`) |
| `--include GLOB` | Comma-separated glob patterns for files to include (e.g. `*.py,*.toml`) |
| `--exclude-pattern GLOB` | Comma-separated glob patterns to exclude (e.g. `__pycache__,*.pyc`) |

Directories are matched first at each depth level, then files within matched directories. A directory rename, such as `docs/guide/` to `docs/guides/`, therefore appears as a single correspondence between directories when each of the two names is held by one project only. The files below the renamed directory are not matched: they are reported as present only in the project whose directory name is shown.

At each level, matching proceeds in three passes:

1. **Exact** --- identical names.
2. **Case-insensitive** --- same name modulo case.
3. **Fuzzy** --- similar names via `difflib.SequenceMatcher` (threshold: 0.6).

For each matched node, the report states the projects in which the node is **present** and those from which it is **absent**. There is no single status label --- a file may appear in any subset of the selected projects.

#### Example

```sh
stelion compare tree --names architekta,morpha,glossa --subtree docs/
```

Output:

```text
                        Architecture Comparison (docs/)
┏━━━━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━┓
┃ Path             ┃ Type ┃ architekta ┃ glossa ┃ morpha ┃ Match ┃ Similarity ┃
┡━━━━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━┩
│ _src             │ dir  │     ✓      │   ✓    │   ✓    │ exact │            │
│   _src/conf.py   │ file │     ✓      │   ✓    │   ✓    │ exact │            │
│ adr              │ dir  │     ✓      │   ✗    │   ✓    │ exact │            │
│   adr/a.md       │ file │     ✓      │   ✗    │   ✓    │ exact │            │
│ guide            │ dir  │     ✓      │   ✓    │   ✓    │ exact │            │
│   guide/usage.md │ file │     ✓      │   ✓    │   ✓    │ exact │            │
└──────────────────┴──────┴────────────┴────────┴────────┴───────┴────────────┘

Summary: 6 nodes — 4 in all, 2 in some, 0 unique  (3 dirs, 3 files)
```

### `stelion compare files`

Compare the contents of specific files across projects.

```sh
stelion compare files <paths...> [--granularity survey|detail] [FILTERS]
```

| Option | Effect |
| --- | --- |
| `<paths...>` | One or more relative file paths to compare |
| `--granularity survey` | (Default) Group projects by content identity, report pairwise similarity |
| `--granularity detail` | Unified diffs against a reference project (requires `--reference`) |
| `--reference PROJECT` | Reference project for detail-mode diffs |

The comparison strategy depends on the file type:

**Structured files** (`.toml`, `.yaml`, `.yml`, `.json`, `.md`): Parsed into nested dictionaries and compared field by field using dotted paths (e.g. `project.version`, `tool.pytest.ini_options.testpaths`). Each field shows its value per project, with absent fields marked explicitly. In a Markdown file, each section is one field, and the level-1 title is ignored together with the text that directly follows it. The option `--granularity` has no effect on these files.

**Unstructured files** (every other extension, and files without extension): In `survey` mode (default), compared by **variant grouping** --- projects with identical content are grouped together. The divergence between projects is measured by pairwise similarity scores. In `detail` mode, unified diffs are computed from the `--reference` project to every other project.

#### Example: structured comparison

```sh
stelion compare files pyproject.toml --names architekta,morpha
```

Output:

```text
╭─ pyproject.toml — differs ───────────────────────────────────╮
│ Field                │ architekta │ morpha                    │
│ project.name         │ architekta │ morpha                    │
│ project.version      │ 0.0.0      │ 0.0.0                    │
│ project.requires-py… │ >=3.12     │ >=3.12                   │
│ project.dependencies │ [grayskul… │ [pyyaml, …]              │
╰──────────────────────────────────────────────────────────────╯

Summary: 1 files — 0 identical, 1 different, 0 errors
```

#### Example: unstructured comparison

```sh
stelion compare files NOTICE --names architekta,morpha,glossa
```

Output:

```text
╭─ NOTICE — differs ────────────────────────────────────╮
│   Group 1: architekta (45 lines)                      │
│   Group 2: glossa (52 lines)                          │
│   Group 3: morpha (38 lines)                          │
│                                                       │
│   architekta ↔ glossa: 62.3%                          │
│   architekta ↔ morpha: 58.1%                          │
│   glossa ↔ morpha: 71.5%                              │
╰───────────────────────────────────────────────────────╯
```

#### Example: detail mode with reference

```sh
stelion compare files NOTICE --granularity detail --reference architekta --names architekta,morpha,glossa
```

Output:

```text
╭─ NOTICE — differs ──────────────────────────────────────────╮
│ Reference: architekta                                       │
│                                                             │
│ architekta -> glossa                                        │
│ (no changes)                                                │
│                                                             │
│ architekta -> morpha                                        │
│ --- architekta                                              │
│ +++ morpha                                                  │
│ @@ -1,2 +1,2 @@                                             │
│  Shared line                                                │
│ -Architekta specific.                                       │
│ +Morpha specific.                                           │
│                                                             │
│ Similarities:                                               │
│ architekta ↔ glossa: 100.0%                                 │
│ architekta ↔ morpha: 83.9%                                  │
│ glossa ↔ morpha: 83.9%                                      │
╰─────────────────────────────────────────────────────────────╯
```

## Shared Options

In both commands, the projects can be selected with the filter options of the bulk commands. The format, the instruction file and the workspace are set by the other options:

| Option | Effect |
| --- | --- |
| `--names a,b,c` | Restrict to named projects |
| `--pattern REGEX` | Match project names by regular expression |
| `--git-only` | Only projects with a git repository |
| `--exclude x,y` | Exclude named projects |
| `--format text` | (Default) Rich terminal table |
| `--format yaml` | Machine-parseable YAML output |
| `--output FILE` / `-o` | Save the report to a file; a `.yml` or `.yaml` name selects YAML |
| `--instruction FILE` | Load comparison spec from a YAML instruction file |
| `--root PATH` / `-r`, `--config PATH` / `-c` | Root of the workspace and configuration file (see the CLI reference) |

At least two projects must be selected for a comparison.

## Instruction Files

For complex comparisons, write a declarative YAML instruction file instead of passing many CLI options. To load this file, use the option `--instruction FILE`.

When the option `--instruction` is given, the instruction file is the **sole source of truth** --- the target and filter options must not be given on the command line.

### Tree mode

```yaml
projects: [architekta, morpha, glossa]

mode: tree
tree:
  subtree: src/
  include_patterns: ["*.py", "*.toml"]
  exclude_patterns: ["__pycache__", "*.pyc"]
```

### File mode

```yaml
projects: [architekta, morpha, glossa]

mode: files
files:
  granularity: survey
  entries:
    - canonical: pyproject.toml
      selectors: [project.name, project.version, project.dependencies]
    - canonical: README.md
    - canonical: .vscode/settings.json
      overrides:
        glossa: .vscode/project-settings.json
      parser_hint: json
```

For detail mode with a reference project:

```yaml
projects: [architekta, morpha, glossa]

mode: files
files:
  granularity: detail
  reference: architekta
  entries:
    - canonical: NOTICE
    - canonical: LICENSE
```

### Entry fields

| Field | Required | Description |
| --- | --- | --- |
| `canonical` | yes | Standard relative path for this file |
| `overrides` | no | `{project: actual_path}` for projects with a different filename |
| `selectors` | no | Dotted field paths to compare (empty = all fields) |
| `parser_hint` | no | Force a parser regardless of extension (e.g. `toml`, `yaml`, `json`) |

## Output Formats

### Terminal (default)

Rich tables and panels rendered to the terminal. A tree comparison is shown as a table with presence indicators per project. A file comparison is shown as one panel per file, with details per field or per variant.

### YAML (`--format yaml`)

Machine-parseable YAML written to stdout. Includes the full report structure: matches, summaries, field diffs, variant groups, and pairwise similarities.

```sh
stelion compare tree --names architekta,morpha --format yaml > tree-report.yml
stelion compare files pyproject.toml --names architekta,morpha --format yaml > file-report.yml
```

## Error Handling

- **Missing files**: If a file cannot be read in one project, the error is recorded as an issue on the result. Other files and projects continue normally.
- **Parse errors**: If a structured file has invalid syntax, the parse error is recorded and the file is skipped for that project.
- **Fewer than 2 projects**: The command exits with an error if fewer than two projects match the filters.
- **Conflicting options**: The option `--instruction` must not be combined with target or filter options. The conflicting options are listed in the error.
