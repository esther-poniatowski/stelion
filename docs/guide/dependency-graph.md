# Dependency graph

The dependency graph draws an edge from project A to project B and records the source that justifies it. Each edge stores its semantic kind separately from its mechanism. As a result, the same mechanism can serve several kinds: a Git submodule can provide either a build tool or incorporated content.

## Edge kinds

The edge kind states how project B serves project A.

| Kind | Role |
| --- | --- |
| `runtime/package` | supplies a package imported or executed by the dependent |
| `build/tooling` | supplies a tool that builds, checks, generates or maintains artifacts |
| `content/submodule` | supplies source, documentation, LaTeX or other incorporated content |
| `workspace/containment` | the workspace coordinates the dependency as a managed member |

A `workspace/containment` edge says that a workspace manages a member repository. The edge does not say that the workspace imports or executes the member. Therefore, this kind uses `workspace_discovery` or `workspace_manifest`. Those mechanisms cannot represent the other kinds.

## Edge fields

Every generated record defines the following properties. An edge with mechanism `pin` also records `commit`, `resource` and `pin_type`.

| Field | Meaning |
| --- | --- |
| `dependent` | project that holds the edge |
| `dependency` | project that supplies the package, tool, content or member repository |
| `kind` | semantic role of the dependency |
| `source_declaration` | configuration entry or file section that justifies the edge |
| `mechanism` | integration method |
| `version_policy` | rule that selects the package release, checkout or commit |
| `optional` | whether project A can operate without project B |
| `provenance` | whether a scanner found the edge or the manifest stated it |
| `integration_path` | path or target used by the mechanism |

The `automatic` value states that a scanner found the edge. This value does not imply that Stelion updates the dependency automatically.

## Detected sources

Three sources supply the default graph. The workspace can also configure readers for exact pins.

| Declaration | Default kind | Mechanism | Version policy | Status |
| --- | --- | --- | --- | --- |
| editable pip entry in `environment.yml` | `runtime/package` | `editable_pip` | `workspace_checkout` | required, automatic |
| known-project entry in `.gitmodules` | `content/submodule` | `git_submodule` | `pinned_commit` | required, automatic |
| project selected by workspace discovery | `workspace/containment` | `workspace_discovery` | `workspace_checkout` | required, automatic |

The manifest can refine a scanner's default kind by dependency name:

```yaml
integrations:
  canonical_mechanisms:
    ktisma:
      type: tool
      mechanism: git_submodule
      edge_kind: build/tooling
```

An override applies to detected consumption edges of the named dependency. A workspace containment edge keeps its own kind. A manual edge replaces every automatic edge with the same `dependent` and `dependency` values. The pin check reads the original files.

## Pin inspection

A version policy identifies a selection rule. To compare actual commits, configure an owner command for each pin type under `dependencies.pin_readers`. The workspace must provide the command. The default scanners supply no commit values.

```yaml
dependencies:
  pin_readers:
    package:
      read: [owner, read, "{path}"]
      members:
        names: [alpha, beta]
      copies: [owner, copies]
      raise: [owner, raise]
alignment:
  library:
    version: "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
    members: [alpha]
```

