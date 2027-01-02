"""Pure composition of workspace-manifest defaults and consumer overlays."""

from __future__ import annotations

from copy import deepcopy
from typing import Mapping

from ..exceptions import ManifestValidationError


def merge_manifest_mappings(
    base: Mapping[str, object],
    overlay: Mapping[str, object],
) -> dict[str, object]:
    """Merge a consumer overlay into a canonical manifest mapping.

    Nonempty nested mappings merge recursively. An empty mapping explicitly
    clears a default mapping. Every scalar and sequence replaces its default.
    Neither input is mutated.

    Parameters
    ----------
    base : Mapping[str, object]
        Canonical manifest values owned by Stelion.
    overlay : Mapping[str, object]
        Consumer-specific values that differ from the canonical defaults.

    Returns
    -------
    dict[str, object]
        Independent mapping containing the composed manifest values.
    """
    _validate_overlay(overlay, ())
    return _merge_manifest_mappings(base, overlay)


def _validate_overlay(value: object, path: tuple[str, ...]) -> None:
    """Reject nulls throughout the overlay, including new mappings and sequence entries."""
    if value is None:
        raise ManifestValidationError(f"Manifest overlay value cannot be null: {'.'.join(path)}")
    if isinstance(value, Mapping):
        for key, child in value.items():
            _validate_overlay(child, (*path, str(key)))
    elif isinstance(value, (list, tuple)):
        for index, child in enumerate(value):
            _validate_overlay(child, (*path, str(index)))


def _merge_manifest_mappings(
    base: Mapping[str, object],
    overlay: Mapping[str, object],
) -> dict[str, object]:
    """Merge a validated overlay, replacing sequences and clearing empty mappings."""
    merged = deepcopy(dict(base))
    for key, overlay_value in overlay.items():
        base_value = merged.get(key)
        if isinstance(base_value, Mapping) and isinstance(overlay_value, Mapping) and overlay_value:
            merged[key] = _merge_manifest_mappings(base_value, overlay_value)
        else:
            merged[key] = deepcopy(overlay_value)
    return merged
