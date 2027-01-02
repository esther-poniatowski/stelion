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

An edge of kind `workspace/containment` means that a workspace manages a member repository, not that the workspace imports or executes the member. Therefore, this kind must use the mechanism `workspace_discovery` or `workspace_manifest`. Those mechanisms cannot represent the other kinds.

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
| `provenance` | whether a scanner or a pin reader found the edge, or the manifest stated it |
| `integration_path` | path or target used by the mechanism |

The value `automatic` means that a scanner or a pin reader found the edge, not that Stelion updates the dependency automatically.

## Detected sources

The default graph is built from three sources. Readers for exact pins can also be configured in the workspace.

| Declaration | Default kind | Mechanism | Version policy | Status |
| --- | --- | --- | --- | --- |
| editable pip entry in `environment.yml` | `runtime/package` | `editable_pip` | `workspace_checkout` | required, automatic |
| known-project entry in `.gitmodules` | `content/submodule` | `git_submodule` | `pinned_commit` | required, automatic |
| project selected by workspace discovery | `workspace/containment` | `workspace_discovery` | `workspace_checkout` | required, automatic |

The default kind set by a scanner can be refined in the manifest, by dependency name:

```yaml
integrations:
  canonical_mechanisms:
    ktisma:
      type: tool
      mechanism: git_submodule
      edge_kind: build/tooling
```

An override applies to detected consumption edges of the named dependency. A workspace containment edge keeps its own kind. A manual edge replaces every automatic edge with the same `dependent` and `dependency` values. The pin check is unaffected by overrides and manual edges, since it reads the original files.

## Pin inspection

A version policy identifies a selection rule. To compare actual commits, configure an owner command for each pin type under `dependencies.pin_readers`. The workspace must provide the command. No commit value is supplied by the default scanners.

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

The example uses a program named `owner`. Supply the key `read` for every reader. Add the key `copies` to check managed files and the key `raise` to edit pins. Use the [job filters](jobs.md#declaring-a-job) under `members` to restrict the scan. Each command runs in the selected repository. The job fields are expanded, and the arguments are passed directly to the program. A reader must match at least one member, and an explicit `names` list must contain at least one name.

### Scope

The repositories scanned are the discovered members, the folders listed under the key `dependencies.scan_paths` and the submodules selected under the key `dependencies.pin_submodules`. These submodules are selected by root. For example, the direct project submodules of the scan root `vault` are selected by the entry `vault: [projects/*]`. The selected submodules affect only the pin scan, whereas the folders listed under `dependencies.scan_paths` are also read by the default scanners. For the workspace root, the patterns are taken from the key `discovery.submodules`, unless the key `pin_submodules` specifies patterns for `.`.

Repositories are identified by their resolved path. The selected names must be distinct. Missing directories, uninitialized submodules and ambiguous names make the scan incomplete.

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

The project that supplies the resource is named by the field `dependency`. Commits are compared between the pins that hold the same value of the field `resource`. Use the same identifier for every consumer of one package. Give independently versioned packages distinct identifiers even when they share a repository.

Supply the full commit as 40 or 64 hexadecimal digits. The path given by the field `file` must point to an existing file in the member. The entry in that file is identified by the field `locator`. Choose a value of the field `kind` that describes how the member consumes the resource. The value `workspace/containment` is refused.

Managed files are compared with the expected output by a copy reader. For example, an edited file is recorded by the report `{"version": 1, "copies": [{"file": "guide.md", "status": "changed"}]}`. Report `missing` when the file is absent. Use `indeterminate` when the reader cannot compare the file. An indeterminate comparison fails the check and preserves confirmed pin and copy findings. Return an empty `copies` list when every copy matches. Equal commits can still yield different files.

### Checking and applying changes

To list the divergent commits of each resource, the changed copies and the planned raises, run the command `stelion pins check`. The exit status is 0 for a completed check, even when commits or copies differ. The status is 1 for an incomplete scan, an indeterminate copy comparison or an incomplete plan, and 2 for a configuration error. A scan is incomplete, for example, after a missing reader, a failed command or an invalid report.

In the example, both members declare `library` in `config/deps.yml`. Only the pin of `alpha` must change. Both pins are listed by the check, and one raise is planned.

```text
library
  alpha config/deps.yml:library aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
  beta config/deps.yml:library bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb
planned alpha config/deps.yml:library library aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa -> bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb
```

An empty report means that the commits agree, the checked copies match and the plan requires no raises.

The target commit and the members of each resource are set under the key `alignment`. Set the key `version` to a full commit. The `members` list must contain at least one name. Each name must occur once and identify a member that declares the resource.

To apply the plan, run `stelion pins raise`. Each affected pin type must have a command under the key `raise`. Before any write, the files are scanned again and the whole plan is validated.

The write command is called once per file. A JSON object with `version: 1` and a list named `raises` is appended to its arguments. In each entry of the list, the pin is identified by the fields `file`, `locator` and `resource`. The old and new commits are given by the fields `observed` and `target`.

The owner must check every observed commit before editing the file. The pins are read back after each batch. After a failed batch, no further write is made. Applied, failed and pending updates are listed in the report, and updates with unreadable results are marked as `unverified`.

The configured readers are also run when the graph is generated or checked for drift. After a failed scan, the previous graph is left intact. In the graph, a manual edge can replace the edge found by a reader. The pin check still compares the original pins.

## Manual assertions

When no scanner reads the source, the edge must be stated in the manifest. The entry must name the two projects and the mechanism. It should also supply the semantic kind and every policy field, since a missing field takes a default value:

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

This record is written with `provenance: manual`. An edge that manually includes a workspace member must use `kind: workspace/containment`, and should use `mechanism: workspace_manifest`.

## Generated records

Automatic and manual assertions are stored under one key `edges` in the generated file `dependencies.yml`. Each record is self-contained:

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

A legacy manual edge that uses the key `detail` is still read. The value of `detail` is mapped to the key `integration_path`. In any manual edge, a missing kind or version policy is derived from the mechanism. The canonical fields are used in the next rendered manifest.
