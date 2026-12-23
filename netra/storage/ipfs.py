"""IPFS content-addressed storage backend.

CID computation is delegated strictly to the Rust core (`netra-verify`) so
there is a single source of truth across Rust, Python, and WASM.
"""

from __future__ import annotations

import os
from pathlib import Path

import httpx

from netra.paths import ipfs_store
from netra.rustlib import rust_core


class StorageError(RuntimeError):
    """Raised when an evidence storage operation fails."""


def cid_for_bytes(data: bytes) -> str:
    """Compute canonical CIDv1 (raw, sha2-256, base32) using the Rust core."""
    return rust_core().recompute_cid(data)


def _local_path(cid: str) -> Path:
    if not cid or "/" in cid or "\\" in cid or ".." in cid:
        raise StorageError(f"invalid CID path component: {cid!r}")
    return ipfs_store() / cid


def pin_bytes(data: bytes, *, name: str = "netra-evidence") -> str:
    """Pin raw evidence bytes to Pinata, local Kubo, or the local IPFS store.

    Always returns the CIDv1 computed by the Rust verifier core.
    """
    cid = cid_for_bytes(data)

    # Always keep a content-addressed copy in the local store for offline verification.
    path = _local_path(cid)
    path.write_bytes(data)

    pinata_jwt = os.environ.get("PINATA_JWT")
    if pinata_jwt:
        url = os.environ.get("PINATA_API_URL", "https://api.pinata.cloud/pinning/pinFileToIPFS")
        headers = {"Authorization": f"Bearer {pinata_jwt}"}
        files = {"file": (name, data, "application/octet-stream")}
        data_form = {"pinataOptions": '{"cidVersion": 1}'}
        try:
            with httpx.Client(timeout=30.0) as client:
                resp = client.post(url, headers=headers, files=files, data=data_form)
                resp.raise_for_status()
                remote_cid = resp.json().get("IpfsHash")
                if remote_cid and remote_cid != cid:
                    raise StorageError(
                        f"Pinata returned CID {remote_cid}, expected Rust CID {cid}"
                    )
        except httpx.HTTPError as exc:
            raise StorageError(f"Pinata pin failed: {exc}") from exc
        return cid

    kubo_api = os.environ.get("IPFS_API_URL")
    if kubo_api:
        endpoint = f"{kubo_api.rstrip('/')}/api/v0/add"
        params = {"cid-version": "1", "raw-leaves": "true", "pin": "true"}
        files = {"file": (name, data, "application/octet-stream")}
        try:
            with httpx.Client(timeout=30.0) as client:
                resp = client.post(endpoint, params=params, files=files)
                resp.raise_for_status()
                remote_cid = resp.json().get("Hash")
                if remote_cid and remote_cid != cid:
                    raise StorageError(
                        f"Kubo returned CID {remote_cid}, expected Rust CID {cid}"
                    )
        except httpx.HTTPError as exc:
            raise StorageError(f"Kubo add failed: {exc}") from exc

    return cid


def fetch(cid: str) -> bytes:
    """Fetch evidence bytes by CID from local store, Kubo API, or configured gateway."""
    path = _local_path(cid)
    if path.is_file():
        return path.read_bytes()

    kubo_api = os.environ.get("IPFS_API_URL")
    if kubo_api:
        endpoint = f"{kubo_api.rstrip('/')}/api/v0/cat"
        try:
            with httpx.Client(timeout=30.0) as client:
                resp = client.post(endpoint, params={"arg": cid})
                resp.raise_for_status()
                return resp.content
        except httpx.HTTPError as exc:
            raise StorageError(f"Kubo cat failed for {cid}: {exc}") from exc

    gateway = os.environ.get("IPFS_GATEWAY_URL", "https://ipfs.io/ipfs")
    url = f"{gateway.rstrip('/')}/{cid}"
    try:
        with httpx.Client(timeout=30.0, follow_redirects=True) as client:
            resp = client.get(url)
            resp.raise_for_status()
            return resp.content
    except httpx.HTTPError as exc:
        raise StorageError(f"IPFS fetch failed for {cid}: {exc}") from exc
