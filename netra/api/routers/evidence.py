"""Evidence CID, pinning, retrieval, and epoch anchor endpoints."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel

from netra.api.dependencies import get_graph
from netra.graph.client import GraphClient
from netra.rustlib import rust_core
from netra.storage.ipfs import StorageError, cid_for_bytes, fetch, pin_bytes

router = APIRouter(prefix="/evidence", tags=["evidence"])


class EvidencePayload(BaseModel):
    text: str
    name: str = "netra-evidence.txt"


@router.post("/cid")
def compute_cid(payload: EvidencePayload) -> dict[str, str]:
    raw = payload.text.encode("utf-8")
    core = rust_core()
    return {
        "cid": core.recompute_cid(raw),
        "sha256": core.sha256(raw).hex(),
    }


@router.post("/pin")
def pin_evidence(payload: EvidencePayload) -> dict[str, str]:
    raw = payload.text.encode("utf-8")
    try:
        cid = pin_bytes(raw, name=payload.name)
    except StorageError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return {
        "cid": cid,
        "sha256": rust_core().sha256(raw).hex(),
        "gateway_url": f"https://ipfs.io/ipfs/{cid}",
    }


@router.get("/epoch/{epoch}")
def get_epoch(epoch: int, graph: GraphClient = Depends(get_graph)) -> dict[str, Any]:
    record = graph.get_epoch(epoch)
    if not record:
        raise HTTPException(status_code=404, detail=f"Epoch {epoch} not found")
    return record


@router.get("/{cid}")
def get_evidence_bytes(cid: str) -> Response:
    try:
        data = fetch(cid)
    except StorageError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    computed = cid_for_bytes(data)
    if computed != cid:
        raise HTTPException(status_code=502, detail=f"CID integrity check failed: {computed} != {cid}")
    return Response(content=data, media_type="text/plain; charset=utf-8", headers={"X-Netra-CID": computed})
