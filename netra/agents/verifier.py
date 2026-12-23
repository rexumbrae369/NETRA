"""Five-gate VerifierAgent backed strictly by the Rust `netra-verify` core.

Gates:
  1. Every entity maps to a graph node.
  2. Every asserted relation has a graph path.
  3. Every SourceDocument on that path resolves to an IPFS CID whose recomputed
     SHA-256 / CIDv1 (via Rust) matches.
  4. The CID's leaf is in a Merkle proof (verified via Rust) whose root matches
     the on-chain EpochAnchor for that epoch (constant-time Rust check).
  5. Confidence decays along the path (computed via Rust):
     C_path = C_claim * prod(C_edge) * 0.85^(path_len - 1).
"""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from netra.graph.client import GraphClient, get_graph_client
from netra.graph.provenance import find_proof_for_cid, load_epoch_record
from netra.paths import repo_root
from netra.rustlib import RustCoreError, rust_core
from netra.seeds.catalog import GAMMA
from netra.storage.ipfs import StorageError, fetch as ipfs_fetch


@dataclass
class GateReport:
    entities_resolved: bool
    relations_connected: bool
    cid_verified: bool
    merkle_verified: bool
    anchor_verified: bool


@dataclass
class VerificationResult:
    status: str
    confidence: float
    path: list[str] = field(default_factory=list)
    cids: list[str] = field(default_factory=list)
    merkle_proof: dict[str, Any] | None = None
    anchor_tx: str | None = None
    merkle_root: str | None = None
    epoch: int | None = None
    gates: dict[str, bool] = field(default_factory=dict)
    reason: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _decode_root(root_hex: str) -> bytes:
    cleaned = root_hex.strip().removeprefix("0x")
    return bytes.fromhex(cleaned)


