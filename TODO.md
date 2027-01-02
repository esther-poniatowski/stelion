# Stelion task list


## Cross-project comparison

- [ ] Match the files below a renamed directory. When `docs/guide/` in one project corresponds to `docs/guides/` in another, the command `compare tree` matches the two directories, but reports `a.md`, present in both, as absent from the second project. In [the comparison](src/stelion/workspace/domain/comparison.py), the children of a matched directory are filtered by its canonical path through `_is_direct_child`, so the files below the other name are dropped. Update [the comparison guide](docs/guide/comparison.md) in the same change. 🆔 renamed-directory-children
- [ ] Compare the text that follows the level-1 title of a Markdown file. The command `compare files README.md` reports two files as identical when only this text differs. In [the parsers](src/stelion/workspace/infrastructure/structured_parsers.py), the section of level 1 is skipped together with its body, although the docstring of `MarkdownSectionParser` announces that the text before the first level-2 heading is stored under `_preamble`. Update [the comparison guide](docs/guide/comparison.md) in the same change. 🆔 markdown-preamble
- [ ] Count the lines of a variant exactly. A file of two lines that ends with a newline is reported with "3 lines", because [the comparison](src/stelion/workspace/domain/comparison.py) adds 1 to the number of newlines. 🆔 variant-line-count

## Workspace initialization

- [ ] Correct the docstring of the command `workspace init` in [the commands](src/stelion/workspace/adapters/commands.py). It states that `stelion.yml` is written with the auto-discovered projects, whereas only the default values are written and the names of the projects are printed. 🆔 init-docstring

## Dependency graph

- [ ] Reject a manual edge without `dependent` or `dependency`. In [the manifest codec](src/stelion/workspace/infrastructure/manifest_codec.py), both names default to an empty string, so the edge enters the graph between two unnamed projects. 🆔 manual-edge-names
- [ ] Report a missing folder of `dependencies.scan_paths` when the graph is built. In [the graph construction](src/stelion/workspace/application/graph.py), the folder is skipped silently, whereas the pin scan stops with an error. 🆔 graph-missing-scan-path
- [ ] Scan each folder once. A discovered project that is also listed under `dependencies.scan_paths` is scanned twice by [the graph construction](src/stelion/workspace/application/graph.py), so its edges are duplicated, whereas the pin scan identifies each folder by its resolved path. 🆔 graph-duplicate-edges
