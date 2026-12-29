"""Names of the providers that read the members of a workspace.

A provider reads one packaging: its metadata file, the fields it states, and the editor extensions
that its members need. Each provider recognizes its own files, so the manifest states only the order
in which providers are tried and the exceptions for chosen members.
"""

from __future__ import annotations

PROVIDERS = ("python", "tex", "node")
"""Providers in their default order: the first that recognizes a member reads it."""

FALLBACK = "readme"
"""Provider that reads a member that no other provider recognizes, from its README only."""

ALL_PROVIDERS = PROVIDERS + (FALLBACK,)
"""Every provider that a manifest may name."""
