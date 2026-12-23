"""Tests for IPFS content-addressed storage and Rust CID cross-checks."""

from __future__ import annotations

import pytest

from netra.rustlib import rust_available
from netra.storage.ipfs import StorageError, cid_for_bytes, fetch, pin_bytes

pytestmark = pytest.mark.skipif(not rust_available(), reason="Rust verifier shared library not built")


def test_canonical_empty_and_hello_cids() -> None:
    assert cid_for_bytes(b"") == "bafkreihdwdcefgh4dqkjv67uzcmw7ojee6xedzdetojuzjevtenxquvyku"
    assert cid_for_bytes(b"hello world") == "bafkreifzjut3te2nhyekklss27nh3k72ysco7y32koao5eei66wof36n5e"


def test_pin_and_fetch_roundtrip(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    monkeypatch.delenv("PINATA_JWT", raising=False)
    monkeypatch.delenv("IPFS_API_URL", raising=False)
    monkeypatch.setattr("netra.storage.ipfs.ipfs_store", lambda: tmp_path)
    payload = b"NETRA storage roundtrip verification payload\n"
    cid = pin_bytes(payload, name="roundtrip.txt")
    assert cid.startswith("bafkrei")
    fetched = fetch(cid)
    assert fetched == payload
    assert cid_for_bytes(fetched) == cid


def test_rejects_path_traversal_cid() -> None:
    with pytest.raises(StorageError):
        fetch("../secret")