The example uses a program named `owner`. Supply `read` for every reader. Add `copies` to check managed files and `raise` to edit pins. Use the [job filters](jobs.md#declaring-a-job) under `members` to restrict the scan. Each command runs in the selected repository. Stelion expands the job fields and passes the arguments directly to the program. A reader must match at least one member, and an explicit `names` list must contain at least one name.

### Scope

The scan includes discovered members and `dependencies.scan_paths`. Use `dependencies.pin_submodules` to select submodules by root. For example, `vault: [projects/*]` selects direct project submodules of the scan root `vault`. The extra paths affect only the pin scan. For the workspace root, Stelion uses `discovery.submodules` unless `pin_submodules` specifies patterns for `.`.

The scan identifies repositories by resolved path. The selected names must be distinct. Missing directories, uninitialized submodules and ambiguous names make the scan incomplete.

### Reader contract

The reader must exit with status 0 and print one JavaScript Object Notation (JSON) object to standard output. Include `pins` even when the list is empty. The example records one pin.

```json
{
  "version": 1,
  "pins": [
    {
      "dependency": "library",
      "resource": "library",
      "commit": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "file": "config/deps.yml",
      "locator": "library",
      "kind": "runtime/package"
    }
  ]
}
```

The field `dependency` names the graph endpoint. Stelion compares commits by `resource`. Use the same identifier for every consumer of one package. Give independently versioned packages distinct identifiers even when they share a repository.

Supply the full commit as 40 or 64 hexadecimal digits. The `file` path must point to an existing file in the member. The `locator` identifies the entry in that file. Choose a `kind` that describes how the member consumes the resource.

A copy reader compares managed files with the expected output. For example, `{"version": 1, "copies": [{"file": "guide.md", "status": "changed"}]}` records an edited file. Report `missing` when the file is absent. Use `indeterminate` when the reader cannot compare the file. An indeterminate comparison fails the check and preserves confirmed pin and copy findings. Return an empty `copies` list when every copy matches. Equal commits can still yield different files.

### Checking and applying changes

The command `stelion pins check` reports divergent commits by resource, changed copies and planned raises. A completed check returns 0 even when commits or copies differ. A missing reader, invalid report or incomplete plan gives status 1. A configuration error gives status 2.

In the example, both members declare `library` in `config/deps.yml`. Only `alpha` needs a change. The check lists both pins and plans one raise.

```text
library
  alpha config/deps.yml:library aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
  beta config/deps.yml:library bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb
planned alpha config/deps.yml:library library aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa -> bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb
```

An empty report means the commits agree, the checked copies match and the plan requires no raises.

The key `alignment` maps each resource to its target commit and members. Set `version` to a full commit. The `members` list must contain at least one name. Each name must occur once and identify a member that declares the resource.

To apply the plan, run `stelion pins raise`. Each affected pin type needs a `raise` command. Stelion scans the files again and validates the whole plan before writing.

Stelion calls the write command once per file. Stelion appends a JSON object with `version: 1` and a list named `raises`. Each entry identifies the pin by `file`, `locator` and `resource`. The fields `observed` and `target` give the old and new commits.

The owner must check every observed commit before editing the file. Stelion reads back the pins after each batch. A failed batch stops further writes. The report lists applied, failed and pending updates and marks updates with unreadable results as `unverified`.

Stelion runs the configured readers when it generates the graph or checks it for drift. A failed scan leaves the previous graph intact. A manual edge can replace a reader's edge in the graph. The pin check still compares the original pins.

## Manual assertions

When no scanner reads the source, the manifest must state a complete edge. The entry supplies the semantic kind and every policy field:

```yaml
dependencies:
  manual_edges:
    - dependent: analysis
      dependency: morpha
      kind: runtime/package
      source_declaration: environment.yml:dependencies
      mechanism: conda
      version_policy: ">=0.2,<0.3"
      optional: false
      integration_path: morpha
```

Stelion writes `provenance: manual` for this record. An edge that manually includes a workspace member uses `kind: workspace/containment` with `mechanism: workspace_manifest`.

## Generated records

The generated `dependencies.yml` stores automatic and manual assertions under one `edges` key. Each record is self-contained:

```yaml
edges:
  - dependent: techne
    dependency: ktisma
    kind: build/tooling
    source_declaration: '.gitmodules:submodule "vendor/ktisma"'
    mechanism: git_submodule
    version_policy: pinned_commit
    optional: false
    provenance: automatic
    integration_path: vendor/ktisma
```

When a legacy manual edge uses `detail`, Stelion continues to read it. Stelion maps `detail` to `integration_path`. Stelion also derives the missing kind and version policy from the mechanism. The next rendered manifest uses the canonical fields.