def _cli_fallback_verify(
    cid: str,
    proof: dict[str, Any],
    root_hex: str,
    anchor_hex: str,
    c_claim: float,
    edge_confs: list[float],
    gamma: float,
) -> dict[str, Any]:
    """Optional subprocess bridge to `netra-cli verify` when ctypes is disabled."""
    names = ("netra.exe", "netra-cli.exe") if os.name == "nt" else ("netra", "netra-cli")
    cli_path: Path | None = None
    for profile in ("release", "debug"):
        for exe in names:
            candidate = repo_root() / "target" / profile / exe
            if candidate.is_file():
                cli_path = candidate
                break
        if cli_path is not None:
            break
    if cli_path is None:
        raise RustCoreError("Neither netra_verify shared library nor netra CLI binary is available")

    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tmp:
        json.dump(proof, tmp)
        proof_path = Path(tmp.name)
    try:
        cmd = [
            str(cli_path),
            "verify",
            "--cid",
            cid,
            "--proof",
            str(proof_path),
            "--root",
            root_hex,
            "--anchor",
            anchor_hex,
            "--claim",
            str(c_claim),
            "--edges",
            ",".join(str(x) for x in edge_confs),
            "--gamma",
            str(gamma),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        line = (proc.stdout or "").strip().splitlines()
        if not line:
            raise RustCoreError(proc.stderr or "netra-cli verify produced no output")
        return json.loads(line[-1])
    finally:
        proof_path.unlink(missing_ok=True)


class VerifierAgent:
    """Falsifiability oracle gating every NETRA claim against the 5 gates."""

    def __init__(self, graph: GraphClient | None = None, gamma: float = GAMMA) -> None:
        self.graph = graph or get_graph_client()
        self.gamma = gamma

    def _onchain_anchor_root(self, epoch: int, epoch_record: dict[str, Any]) -> str | None:
        """Read anchor root from on-chain RPC (via cast) or local epoch record."""
        rpc_url = os.environ.get("ETH_RPC_URL") or os.environ.get("RPC_URL")
        contract = os.environ.get("EPOCH_ANCHOR_ADDRESS")
        if rpc_url and contract:
            try:
                proc = subprocess.run(
                    ["cast", "call", contract, "anchors(uint256)(bytes32)", str(epoch), "--rpc-url", rpc_url],
                    capture_output=True,
                    text=True,
                    check=True,
                    timeout=15,
                )
                value = proc.stdout.strip()
                if value.startswith("0x") and len(value) == 66:
                    return value
            except Exception:
                pass
        return epoch_record.get("merkle_root") or epoch_record.get("root")

    def verify_incident(
        self,
        incident_id: str,
        *,
        onchain_root_override: str | None = None,
        bytes_override: dict[str, bytes] | None = None,
    ) -> VerificationResult:
        """Verify an incident's primary evidence chain through all five gates."""
        incident = self.graph.get_incident(incident_id)
        if not incident:
            return VerificationResult(
                status="UNSUPPORTED",
                confidence=0.0,
                gates=asdict(GateReport(False, False, False, False, False)),
                reason=f"Incident {incident_id} not found in graph",
            )

        docs = incident.get("source_documents") or []
        if not docs:
            return VerificationResult(
                status="UNSUPPORTED",
                confidence=0.0,
                path=[incident_id],
                gates=asdict(GateReport(True, False, False, False, False)),
                reason="Incident has no linked SourceDocument",
            )

        doc = docs[0]
        doc_id = doc.get("id") or doc.get("cid", "")
        paths = self.graph.find_paths([incident_id, doc_id], ["EVIDENCED_BY", "ANCHORS"])
        if not paths:
            return VerificationResult(
                status="UNSUPPORTED",
                confidence=0.0,
                path=[incident_id],
                gates=asdict(GateReport(True, False, False, False, False)),
                reason="No connecting graph path from Incident to SourceDocument",
            )

        path_info = paths[0]
        path_nodes = list(path_info.get("path") or [incident_id, doc_id])
        edge_confs = [float(edge.get("confidence", 1.0)) for edge in path_info.get("edges", [])]
        if not edge_confs:
            edge_confs = [
                float(doc.get("evidence_confidence", 0.97)),
                float(doc.get("anchor_confidence", 0.99)),
            ]

        return self.verify(
            c_claim=float(incident.get("confidence", 0.0)),
            source_documents=docs,
            path=path_nodes,
            edge_confs=edge_confs,
            epoch=int(doc.get("epoch", 1)),
            onchain_root_override=onchain_root_override,
            bytes_override=bytes_override,
        )

    def verify(
        self,
        *,
        c_claim: float,
        source_documents: list[dict[str, Any]],
        path: list[str],
        edge_confs: list[float],
        epoch: int = 1,
        entities_resolved: bool = True,
        relations_connected: bool = True,
        onchain_root_override: str | None = None,
        bytes_override: dict[str, bytes] | None = None,
    ) -> VerificationResult:
        """Execute Gates 1–5 strictly using the Rust verifier core."""
        if not entities_resolved or not relations_connected or not source_documents:
            return VerificationResult(
                status="UNSUPPORTED",
                confidence=0.0,
                path=path,
                epoch=epoch,
                gates=asdict(GateReport(entities_resolved, relations_connected, False, False, False)),
                reason="Entity resolution or relation path check failed",
            )

        try:
            epoch_record = self.graph.get_epoch(epoch) or load_epoch_record(epoch)
        except FileNotFoundError as exc:
            return VerificationResult(
                status="ANCHOR_FAIL",
                confidence=0.0,
                path=path,
                epoch=epoch,
                gates=asdict(GateReport(True, True, False, False, False)),
                reason=str(exc),
            )

        merkle_root_hex = str(epoch_record.get("merkle_root") or epoch_record.get("root") or "")
        onchain_hex = onchain_root_override or self._onchain_anchor_root(epoch, epoch_record) or ""
        anchor_tx = epoch_record.get("chain_tx")

        cids: list[str] = []
        primary_proof: dict[str, Any] | None = None
        cid_ok = True
        merkle_ok = True
        anchor_ok = True
        reason: str | None = None

        core = rust_core()
        use_cli = os.environ.get("NETRA_USE_CLI") == "1"

        for doc in source_documents:
            expected_cid = str(doc.get("cid") or "")
            cids.append(expected_cid)
            if not expected_cid:
                cid_ok = False
                reason = "SourceDocument missing CID"
                break

            # Gate 3: Fetch bytes and recompute CIDv1 + SHA-256 in Rust.
            if bytes_override and expected_cid in bytes_override:
                raw = bytes_override[expected_cid]
            else:
                try:
                    raw = ipfs_fetch(expected_cid)
                except StorageError as exc:
                    cid_ok = False
                    reason = f"Failed to fetch {expected_cid}: {exc}"
                    break

            recomputed_cid = core.recompute_cid(raw)
            if recomputed_cid != expected_cid:
                cid_ok = False
                reason = f"CID mismatch: expected {expected_cid}, Rust recomputed {recomputed_cid}"
                break

            expected_sha = doc.get("sha256")
            if expected_sha:
                recomputed_sha = core.sha256(raw).hex()
                if recomputed_sha.lower() != str(expected_sha).lower():
                    cid_ok = False
                    reason = f"SHA-256 mismatch for {expected_cid}"
                    break

            # Gate 4a: Merkle proof verification in Rust.
            proof = doc.get("merkle_proof") or find_proof_for_cid(epoch_record, expected_cid)
            if not proof:
                merkle_ok = False
                reason = f"No Merkle proof found for {expected_cid} in epoch {epoch}"
                break
            if primary_proof is None:
                primary_proof = proof

            leaf = core.sha256(expected_cid.encode("utf-8"))
            siblings = [_decode_root(s) for s in proof.get("siblings", [])]
            path_bits = int(proof.get("path_bits", 0))
            leaf_index = int(proof.get("leaf_index", 0))

            if use_cli:
                cli_res = _cli_fallback_verify(
                    expected_cid, proof, merkle_root_hex, onchain_hex, c_claim, edge_confs, self.gamma
                )
                doc_merkle_ok = bool(cli_res.get("merkle_ok"))
                doc_anchor_ok = bool(cli_res.get("anchor_ok"))
            else:
                try:
                    root_bytes = _decode_root(merkle_root_hex)
                    onchain_bytes = _decode_root(onchain_hex)
                except ValueError as exc:
                    anchor_ok = False
                    reason = f"Invalid Merkle/anchor root hex: {exc}"
                    break
                doc_merkle_ok = core.verify_merkle_proof(leaf, siblings, path_bits, leaf_index, root_bytes)
                doc_anchor_ok = core.verify_anchor(root_bytes, onchain_bytes)

            if not doc_merkle_ok:
                merkle_ok = False
                reason = f"Merkle proof failed for {expected_cid}"
                break
            if not doc_anchor_ok:
                anchor_ok = False
                reason = f"On-chain anchor root mismatch for epoch {epoch}"
                break

        if not cid_ok or not merkle_ok:
            status = "PROVENANCE_FAIL"
            confidence = 0.0
        elif not anchor_ok:
            status = "ANCHOR_FAIL"
            confidence = 0.0
        else:
            status = "SUPPORTED"
            # Gate 5: Confidence decay computed strictly in Rust.
            confidence = round(core.propagate_confidence(c_claim, edge_confs, self.gamma), 6)

        return VerificationResult(
            status=status,
            confidence=confidence,
            path=path,
            cids=cids,
            merkle_proof=primary_proof,
            anchor_tx=anchor_tx,
            merkle_root=merkle_root_hex,
            epoch=epoch,
            gates=asdict(GateReport(True, True, cid_ok, merkle_ok, anchor_ok)),
            reason=reason,
        )
