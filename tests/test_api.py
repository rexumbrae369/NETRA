"""API endpoint smoke tests via FastAPI TestClient."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from netra.api.main import create_app
from netra.paths import epoch_file, incidents_file
from netra.rustlib import rust_available
from scripts.seed_graph import seed_files


@pytest.fixture(scope="module")
def client() -> TestClient:
    if rust_available() and (not incidents_file().is_file() or not epoch_file().is_file()):
        seed_files()
    return TestClient(create_app())


def test_health_endpoint(client: TestClient) -> None:
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert isinstance(body["rust_core"], bool)


def test_billing_tiers(client: TestClient) -> None:
    resp = client.get("/billing/tiers")
    assert resp.status_code == 200
    ids = [tier["id"] for tier in resp.json()["tiers"]]
    assert ids == ["open", "pro", "team", "enterprise"]


@pytest.mark.skipif(not rust_available(), reason="Rust verifier shared library not built")
def test_incidents_and_evidence_chain(client: TestClient) -> None:
    listing = client.get("/incidents?page=1&limit=5")
    assert listing.status_code == 200
    data = listing.json()
    assert data["total"] == 10
    assert len(data["items"]) == 5

    first_id = data["items"][0]["id"]
    detail = client.get(f"/incidents/{first_id}")
    assert detail.status_code == 200
    assert detail.json()["id"] == first_id

    chain = client.get(f"/incidents/{first_id}/evidence-chain")
    assert chain.status_code == 200
    body = chain.json()
    assert body["status"] == "SUPPORTED"
    assert body["confidence"] > 0
    assert len(body["cids"]) >= 1
    assert body["merkle_proof"] is not None

    cid_resp = client.post("/evidence/cid", json={"text": "hello world"})
    assert cid_resp.status_code == 200
    assert cid_resp.json()["cid"] == "bafkreifzjut3te2nhyekklss27nh3k72ysco7y32koao5eei66wof36n5e"


def test_missing_incident_returns_404(client: TestClient) -> None:
    resp = client.get("/incidents/NETRA-IN-9999-404")
    assert resp.status_code == 404
