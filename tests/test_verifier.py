"""Tests for the five-gate Rust-backed VerifierAgent."""

from __future__ import annotations

import pytest

from netra.agents.verifier import VerifierAgent
from netra.graph.client import get_graph_client
from netra.paths import epoch_file, incidents_file
from netra.rustlib import rust_available, rust_core
from scripts.seed_graph import seed_files

pytestmark = pytest.mark.skipif(not rust_available(), reason="Rust verifier shared library not built")


@pytest.fixture(scope="module", autouse=True)
def _ensure_seeded() -> None:
    if not incidents_file().is_file() or not epoch_file().is_file():
        seed_files()


def test_all_seeded_incidents_verify_supported() -> None:
    graph = get_graph_client()
    verifier = VerifierAgent(graph)
    items, total = graph.list_incidents(page=1, limit=20)
    assert total == 10
    for inc in items:
        res = verifier.verify_incident(inc["id"])
        assert res.status == "SUPPORTED", f"{inc['id']} failed: {res.reason}"
        assert 0.0 < res.confidence <= inc["confidence"]
        assert len(res.cids) == 1
        assert res.merkle_proof is not None
        assert res.gates == {
            "entities_resolved": True,
            "relations_connected": True,
            "cid_verified": True,
            "merkle_verified": True,
            "anchor_verified": True,
        }


def test_tampered_bytes_trigger_provenance_fail() -> None:
    graph = get_graph_client()
    verifier = VerifierAgent(graph)
    inc = graph.get_incident("NETRA-IN-2024-001")
    assert inc is not None
    cid = inc["source_documents"][0]["cid"]
    res = verifier.verify_incident("NETRA-IN-2024-001", bytes_override={cid: b"tampered evidence"})
    assert res.status == "PROVENANCE_FAIL"
    assert res.confidence == 0.0
    assert res.gates["cid_verified"] is False


def test_mismatched_anchor_triggers_anchor_fail() -> None:
    graph = get_graph_client()
    verifier = VerifierAgent(graph)
    wrong_root = "00" * 32
    res = verifier.verify_incident("NETRA-IN-2024-001", onchain_root_override=wrong_root)
    assert res.status == "ANCHOR_FAIL"
    assert res.confidence == 0.0
    assert res.gates["anchor_verified"] is False


def test_missing_incident_is_unsupported() -> None:
    verifier = VerifierAgent(get_graph_client())
    res = verifier.verify_incident("NETRA-IN-9999-999")
    assert res.status == "UNSUPPORTED"
    assert res.confidence == 0.0


def test_confidence_decay_matches_rust_formula() -> None:
    core = rust_core()
    value = core.propagate_confidence(0.92, [0.97, 0.99], 0.85)
    expected = 0.92 * 0.97 * 0.99 * 0.85
    assert abs(value - expected) < 1e-12
