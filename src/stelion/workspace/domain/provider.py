"""Names of the providers that read the members of a workspace.

A provider reads one packaging: its metadata file, the fields it states, and the editor extensions
that its members need. Each provider recognizes its own files, so the manifest states only the order
in which providers are tried and the exceptions for chosen members. No provider reads a description:
the registry takes it from the job that ``generate.projects_registry.description_job`` names.
"""

from __future__ import annotations

PROVIDERS = ("python", "tex", "node")
"""Providers in their default order: the first that recognizes a member reads it."""

FALLBACK = "none"
"""Provider of a member that no other provider recognizes: it reads no metadata file."""

ALL_PROVIDERS = PROVIDERS + (FALLBACK,)
"""Every provider that a manifest may name."""
