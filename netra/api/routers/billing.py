"""Billing tiers and Stripe Meters usage endpoints."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field

from netra.billing.meter import record_usage, summarize_usage
from netra.billing.tiers import TIERS, check_quota

router = APIRouter(prefix="/billing", tags=["billing"])


class MeterEventRequest(BaseModel):
    endpoint: str
    cost_cents: int = Field(ge=1, le=100_000)
    stripe_customer_id: str | None = None


@router.get("/tiers")
def list_tiers() -> dict[str, Any]:
    return {"tiers": [tier.to_dict() for tier in TIERS.values()]}


@router.get("/usage")
def get_usage(api_key_id: str | None = Query(default=None)) -> dict[str, Any]:
    return summarize_usage(api_key_id=api_key_id)


@router.post("/meter")
def meter_event(
    payload: MeterEventRequest,
    quota: dict[str, Any] = Depends(check_quota),
) -> dict[str, Any]:
    row = record_usage(
        quota["api_key_id"],
        payload.endpoint,
        payload.cost_cents,
        stripe_customer_id=payload.stripe_customer_id,
    )
    return {"recorded": row, "quota": quota}
