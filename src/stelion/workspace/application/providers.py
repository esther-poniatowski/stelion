"""Selection of the provider that reads each member of a workspace."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from typing import Mapping

from ..domain.manifest import DiscoveryConfig
from ..domain.project import ProjectMetadata
from .protocols import MemberProvider


class ProviderSelector:
    """Read each member through one provider, chosen by the discovery settings of the manifest.

    A member named under ``member_providers`` goes to the provider named there. Any other member
    goes to the first provider of ``providers`` that recognizes it, and else to the fallback.

    Parameters
    ----------
    providers : Mapping[str, MemberProvider]
        Every available provider, by name.
    fallback : MemberProvider
        Provider of a member that no provider of the order recognizes.
    config : DiscoveryConfig
        Discovery settings of the manifest, whose provider names the codec has checked.
    """

    def __init__(
        self,
        providers: Mapping[str, MemberProvider],
        fallback: MemberProvider,
        config: DiscoveryConfig,
    ) -> None:
        available = {**providers, fallback.name: fallback}
        unknown = sorted(
            (set(config.providers) | set(config.member_providers.values())) - set(available)
        )
        if unknown:
            raise ValueError(f"Unknown provider(s): {', '.join(unknown)}.")
        self._order = tuple(providers[name] for name in config.providers if name in providers)
        self._fallback = fallback
        self._chosen = {member: available[name] for member, name in config.member_providers.items()}

    def recognizes(self, project_dir: Path) -> bool:
        """Return whether a provider of the order recognizes the folder."""
        return any(provider.recognizes(project_dir) for provider in self._order)

    def provider_for(self, project_dir: Path) -> MemberProvider:
        """Return the provider that reads the member in *project_dir*."""
        chosen = self._chosen.get(project_dir.name)
        if chosen is not None:
            return chosen
        for provider in self._order:
            if provider.recognizes(project_dir):
                return provider
        return self._fallback

    def extract(self, project_dir: Path) -> ProjectMetadata:
        """Return the metadata of the member, as its provider reads it."""
        provider = self.provider_for(project_dir)
        return replace(provider.read(project_dir), provider=provider.name)
