"""Manifest parsing, defaulting, and rendering infrastructure."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Mapping

import yaml

from ..domain.bulk import ProjectFilter
from ..domain.dependency import (
    DependencyKind,
    DependencyMechanism,
    validate_kind_mechanism,
)
from ..domain.manifest import (
    CanonicalMechanism,
    DependenciesConfig,
    DependencyGraphConfig,
    DiscoveryConfig,
    EcosystemDefaults,
    GenerateConfig,
    IntegrationsConfig,
    ManualEdge,
    ProjectsRegistryConfig,
    ReferenceImplementation,
    ReferencesConfig,
    SharedEnvironmentConfig,
    TemplateConfig,
    VSCodeConfig,
    WorkspaceFileConfig,
    WorkspaceManifest,
)
from ..domain.job import DEFAULT_EXIT_CODES, JobDefinition
from ..domain.provider import ALL_PROVIDERS, FALLBACK, PROVIDERS
from ..exceptions import ManifestValidationError


def default_workspace_manifest(manifest_dir: Path, github_user: str = "") -> WorkspaceManifest:
    """Create the canonical default manifest model for a new workspace.

    Parameters
    ----------
    manifest_dir : Path
        Directory that will contain ``stelion.yml``.
    github_user : str
        GitHub username for ecosystem defaults.

    Returns
    -------
    WorkspaceManifest
        Manifest with all fields set to their canonical defaults.
    """
    return WorkspaceManifest(
        discovery=DiscoveryConfig(
            scan_dirs=("../",),
            exclude=(manifest_dir.name,),
            include_self=True,
            self_name=manifest_dir.name,
        ),
        template=TemplateConfig(source=""),
        defaults=EcosystemDefaults(github_user=github_user),
        vscode=VSCodeConfig(),
        generate=GenerateConfig(
            shared_environment=SharedEnvironmentConfig(name=manifest_dir.name),
        ),
        integrations=IntegrationsConfig(),
        names_in_use={},
        dependencies=DependenciesConfig(),
        references=ReferencesConfig(),
        manifest_dir=manifest_dir,
    )


def parse_workspace_manifest(raw: Mapping[str, Any], manifest_dir: Path) -> WorkspaceManifest:
    """Parse a raw manifest mapping into a typed workspace manifest.

    Parameters
    ----------
    raw : Mapping[str, Any]
        Raw YAML-loaded mapping.
    manifest_dir : Path
        Directory containing the manifest file.

    Returns
    -------
    WorkspaceManifest
        Fully typed and validated manifest.
    """
    raw = _to_mapping(raw, "manifest")
    _validate_manifest_mapping(raw)
    defaults = default_workspace_manifest(manifest_dir)

    discovery_raw = _get_section(raw, "discovery", required=True)
    template_raw = _get_section(raw, "template")
    defaults_raw = _get_section(raw, "defaults")
    vscode_raw = _get_section(raw, "vscode")
    generate_raw = _get_section(raw, "generate", required=True)
    integrations_raw = _get_section(raw, "integrations")
    dependencies_raw = _get_section(raw, "dependencies")
    references_raw = _get_section(raw, "references")

    try:
        manifest = WorkspaceManifest(
            discovery=DiscoveryConfig(
                scan_dirs=_coalesce_tuple(
                    discovery_raw.get("scan_dirs"),
                    defaults.discovery.scan_dirs,
                    "discovery.scan_dirs",
                ),
                exclude=_coalesce_tuple(
                    discovery_raw.get("exclude"),
                    defaults.discovery.exclude,
                    "discovery.exclude",
                ),
                markers=_coalesce_tuple(
                    discovery_raw.get("markers"),
                    defaults.discovery.markers,
                    "discovery.markers",
                ),
                extra_paths=_coalesce_tuple(
                    discovery_raw.get("extra_paths"),
                    defaults.discovery.extra_paths,
                    "discovery.extra_paths",
                ),
                include_self=_coalesce_bool(
                    discovery_raw.get("include_self"),
                    defaults.discovery.include_self,
                    "discovery.include_self",
                ),
                self_name=_coalesce_str(
                    discovery_raw.get("self_name"),
                    defaults.discovery.self_name,
                    "discovery.self_name",
                ),
                providers=_parse_provider_order(discovery_raw.get("providers")),
                member_providers=_parse_member_providers(discovery_raw.get("member_providers")),
                submodules=_coalesce_tuple(
                    discovery_raw.get("submodules"),
                    defaults.discovery.submodules,
                    "discovery.submodules",
                ),
            ),
            template=TemplateConfig(
                source=_coalesce_str(
                    template_raw.get("source"),
                    defaults.template.source,
                    "template.source",
                ),
                delimiters=_coalesce_delimiters(
                    template_raw.get("delimiters"),
                    defaults.template.delimiters,
                    "template.delimiters",
                ),
                exclude_patterns=_coalesce_tuple(
                    template_raw.get("exclude_patterns"),
                    defaults.template.exclude_patterns,
                    "template.exclude_patterns",
                ),
                renames=_coalesce_str_map(
                    template_raw.get("renames"),
                    dict(defaults.template.renames),
                    "template.renames",
                ),
            ),
            defaults=EcosystemDefaults(
                github_user=_coalesce_str(
                    defaults_raw.get("github_user"),
                    defaults.defaults.github_user,
                    "defaults.github_user",
                ),
                channel_name=_coalesce_str(
                    defaults_raw.get("channel_name"),
                    defaults.defaults.channel_name,
                    "defaults.channel_name",
                ),
                license=_coalesce_str(
                    defaults_raw.get("license"),
                    defaults.defaults.license,
                    "defaults.license",
                ),
            ),
            vscode=VSCodeConfig(
                source=_coalesce_str(
                    vscode_raw.get("source"), defaults.vscode.source, "vscode.source"
                ),
                settings_overrides=_coalesce_mapping(
                    vscode_raw.get("settings_overrides"),
                    defaults.vscode.settings_overrides,
                    "vscode.settings_overrides",
                ),
                extensions_overrides=_coalesce_tuple(
                    vscode_raw.get("extensions_overrides"),
                    defaults.vscode.extensions_overrides,
                    "vscode.extensions_overrides",
                ),
            ),
            generate=_parse_generate_config(generate_raw, defaults.generate),
            integrations=_parse_integrations_config(integrations_raw),
            names_in_use=_coalesce_str_map(raw.get("names_in_use"), {}, "names_in_use"),
            dependencies=_parse_dependencies_config(dependencies_raw),
            references=ReferencesConfig(
                expected=_coalesce_tuple(references_raw.get("expected"), (), "references.expected"),
            ),
            manifest_dir=manifest_dir,
            jobs=_parse_jobs(_get_section(raw, "jobs")),
        )
    except ValueError as exc:
        raise ManifestValidationError(str(exc)) from exc
    job = manifest.generate.projects_registry.description_job
    if job and job not in manifest.jobs:
        known = ", ".join(sorted(manifest.jobs)) or "none"
        raise ManifestValidationError(
            f"Field 'generate.projects_registry.description_job' names the unknown job {job!r};"
            f" the jobs of the manifest are: {known}."
        )
    return manifest


def manifest_to_dict(manifest: WorkspaceManifest) -> dict[str, Any]:
    """Serialize a manifest model into YAML-safe primitives.

    Parameters
    ----------
    manifest : WorkspaceManifest
        Fully typed manifest model.

    Returns
    -------
    dict[str, Any]
        Nested dictionary suitable for ``yaml.safe_dump``.
    """
    return {
        "discovery": {
            "scan_dirs": list(manifest.discovery.scan_dirs),
            "exclude": list(manifest.discovery.exclude),
            "markers": list(manifest.discovery.markers),
            "extra_paths": list(manifest.discovery.extra_paths),
            "include_self": manifest.discovery.include_self,
            "self_name": manifest.discovery.self_name,
            "providers": list(manifest.discovery.providers),
            "member_providers": dict(manifest.discovery.member_providers),
            "submodules": list(manifest.discovery.submodules),
        },
        "template": {
            "source": manifest.template.source,
            "delimiters": list(manifest.template.delimiters),
            "exclude_patterns": list(manifest.template.exclude_patterns),
            "renames": dict(manifest.template.renames),
        },
        "defaults": {
            "github_user": manifest.defaults.github_user,
            "channel_name": manifest.defaults.channel_name,
            "license": manifest.defaults.license,
        },
        "vscode": {
            "source": manifest.vscode.source,
            "settings_overrides": dict(manifest.vscode.settings_overrides),
            "extensions_overrides": list(manifest.vscode.extensions_overrides),
        },
        "generate": {
            "workspace_file": {"output": manifest.generate.workspace_file.output},
            "projects_registry": {
                "output": manifest.generate.projects_registry.output,
                "description_job": manifest.generate.projects_registry.description_job,
            },
            "dependency_graph": {"output": manifest.generate.dependency_graph.output},
            "shared_environment": {
                "output": manifest.generate.shared_environment.output,
                "name": manifest.generate.shared_environment.name,
            },
        },
        "names_in_use": dict(manifest.names_in_use),
        "integrations": {
            "canonical_mechanisms": {
                name: {
                    "type": value.type,
                    "mechanism": value.mechanism,
                    "edge_kind": value.edge_kind,
                }
                for name, value in manifest.integrations.canonical_mechanisms.items()
            },
            "reference_implementations": [
                {"module": ref.module, "description": ref.description}
                for ref in manifest.integrations.reference_implementations
            ],
        },
        "dependencies": {
            "manual_edges": [
                {
                    "dependent": edge.dependent,
                    "dependency": edge.dependency,
                    "kind": edge.kind,
                    "mechanism": edge.mechanism,
                    "source_declaration": edge.source_declaration,
                    "version_policy": edge.version_policy,
                    "optional": edge.optional,
                    "integration_path": edge.integration_path,
                }
                for edge in manifest.dependencies.manual_edges
            ],
            "scan_paths": list(manifest.dependencies.scan_paths),
            "superproject_paths": list(manifest.dependencies.superproject_paths),
        },
        "references": {"expected": list(manifest.references.expected)},
        "jobs": {name: _job_to_dict(job) for name, job in manifest.jobs.items()},
    }


def _job_to_dict(job: JobDefinition) -> dict[str, Any]:
    """Serialize one job, writing only the fields of ``members`` that select, and ``exit_codes``
    and ``log`` only when the job declares them."""
    members: dict[str, Any] = {}
    if job.members.names:
        members["names"] = list(job.members.names)
    if job.members.pattern is not None:
        members["pattern"] = job.members.pattern
    if job.members.git_only:
        members["git_only"] = True
    if job.members.exclude:
        members["exclude"] = list(job.members.exclude)
    raw: dict[str, Any] = {
        "description": job.description,
        "command": list(job.command),
        "members": members,
    }
    if job.exit_codes != DEFAULT_EXIT_CODES:
        raw["exit_codes"] = sorted(job.exit_codes)
    if job.log is not None:
        raw["log"] = job.log
    return raw


def render_manifest(manifest: WorkspaceManifest) -> str:
    """Render a workspace manifest to YAML.

    Parameters
    ----------
    manifest : WorkspaceManifest
        Fully typed manifest model.

    Returns
    -------
    str
        YAML text representation.
    """
    return yaml.safe_dump(manifest_to_dict(manifest), sort_keys=False)


_KNOWN_TOP_LEVEL_KEYS = frozenset(
    {
        "discovery",
        "template",
        "defaults",
        "vscode",
        "generate",
        "integrations",
        "names_in_use",
        "dependencies",
        "references",
        "jobs",
    }
)


def _validate_manifest_mapping(raw: Mapping[str, Any]) -> None:
    """Reject a raw manifest that lacks a required section or field, or holds an unknown key."""
    unknown = set(raw) - _KNOWN_TOP_LEVEL_KEYS
    if unknown:
        listed = ", ".join(sorted(unknown))
        raise ManifestValidationError(f"Unknown top-level manifest key(s): {listed}.")

    discovery = _get_section(raw, "discovery", required=True)
    if "scan_dirs" not in discovery:
        raise ManifestValidationError("Section 'discovery' is missing required field 'scan_dirs'.")
    _ensure_known_keys(
        discovery,
        {
            "scan_dirs",
            "exclude",
            "markers",
            "extra_paths",
            "include_self",
            "self_name",
            "providers",
            "member_providers",
            "submodules",
        },
        "discovery",
    )
    _ensure_known_keys(
        _get_section(raw, "template"),
        {"source", "delimiters", "exclude_patterns", "renames"},
        "template",
    )
    _ensure_known_keys(
        _get_section(raw, "defaults"),
        {"github_user", "channel_name", "license"},
        "defaults",
    )
    _ensure_known_keys(
        _get_section(raw, "vscode"),
        {"source", "settings_overrides", "extensions_overrides"},
        "vscode",
    )
    _ensure_known_keys(
        _get_section(raw, "generate", required=True),
        {
            "workspace_file",
            "projects_registry",
            "dependency_graph",
            "shared_environment",
        },
        "generate",
    )
    _ensure_known_keys(
        _get_section(raw, "integrations"),
        {"canonical_mechanisms", "reference_implementations"},
        "integrations",
    )
    _ensure_known_keys(
        _get_section(raw, "dependencies"),
        {"manual_edges", "scan_paths", "superproject_paths", "extra_scan_dirs"},
        "dependencies",
    )
    _ensure_known_keys(
        _get_section(raw, "references"),
        {"expected"},
        "references",
    )


def _parse_generate_config(raw: Mapping[str, Any], defaults: GenerateConfig) -> GenerateConfig:
    """Build the generation settings of ``generate``, missing fields taken from *defaults*."""
    wf = _get_nested_section(raw, "workspace_file", "generate")
    pr = _get_nested_section(raw, "projects_registry", "generate")
    dg = _get_nested_section(raw, "dependency_graph", "generate")
    se = _get_nested_section(raw, "shared_environment", "generate")
    return GenerateConfig(
        workspace_file=WorkspaceFileConfig(
            output=_coalesce_str(
                wf.get("output"),
                defaults.workspace_file.output,
                "generate.workspace_file.output",
            )
        ),
        projects_registry=ProjectsRegistryConfig(
            output=_coalesce_str(
                pr.get("output"),
                defaults.projects_registry.output,
                "generate.projects_registry.output",
            ),
            description_job=_coalesce_str(
                pr.get("description_job"),
                defaults.projects_registry.description_job,
                "generate.projects_registry.description_job",
            ),
        ),
        dependency_graph=DependencyGraphConfig(
            output=_coalesce_str(
                dg.get("output"),
                defaults.dependency_graph.output,
                "generate.dependency_graph.output",
            )
        ),
        shared_environment=SharedEnvironmentConfig(
            output=_coalesce_str(
                se.get("output"),
                defaults.shared_environment.output,
                "generate.shared_environment.output",
            ),
            name=_coalesce_str(
                se.get("name"),
                defaults.shared_environment.name,
                "generate.shared_environment.name",
            ),
        ),
    )


def _parse_integrations_config(raw: Mapping[str, Any]) -> IntegrationsConfig:
    """Build the integration settings from the section ``integrations``."""
    mechanisms_raw = _get_nested_section(raw, "canonical_mechanisms", "integrations")
    refs_raw = raw.get("reference_implementations", ())
    if refs_raw is None:
        refs_raw = ()
    if not isinstance(refs_raw, (list, tuple)):
        raise ManifestValidationError(
            "Section 'integrations.reference_implementations' must be a sequence."
        )
    mechanisms: dict[str, CanonicalMechanism] = {}
    for name, value in mechanisms_raw.items():
        value_map = _to_mapping(value, f"integrations.canonical_mechanisms.{name}")
        _ensure_known_keys(
            value_map,
            {"type", "mechanism", "edge_kind"},
            f"integrations.canonical_mechanisms.{name}",
        )
        edge_kind = _coalesce_str(
            value_map.get("edge_kind"),
            "",
            f"integrations.canonical_mechanisms.{name}.edge_kind",
        )
        mechanism = _coalesce_str(
            value_map.get("mechanism"),
            "",
            f"integrations.canonical_mechanisms.{name}.mechanism",
        )
        try:
            parsed_mechanism = DependencyMechanism(mechanism)
        except ValueError as exc:
            known = ", ".join(mechanism.value for mechanism in DependencyMechanism)
            raise ManifestValidationError(
                f"Field 'integrations.canonical_mechanisms.{name}.mechanism' "
                f"must be one of: {known}."
            ) from exc
        if edge_kind:
            try:
                parsed_kind = DependencyKind(edge_kind)
            except ValueError as exc:
                known = ", ".join(kind.value for kind in DependencyKind)
                raise ManifestValidationError(
                    f"Field 'integrations.canonical_mechanisms.{name}.edge_kind' "
                    f"must be one of: {known}."
                ) from exc
            try:
                validate_kind_mechanism(parsed_kind, parsed_mechanism)
            except ValueError as exc:
                raise ManifestValidationError(
                    f"Integration '{name}' has an invalid edge_kind and mechanism: {exc}"
                ) from exc
        mechanisms[name] = CanonicalMechanism(
            type=_coalesce_str(
                value_map.get("type"),
                "",
                f"integrations.canonical_mechanisms.{name}.type",
            ),
            mechanism=mechanism,
            edge_kind=edge_kind,
        )
    refs = []
    for index, item in enumerate(refs_raw):
        item_map = _to_mapping(item, f"integrations.reference_implementations[{index}]")
        _ensure_known_keys(
            item_map,
            {"module", "description"},
            f"integrations.reference_implementations[{index}]",
        )
        refs.append(
            ReferenceImplementation(
                module=_coalesce_str(
                    item_map.get("module"),
                    "",
                    f"integrations.reference_implementations[{index}].module",
                ),
                description=_coalesce_str(
                    item_map.get("description"),
                    "",
                    f"integrations.reference_implementations[{index}].description",
                ),
            )
        )
    return IntegrationsConfig(
        canonical_mechanisms=mechanisms,
        reference_implementations=tuple(refs),
    )


def _parse_dependencies_config(raw: Mapping[str, Any]) -> DependenciesConfig:
    """Build the dependency settings from the section ``dependencies``."""
    edges_raw = raw.get("manual_edges", ())
    if edges_raw is None:
        edges_raw = ()
    if not isinstance(edges_raw, (list, tuple)):
        raise ManifestValidationError("Section 'dependencies.manual_edges' must be a sequence.")
    edges = []
    for index, item in enumerate(edges_raw):
        item_map = _to_mapping(item, f"dependencies.manual_edges[{index}]")
        _ensure_known_keys(
            item_map,
            {
                "dependent",
                "dependency",
                "kind",
                "mechanism",
                "source_declaration",
                "version_policy",
                "optional",
                "integration_path",
                "detail",
            },
            f"dependencies.manual_edges[{index}]",
        )
        mechanism = _coalesce_str(
            item_map.get("mechanism"),
            "",
            f"dependencies.manual_edges[{index}].mechanism",
        )
        try:
            DependencyMechanism(mechanism)
        except ValueError as exc:
            known = ", ".join(item.value for item in DependencyMechanism)
            raise ManifestValidationError(
                f"Field 'dependencies.manual_edges[{index}].mechanism' " f"must be one of: {known}."
            ) from exc
        default_kind = {
            "git_submodule": "content/submodule",
            "workspace_discovery": "workspace/containment",
            "workspace_manifest": "workspace/containment",
        }.get(mechanism, "runtime/package")
        default_version_policy = {
            "git_submodule": "pinned_commit",
            "editable_pip": "workspace_checkout",
            "conda": "environment_specifier",
            "workspace_discovery": "workspace_checkout",
            "workspace_manifest": "workspace_checkout",
        }.get(mechanism, "explicit_manifest_policy")
        kind = _coalesce_str(
            item_map.get("kind"),
            default_kind,
            f"dependencies.manual_edges[{index}].kind",
        )
        try:
            parsed_kind = DependencyKind(kind)
        except ValueError as exc:
            known = ", ".join(item.value for item in DependencyKind)
            raise ManifestValidationError(
                f"Field 'dependencies.manual_edges[{index}].kind' " f"must be one of: {known}."
            ) from exc
        try:
            validate_kind_mechanism(parsed_kind, DependencyMechanism(mechanism))
        except ValueError as exc:
            raise ManifestValidationError(
                f"Manual edge {index} has an incompatible kind and mechanism: {exc}"
            ) from exc
        source_declaration = _coalesce_str(
            item_map.get("source_declaration"),
            f"stelion.yml:dependencies.manual_edges[{index}]",
            f"dependencies.manual_edges[{index}].source_declaration",
        )
        version_policy = _coalesce_str(
            item_map.get("version_policy"),
            default_version_policy,
            f"dependencies.manual_edges[{index}].version_policy",
        )
        if not source_declaration or not version_policy:
            raise ManifestValidationError(
                f"Manual edge {index} requires non-empty source_declaration "
                "and version_policy fields."
            )
        edges.append(
            ManualEdge(
                dependent=_coalesce_str(
                    item_map.get("dependent"),
                    "",
                    f"dependencies.manual_edges[{index}].dependent",
                ),
                dependency=_coalesce_str(
                    item_map.get("dependency"),
                    "",
                    f"dependencies.manual_edges[{index}].dependency",
                ),
                kind=kind,
                mechanism=mechanism,
                source_declaration=source_declaration,
                version_policy=version_policy,
                optional=_coalesce_bool(
                    item_map.get("optional"),
                    False,
                    f"dependencies.manual_edges[{index}].optional",
                ),
                integration_path=_coalesce_str(
                    item_map.get("integration_path", item_map.get("detail")),
                    "",
                    f"dependencies.manual_edges[{index}].integration_path",
                ),
            )
        )

    legacy_extra = _coalesce_tuple(raw.get("extra_scan_dirs"), (), "dependencies.extra_scan_dirs")
    return DependenciesConfig(
        manual_edges=tuple(edges),
        scan_paths=_coalesce_tuple(raw.get("scan_paths"), legacy_extra, "dependencies.scan_paths"),
        superproject_paths=_coalesce_tuple(
            raw.get("superproject_paths"),
            legacy_extra,
            "dependencies.superproject_paths",
        ),
    )


def _parse_provider_order(value: Any) -> tuple[str, ...]:
    """Return the order of ``discovery.providers``: known providers, each once, no fallback."""
    if value is None:
        return PROVIDERS
    order = _to_str_tuple(value, "discovery.providers")
    unknown = ", ".join(name for name in order if name not in PROVIDERS)
    if unknown:
        known = ", ".join(PROVIDERS)
        raise ManifestValidationError(
            f"Field 'discovery.providers' names unknown provider(s): {unknown};"
            f" the providers are {known}, and {FALLBACK} reads the rest."
        )
    if len(set(order)) != len(order):
        raise ManifestValidationError("Field 'discovery.providers' names a provider twice.")
    return order


def _parse_member_providers(value: Any) -> dict[str, str]:
    """Return ``discovery.member_providers``: member folder names mapped to known providers."""
    chosen = _coalesce_str_map(value, {}, "discovery.member_providers")
    unknown = ", ".join(sorted({name for name in chosen.values() if name not in ALL_PROVIDERS}))
    if unknown:
        known = ", ".join(ALL_PROVIDERS)
        raise ManifestValidationError(
            f"Field 'discovery.member_providers' names unknown provider(s): {unknown};"
            f" the providers are {known}."
        )
    return chosen


_JOB_KEYS = {"description", "command", "members", "exit_codes", "log"}
_MEMBER_KEYS = {"names", "pattern", "git_only", "exclude"}


def _parse_jobs(raw: Mapping[str, Any]) -> dict[str, JobDefinition]:
    """Build the jobs from the section ``jobs``, keyed by their names.

    Each job requires ``command``, a nonempty list of strings; ``description``, ``members``,
    ``exit_codes`` and ``log`` are optional. The fields of ``members`` are those of the filter
    options of the command line.
    """
    jobs: dict[str, JobDefinition] = {}
    for name, value in raw.items():
        if not isinstance(name, str) or not name.strip():
            raise ManifestValidationError("Section 'jobs' must be keyed by nonempty names.")
        label = f"jobs.{name}"
        job_raw = _to_mapping(value, label)
        _ensure_known_keys(job_raw, _JOB_KEYS, label)
        if "command" not in job_raw:
            raise ManifestValidationError(f"Section '{label}' is missing required field 'command'.")
        members_raw = _get_nested_section(job_raw, "members", label)
        _ensure_known_keys(members_raw, _MEMBER_KEYS, f"{label}.members")
        pattern = members_raw.get("pattern")
        if pattern is not None:
            if not isinstance(pattern, str):
                raise ManifestValidationError(f"Field '{label}.members.pattern' must be a string.")
            try:
                re.compile(pattern)
            except re.error as exc:
                raise ManifestValidationError(
                    f"Field '{label}.members.pattern' is not a regular expression: {exc}."
                ) from exc
        try:
            jobs[name] = JobDefinition(
                name=name,
                command=_to_str_tuple(job_raw["command"], f"{label}.command"),
                description=_coalesce_str(job_raw.get("description"), "", f"{label}.description"),
                members=ProjectFilter(
                    names=_to_str_tuple(members_raw.get("names"), f"{label}.members.names"),
                    pattern=pattern,
                    git_only=_coalesce_bool(
                        members_raw.get("git_only"), False, f"{label}.members.git_only"
                    ),
                    exclude=_to_str_tuple(members_raw.get("exclude"), f"{label}.members.exclude"),
                ),
                exit_codes=_to_exit_codes(job_raw.get("exit_codes"), f"{label}.exit_codes"),
                log=_coalesce_optional_str(job_raw.get("log"), f"{label}.log"),
            )
        except ValueError as exc:
            raise ManifestValidationError(f"Section '{label}': {exc}") from exc
    return jobs


def _to_exit_codes(value: Any, label: str) -> frozenset[int]:
    """Return the exit statuses of a job, ``{0}`` when absent; reject a value that is not a
    nonempty list of distinct integers."""
    if value is None:
        return DEFAULT_EXIT_CODES
    if (
        not isinstance(value, list)
        or not value
        or any(isinstance(code, bool) or not isinstance(code, int) for code in value)
    ):
        raise ManifestValidationError(f"Field '{label}' must be a nonempty list of integers.")
    if len(set(value)) != len(value):
        raise ManifestValidationError(f"Field '{label}' repeats an exit status.")
    return frozenset(value)


def _coalesce_optional_str(value: Any, label: str) -> str | None:
    """Return *value* as a string, or None when absent; reject any other type."""
    if value is None:
        return None
    if not isinstance(value, str):
        raise ManifestValidationError(f"Field '{label}' must be a string.")
    return value


def _get_section(raw: Mapping[str, Any], name: str, required: bool = False) -> Mapping[str, Any]:
    """Return the section *name* of a raw manifest, empty if absent unless *required*."""
    if name not in raw:
        if required:
            raise ManifestValidationError(f"Manifest is missing required section '{name}'.")
        return {}
    return _to_mapping(raw[name], name)


def _get_nested_section(raw: Mapping[str, Any], key: str, section: str) -> Mapping[str, Any]:
    """Return the mapping under *key* of the section *section*, or an empty mapping."""
    value = raw.get(key, {})
    return _to_mapping(value, f"{section}.{key}")


def _ensure_known_keys(raw: Mapping[str, Any], allowed: set[str], section: str) -> None:
    """Reject a section that holds a key outside *allowed*."""
    unknown = set(raw) - allowed
    if unknown:
        listed = ", ".join(sorted(unknown))
        raise ManifestValidationError(f"Unknown key(s) in section '{section}': {listed}.")


def _to_mapping(value: Any, label: str) -> Mapping[str, Any]:
    """Return *value* as a mapping, ``None`` giving an empty mapping; reject any other type."""
    if value is None:
        return {}
    if not isinstance(value, Mapping):
        raise ManifestValidationError(f"Section '{label}' must be a mapping.")
    return value


def _to_str_tuple(value: Any, label: str) -> tuple[str, ...]:
    """Return *value* as a tuple of strings, ``None`` giving an empty tuple."""
    if value is None:
        return ()
    if not isinstance(value, (list, tuple)):
        raise ManifestValidationError(f"Section '{label}' must be a sequence of strings.")
    result = tuple(value)
    if not all(isinstance(item, str) for item in result):
        raise ManifestValidationError(f"Section '{label}' must contain only strings.")
    return result


def _to_str_map(value: Any, label: str) -> dict[str, str]:
    """Return *value* as a mapping of strings to strings; reject any other key or value."""
    mapping = _to_mapping(value, label)
    result: dict[str, str] = {}
    for key, item in mapping.items():
        if not isinstance(key, str) or not isinstance(item, str):
            raise ManifestValidationError(f"Section '{label}' must map strings to strings.")
        result[key] = item
    return result


def _coalesce_tuple(value: Any, default: tuple[str, ...], label: str) -> tuple[str, ...]:
    """Return *value* as a tuple of strings, or *default* if *value* is ``None``."""
    if value is None:
        return default
    return _to_str_tuple(value, label)


def _coalesce_delimiters(
    value: Any,
    default: tuple[str, str],
    label: str,
) -> tuple[str, str]:
    """Return *value* as a pair of delimiters, or *default* if *value* is ``None``."""
    delimiters = _coalesce_tuple(value, default, label)
    if len(delimiters) != 2:
        raise ManifestValidationError(f"Section '{label}' must contain exactly two strings.")
    return delimiters[0], delimiters[1]


def _coalesce_bool(value: Any, default: bool, label: str) -> bool:
    """Return *value* as a boolean, or *default* if *value* is ``None``."""
    if value is None:
        return default
    if not isinstance(value, bool):
        raise ManifestValidationError(f"Field '{label}' must be a boolean.")
    return value


def _coalesce_str(value: Any, default: str, label: str) -> str:
    """Return *value* as a string, or *default* if *value* is ``None``."""
    if value is None:
        return default
    if not isinstance(value, str):
        raise ManifestValidationError(f"Field '{label}' must be a string.")
    return value


def _coalesce_mapping(value: Any, default: Mapping[str, Any], label: str) -> dict[str, Any]:
    """Return a copy of *value* as a mapping, or of *default* if *value* is ``None``."""
    if value is None:
        return dict(default)
    return dict(_to_mapping(value, label))


def _coalesce_str_map(value: Any, default: Mapping[str, str], label: str) -> dict[str, str]:
    """Return *value* as a mapping of strings, or a copy of *default* if *value* is ``None``."""
    if value is None:
        return dict(default)
    return _to_str_map(value, label)
