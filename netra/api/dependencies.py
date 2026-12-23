"""Shared FastAPI dependencies."""

from __future__ import annotations

from netra.agents.verifier import VerifierAgent
from netra.billing.tiers import check_quota
from netra.graph.client import GraphClient, get_graph_client


def get_graph() -> GraphClient:
    return get_graph_client()


def get_verifier() -> VerifierAgent:
    return VerifierAgent(get_graph_client())


__all__ = ["check_quota", "get_graph", "get_verifier"]
