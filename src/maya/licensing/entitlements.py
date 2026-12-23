"""Maya AI license entitlement checks.

This is a reconstructed entitlement adapter, not the original compiled
Maya entitlement implementation.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import FrozenSet

from .activation import LicenseResult


BASIC_FEATURES: FrozenSet[str] = frozenset({
    "standard",
})

PRO_FEATURES: FrozenSet[str] = frozenset({
    "standard",
    "advanced_agents",
    "premium_tools",
})


@dataclass(frozen=True)
class Entitlement:
    """Verified application access information."""

    valid: bool
    tier: str
    features: FrozenSet[str]
    reason: str

    def allows(self, feature: str) -> bool:
        """Return whether a feature is available."""
        return self.valid and feature in self.features


def resolve_entitlement(result: LicenseResult) -> Entitlement:
    """Convert a verified server result into application permissions.

    Only an explicitly valid Basic or Pro result grants access.
    Unknown tiers and invalid responses fail closed.
    """

    if not isinstance(result, LicenseResult):
        return Entitlement(
            valid=False,
            tier="none",
            features=frozenset(),
            reason="invalid_result",
        )

    if result.valid is not True:
        return Entitlement(
            valid=False,
            tier="none",
            features=frozenset(),
            reason=result.reason or "license_invalid",
        )

    tier = result.tier

    if not isinstance(tier, str):
        return Entitlement(
            valid=False,
            tier="none",
            features=frozenset(),
            reason="missing_tier",
        )

    normalized_tier = tier.strip().lower()

    if normalized_tier == "basic":
        return Entitlement(
            valid=True,
            tier="basic",
            features=BASIC_FEATURES,
            reason="valid",
        )

    if normalized_tier == "pro":
        return Entitlement(
            valid=True,
            tier="pro",
            features=PRO_FEATURES,
            reason="valid",
        )

    return Entitlement(
        valid=False,
        tier="none",
        features=frozenset(),
        reason="unknown_tier",
    )