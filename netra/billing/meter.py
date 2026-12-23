"""Stripe Meters usage recorder with Postgres persistence and JSONL audit log."""

from __future__ import annotations

import json
import os
import time
from typing import Any

from netra.paths import ledger_file

try:
    import stripe  # type: ignore[import-untyped]
except Exception:  # pragma: no cover
    stripe = None  # type: ignore[assignment]

try:
    import psycopg  # type: ignore[import-untyped]
except Exception:  # pragma: no cover
    psycopg = None  # type: ignore[assignment]


def _write_postgres(row: dict[str, Any]) -> bool:
    dsn = os.environ.get("DATABASE_URL")
    if not dsn or psycopg is None:
        return False
    try:
        with psycopg.connect(dsn, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    CREATE TABLE IF NOT EXISTS api_usage (
                        id BIGSERIAL PRIMARY KEY,
                        api_key_id TEXT NOT NULL,
                        endpoint TEXT NOT NULL,
                        cost_cents INTEGER NOT NULL,
                        stripe_event_id TEXT,
                        created_at DOUBLE PRECISION NOT NULL
                    )
                    """
                )
                cur.execute(
                    """
                    INSERT INTO api_usage (api_key_id, endpoint, cost_cents, stripe_event_id, created_at)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (
                        row["api_key_id"],
                        row["endpoint"],
                        row["cost_cents"],
                        row.get("stripe_event_id"),
                        row["timestamp"],
                    ),
                )
        return True
    except Exception:
        return False


def record_usage(
    api_key_id: str,
    endpoint: str,
    cost_cents: int,
    *,
    stripe_customer_id: str | None = None,
) -> dict[str, Any]:
    """Emit a Stripe Meter event (when configured) and record usage locally + in Postgres."""
    stripe_event_id: str | None = None
    api_key = os.environ.get("STRIPE_API_KEY")
    event_name = os.environ.get("STRIPE_METER_EVENT", "netra_api_usage")
    customer = stripe_customer_id or os.environ.get("STRIPE_DEFAULT_CUSTOMER_ID")

    if stripe is not None and api_key and customer:
        stripe.api_key = api_key
        try:
            event = stripe.billing.MeterEvent.create(
                event_name=event_name,
                payload={
                    "stripe_customer_id": customer,
                    "value": str(max(1, int(cost_cents))),
                },
            )
            stripe_event_id = getattr(event, "identifier", None)
        except Exception:
            stripe_event_id = None

    row = {
        "api_key_id": api_key_id,
        "endpoint": endpoint,
        "cost_cents": int(cost_cents),
        "stripe_event_id": stripe_event_id,
        "timestamp": time.time(),
    }
    row["postgres_recorded"] = _write_postgres(row)

    ledger = ledger_file()
    with ledger.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row) + "\n")
    return row


def summarize_usage(api_key_id: str | None = None) -> dict[str, Any]:
    """Aggregate usage events from the JSONL ledger."""
    ledger = ledger_file()
    total_events = 0
    total_cents = 0
    by_endpoint: dict[str, int] = {}
    if ledger.is_file():
        for line in ledger.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if api_key_id and row.get("api_key_id") != api_key_id:
                continue
            total_events += 1
            cost = int(row.get("cost_cents", 0))
            total_cents += cost
            ep = str(row.get("endpoint", "unknown"))
            by_endpoint[ep] = by_endpoint.get(ep, 0) + cost
    return {
        "api_key_id": api_key_id,
        "total_events": total_events,
        "total_cents": total_cents,
        "by_endpoint": by_endpoint,
    }
