"""Validate the versioned reports of pin and copy readers."""

import json
from pathlib import Path
from typing import Any

from ..domain.dependency import DependencyKind
from ..domain.pins import Pin, exact_commit
from ..domain.project import ProjectMetadata
from ..exceptions import WorkspaceError


def _records(output: str, field: str) -> list[dict[str, Any]]:
    """Require a complete versioned collection, including an explicit empty list."""
    report = json.loads(output)
    if not isinstance(report, dict):
        raise ValueError("Expected a versioned report.")
    version = report.get("version")
    if isinstance(version, bool) or not isinstance(version, int):
        raise ValueError("Expected a versioned report.")
    if version != 1:
        raise ValueError(f"Unknown report version: {version}")
    records = report.get(field)
    if not isinstance(records, list) or not all(isinstance(item, dict) for item in records):
        raise ValueError(f"Expected a collection of {field}.")
    return records


def _field(record: dict[str, Any], key: str) -> str:
    """Read a mandatory string without coercing a missing or malformed value."""
    value = record.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Expected a nonempty {key}.")
    return value


def _file(member: ProjectMetadata, record: dict[str, Any]) -> Path:
    """Keep declarations and copy findings within the selected consumer."""
    path = Path(_field(record, "file"))
    root = member.path.resolve()
    target = (root / path).resolve()
    if (
        path.is_absolute()
        or ".." in path.parts
        or target == root
        or not target.is_relative_to(root)
    ):
        raise ValueError(f"Invalid member-relative file: {path}")
    return path


def read_pins(output: str, member: ProjectMetadata, pin_type: str) -> list[Pin]:
    """Bind each owner declaration to the consumer and reader of the invocation."""
    pins = []
    for record in _records(output, "pins"):
        path = _file(member, record)
        if not (member.path / path).is_file():
            raise ValueError(f"Missing declaration file: {path}")
        kind = DependencyKind(_field(record, "kind"))
        if kind == DependencyKind.WORKSPACE_CONTAINMENT:
            raise ValueError("A pin cannot assert workspace membership.")
        pins.append(
            Pin(
                member=member,
                pin_type=pin_type,
                resource=_field(record, "resource"),
                dependency=_field(record, "dependency"),
                commit=exact_commit(_field(record, "commit")),
                file=path,
                locator=_field(record, "locator"),
                kind=kind,
            )
        )
    return pins


def read_copies(output: str, member: ProjectMetadata) -> list[str]:
    """Return file findings from the copy comparison, separately from pin divergence."""
    findings = []
    for record in _records(output, "copies"):
        path = _file(member, record)
        status = _field(record, "status")
        if status == "indeterminate":
            raise WorkspaceError(f"{member.name} {path}: copy comparison indeterminate")
        if status not in {"changed", "missing"}:
            raise ValueError(f"Unknown copy status: {status}")
        findings.append(f"{member.name} {path} {status}")
    return findings
