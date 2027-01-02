"""Validate the versioned reports of pin and copy readers."""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from ..domain.dependency import DependencyKind
from ..domain.pins import Pin, exact_commit
from ..domain.project import ProjectMetadata


def _unique_fields(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """Reject duplicate keys before a later value can conceal a conflicting observation."""
    fields = {}
    for key, value in pairs:
        if key in fields:
            raise ValueError(f"Duplicate report key: {key}")
        fields[key] = value
    return fields


def _records(output: str, field: str) -> list[dict[str, Any]]:
    """Require a complete versioned collection, including an explicit empty list."""
    report = json.loads(output, object_pairs_hook=_unique_fields)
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
    pins: dict[tuple[Path, str], Pin] = {}
    for record in _records(output, "pins"):
        path = _file(member, record)
        if not (member.path / path).is_file():
            raise ValueError(f"Missing declaration file: {path}")
        kind = DependencyKind(_field(record, "kind"))
        if kind == DependencyKind.WORKSPACE_CONTAINMENT:
            raise ValueError("A pin cannot assert workspace membership.")
        pin = Pin(
            member=member,
            pin_type=pin_type,
            resource=_field(record, "resource"),
            dependency=_field(record, "dependency"),
            commit=exact_commit(_field(record, "commit")),
            file=path,
            locator=_field(record, "locator"),
            kind=kind,
        )
        key = pin.declaration
        if key in pins:
            raise ValueError(f"Duplicate declaration: {pin.source_declaration}")
        pins[key] = pin
    return list(pins.values())


@dataclass(frozen=True)
class CopyReport:
    """Confirmed differences and paths for which the owner could not compare copies."""

    findings: tuple[str, ...]
    errors: tuple[str, ...]


def read_copies(output: str, member: ProjectMetadata) -> CopyReport:
    """Keep indeterminate paths separate from confirmed differences in a valid report."""
    findings = []
    errors = []
    for record in _records(output, "copies"):
        path = _file(member, record)
        status = _field(record, "status")
        if status == "indeterminate":
            errors.append(f"{member.name} {path}: copy comparison indeterminate")
        elif status in {"changed", "missing"}:
            findings.append(f"{member.name} {path} {status}")
        else:
            raise ValueError(f"Unknown copy status: {status}")
    return CopyReport(tuple(findings), tuple(errors))
