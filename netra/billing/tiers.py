"""Subscription tiers and FastAPI quota dependency."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from fastapi import Header, HTTPException


@dataclass(frozen=True)
class Tier:
    id: str
    name: str
    monthly_price_usd: int
    monthly_requests: int
    verifications_included: int
    overage_cents_per_1k: int
    features: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["features"] = list(self.features)
        return data


TIERS: dict[str, Tier] = {
    "open": Tier(
        id="open",
        name="Open",
        monthly_price_usd=0,
        monthly_requests=1_000,
        verifications_included=250,
        overage_cents_per_1k=0,
        features=("Public incident explorer", "CID recomputation", "1,000 API calls/mo"),
    ),
    "pro": Tier(
        id="pro",
        name="Pro",
        monthly_price_usd=49,
        monthly_requests=50_000,
        verifications_included=10_000,
        overage_cents_per_1k=150,
        features=("FastRP+KNN similarity API", "MCP server access", "Webhook alerts"),
    ),
    "team": Tier(
        id="team",
        name="Team",
        monthly_price_usd=199,
        monthly_requests=250_000,
        verifications_included=75_000,
        overage_cents_per_1k=100,
        features=("Shared evidence workspace", "Arweave permanent pinning", "Priority support"),
    ),
    "enterprise": Tier(
        id="enterprise",
        name="Enterprise",
        monthly_price_usd=999,
        monthly_requests=2_500_000,
        verifications_included=1_000_000,
        overage_cents_per_1k=60,
        features=("Dedicated Neo4j GDS cluster", "Custom EpochAnchor contract", "SLA & audit exports"),
    ),
}

# In-memory request counters keyed by API key for single-process enforcement.
_USAGE_COUNTS: dict[str, int] = {}


def resolve_tier(api_key: str | None) -> Tier:
    if not api_key:
        return TIERS["open"]
    prefix = api_key.split("_", 1)[0].lower()
    return TIERS.get(prefix, TIERS["pro"])


def check_quota(x_api_key: str | None = Header(default=None, alias="X-API-Key")) -> dict[str, Any]:
    """FastAPI dependency enforcing monthly request quotas per API key tier."""
    tier = resolve_tier(x_api_key)
    key_id = x_api_key or "anonymous"
    used = _USAGE_COUNTS.get(key_id, 0) + 1
    if used > tier.monthly_requests:
        raise HTTPException(
            status_code=429,
            detail=f"Quota exceeded for tier '{tier.id}' ({tier.monthly_requests}/mo).",
        )
    _USAGE_COUNTS[key_id] = used
    return {
        "api_key_id": key_id,
        "tier": tier.id,
        "used": used,
        "limit": tier.monthly_requests,
    }
