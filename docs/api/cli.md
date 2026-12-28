<a id="module-stelion.cli"></a>

<a id="command-line-interface"></a>

# Command-Line Interface

Command-line interface for the stelion package.

Defines commands available via `python -m stelion` or `stelion` if installed as a script.

Top-level commands:

- `info`: Display diagnostic information.
- `workspace`: Multi-project workspace management.
- `task`: Run the tasks of the manifest, each a command on chosen members.
- `submodule`: Submodule synchronization commands.
- `compare`: Cross-project comparison commands.
- `layout`: Check a repository against the layout that its consumer declares.

> **See also**
>
> `typer.Typer`
> : Library for building CLI applications: [https://typer.tiangolo.com/](https://typer.tiangolo.com/)

<a id="stelion.cli.EXIT_ERROR"></a>

### stelion.cli.EXIT_ERROR *= 2*

Exit status of layout check when the check cannot run.

<a id="stelion.cli.cli_info"></a>

### stelion.cli.cli_info()

Display version and platform diagnostics.

<a id="stelion.cli.cli_layout_check"></a>

### stelion.cli.cli_layout_check(layout=<typer.models.OptionInfo object>, root=<typer.models.OptionInfo object>, output_format=<typer.models.OptionInfo object>, output=<typer.models.OptionInfo object>, anagraphe_config=<typer.models.OptionInfo object>, report_from=<typer.models.OptionInfo object>)

Check the repository at the root against a layout of format stelion:layout@1.

The exit status is 0 when no finding is reported, 1 when one is, and 2 when the check cannot
run: an unreadable or invalid layout, a missing or invalid configuration of Anagraphe, or a
folder of the report that does not hold the root.

<a id="stelion.cli.main_callback"></a>

### stelion.cli.main_callback(version=<typer.models.OptionInfo object>)

Root command for the package command-line interface.

* **Parameters:**
  **version** ([*bool*](https://docs.python.org/3/builtins/functions.html#bool)) – If `True`, print the package version and exit.
