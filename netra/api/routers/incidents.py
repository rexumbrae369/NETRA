"""Incident listing, detail, similarity, and five-gate evidence-chain endpoints."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query

from netra.agents.verifier import VerifierAgent
from netra.api.dependencies import get_graph, get_verifier
from netra.billing.meter import record_usage
from netra.billing.tiers import check_quota
from netra.graph.client import GraphClient

router = APIRouter(prefix="/incidents", tags=["incidents"])


@router.get("")
def list_incidents(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    graph: GraphClient = Depends(get_graph),
    quota: dict[str, Any] = Depends(check_quota),
) -> dict[str, Any]:
    items, total = graph.list_incidents(page=page, limit=limit)
    record_usage(quota["api_key_id"], "/incidents", 1)
    return {
        "page": page,
        "limit": limit,
        "total": total,
        "backend": graph.backend,
        "items": items,
    }


@router.get("/graph/subgraph")
def get_subgraph(
    limit: int = Query(default=50, ge=1, le=200),
    graph: GraphClient = Depends(get_graph),
) -> dict[str, Any]:
    """Return Cytoscape-compatible nodes and edges for the `/explore` UI."""
    return graph.export_subgraph(limit=limit)


@router.get("/{incident_id}")
def get_incident(
    incident_id: str,
    graph: GraphClient = Depends(get_graph),
    quota: dict[str, Any] = Depends(check_quota),
) -> dict[str, Any]:
    incident = graph.get_incident(incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail=f"Incident '{incident_id}' not found")
    record_usage(quota["api_key_id"], f"/incidents/{incident_id}", 1)
    return incident


@router.get("/{incident_id}/evidence-chain")
def get_evidence_chain(
    incident_id: str,
    verifier: VerifierAgent = Depends(get_verifier),
    quota: dict[str, Any] = Depends(check_quota),
) -> dict[str, Any]:
    """Execute the five-gate Rust-backed verifier and return full provenance."""
    result = verifier.verify_incident(incident_id)
    if result.reason and "not found" in result.reason.lower():
        raise HTTPException(status_code=404, detail=result.reason)
    record_usage(quota["api_key_id"], f"/incidents/{incident_id}/evidence-chain", 2)
    return result.to_dict()


@router.get("/{incident_id}/similar")
def get_similar(
    incident_id: str,
    limit: int = Query(default=5, ge=1, le=20),
    graph: GraphClient = Depends(get_graph),
) -> dict[str, Any]:
    incident = graph.get_incident(incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail=f"Incident '{incident_id}' not found")
    return {"incident_id": incident_id, "items": graph.get_similar_incidents(incident_id, limit=limit)}
