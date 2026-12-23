"""Arweave permanent evidence storage client (Irys/Bundlr + gateway)."""

from __future__ import annotations

import os

import httpx

from netra.storage.ipfs import StorageError


def store_permanent(
    data: bytes,
    *,
    content_type: str = "application/octet-stream",
    tags: list[dict[str, str]] | None = None,
) -> str:
    """Upload raw bytes to Arweave via an Irys/Bundlr or Arweave HTTP endpoint.

    Requires `ARWEAVE_UPLOAD_URL` (defaults to `https://node2.irys.xyz/tx/arweave`)
    and `ARWEAVE_AUTH_TOKEN` (signed bundle bearer token or gateway API key).
    """
    upload_url = os.environ.get("ARWEAVE_UPLOAD_URL", "https://node2.irys.xyz/tx/arweave")
    token = os.environ.get("ARWEAVE_AUTH_TOKEN")
    headers = {"Content-Type": content_type}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if tags:
        for i, tag in enumerate(tags):
            headers[f"X-Tag-{i}-Name"] = tag["name"]
            headers[f"X-Tag-{i}-Value"] = tag["value"]

    try:
        with httpx.Client(timeout=60.0) as client:
            resp = client.post(upload_url, content=data, headers=headers)
            resp.raise_for_status()
            payload = resp.json()
    except httpx.HTTPError as exc:
        raise StorageError(f"Arweave upload failed: {exc}") from exc

    tx_id = payload.get("id") or payload.get("tx_id")
    if not tx_id:
        raise StorageError(f"Arweave endpoint did not return a transaction id: {payload}")
    return str(tx_id)


def fetch(tx_id: str) -> bytes:
    """Fetch permanently anchored evidence bytes from an Arweave gateway."""
    if not tx_id or "/" in tx_id or ".." in tx_id:
        raise StorageError(f"invalid Arweave transaction id: {tx_id!r}")
    gateway = os.environ.get("ARWEAVE_GATEWAY_URL", "https://arweave.net")
    url = f"{gateway.rstrip('/')}/{tx_id}"
    try:
        with httpx.Client(timeout=60.0, follow_redirects=True) as client:
            resp = client.get(url)
            resp.raise_for_status()
            return resp.content
    except httpx.HTTPError as exc:
        raise StorageError(f"Arweave fetch failed for {tx_id}: {exc}") from exc
