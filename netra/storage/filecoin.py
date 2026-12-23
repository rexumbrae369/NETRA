"""Filecoin warm-storage deal client (Lotus JSON-RPC or Estuary HTTP API)."""

from __future__ import annotations

import os

import httpx

from netra.storage.ipfs import StorageError


def make_deal(cid: str, duration: int = 518400) -> str:
    """Propose a Filecoin storage deal for an existing IPFS CID.

    `duration` is expressed in Filecoin epochs (~30s each; 518400 ≈ 180 days).
    Uses Estuary (`ESTUARY_API_URL` + `ESTUARY_TOKEN`) when configured, otherwise
    calls a Lotus JSON-RPC node (`LOTUS_API_URL` + optional `LOTUS_TOKEN`).
    """
    estuary_url = os.environ.get("ESTUARY_API_URL")
    estuary_token = os.environ.get("ESTUARY_TOKEN")
    if estuary_url and estuary_token:
        endpoint = f"{estuary_url.rstrip('/')}/content/add-car"
        headers = {"Authorization": f"Bearer {estuary_token}"}
        body = {"root": cid, "duration": duration}
        try:
            with httpx.Client(timeout=60.0) as client:
                resp = client.post(endpoint, json=body, headers=headers)
                resp.raise_for_status()
                payload = resp.json()
        except httpx.HTTPError as exc:
            raise StorageError(f"Estuary deal proposal failed: {exc}") from exc
        deal_id = payload.get("deal_id") or payload.get("estuaryId") or payload.get("id")
        if deal_id is None:
            raise StorageError(f"Estuary response missing deal id: {payload}")
        return str(deal_id)

    lotus_url = os.environ.get("LOTUS_API_URL", "http://127.0.0.1:1234/rpc/v0")
    lotus_token = os.environ.get("LOTUS_TOKEN")
    miner = os.environ.get("FILECOIN_MINER", "")
    headers = {"Content-Type": "application/json"}
    if lotus_token:
        headers["Authorization"] = f"Bearer {lotus_token}"

    rpc_payload = {
        "jsonrpc": "2.0",
        "method": "Filecoin.ClientStartDeal",
        "params": [
            {
                "Data": {"TransferType": "graphsync", "Root": {"/": cid}},
                "Miner": miner,
                "EpochPrice": "0",
                "MinBlocksDuration": duration,
            }
        ],
        "id": 1,
    }
    try:
        with httpx.Client(timeout=60.0) as client:
            resp = client.post(lotus_url, json=rpc_payload, headers=headers)
            resp.raise_for_status()
            payload = resp.json()
    except httpx.HTTPError as exc:
        raise StorageError(f"Lotus ClientStartDeal failed: {exc}") from exc

    if "error" in payload:
        raise StorageError(f"Lotus RPC error: {payload['error']}")
    result = payload.get("result")
    if isinstance(result, dict) and "/" in result:
        return str(result["/"])
    if not result:
        raise StorageError(f"Lotus RPC returned empty deal id: {payload}")
    return str(result)
