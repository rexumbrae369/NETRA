"""Seed canonical incident records, pin bytes via Rust CID, build Merkle epoch, and load Neo4j."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from netra.graph.client import get_graph_client
from netra.paths import epoch_file, incidents_file, ipfs_store
from netra.rustlib import rust_core
from netra.seeds.catalog import ANCHOR_CONFIDENCE, EPOCH, EVIDENCE_CONFIDENCE, INCIDENTS


def _find_netra_cli() -> Path | None:
    names = ("netra.exe", "netra-cli.exe") if os.name == "nt" else ("netra", "netra-cli")
    for profile in ("release", "debug"):
        for exe in names:
            candidate = REPO_ROOT / "target" / profile / exe
            if candidate.is_file():
                return candidate
    return None


def _build_merkle_via_rust(cids: list[str]) -> dict[str, Any]:
    """Use `netra-cli merkle` (Rust) as the single source of truth for Merkle roots and proofs."""
    cli = _find_netra_cli()
    if cli is None:
        raise RuntimeError(
            "netra-cli binary not found. Build it with: cargo build --release -p netra-cli"
        )
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as tmp:
        tmp.write("\n".join(cids) + "\n")
        cids_path = Path(tmp.name)
    try:
        proc = subprocess.run(
            [str(cli), "merkle", "--cids", str(cids_path)],
            capture_output=True,
            text=True,
            check=True,
        )
        return json.loads(proc.stdout)
    finally:
        cids_path.unlink(missing_ok=True)


def seed_files() -> tuple[list[dict[str, Any]], dict[str, Any]]:
    core = rust_core()
    store = ipfs_store()

    cids: list[str] = []
    docs_meta: list[dict[str, Any]] = []
    for inc in INCIDENTS:
        doc = inc["document"]
        raw = doc["body"].encode("utf-8")
        cid = core.recompute_cid(raw)
        sha256_hex = core.sha256(raw).hex()
        (store / cid).write_bytes(raw)
        cids.append(cid)
        docs_meta.append(
            {
                "id": doc["id"],
                "title": doc["title"],
                "url": doc["url"],
                "doc_type": doc["doc_type"],
                "cid": cid,
                "sha256": sha256_hex,
                "epoch": EPOCH,
                "evidence_confidence": EVIDENCE_CONFIDENCE,
                "anchor_confidence": ANCHOR_CONFIDENCE,
                "arweave_tx": f"arweave-pending-{inc['id'].lower()}",
            }
        )

    merkle = _build_merkle_via_rust(cids)
    root_hex = merkle["root"]
    proofs_list = merkle["proofs"]
    proofs_by_cid = {cid: proof for cid, proof in zip(cids, proofs_list)}

    seeded_incidents: list[dict[str, Any]] = []
    for inc, doc_meta in zip(INCIDENTS, docs_meta):
        doc_record = dict(doc_meta)
        doc_record["merkle_proof"] = proofs_by_cid[doc_meta["cid"]]
        seeded_incidents.append(
            {
                "id": inc["id"],
                "title": inc["title"],
                "date": inc["date"],
                "jurisdiction": inc["jurisdiction"],
                "status": inc["status"],
                "severity": inc["severity"],
                "confidence": inc["confidence"],
                "summary": inc["summary"],
                "source_documents": [doc_record],
                "legal_provisions": inc["legal_provisions"],
                "authorities": inc["authorities"],
                "measures": inc["measures"],
                "model": inc["model"],
                "taxonomy_refs": inc["taxonomy_refs"],
            }
        )

    incidents_path = incidents_file()
    incidents_path.parent.mkdir(parents=True, exist_ok=True)
    incidents_path.write_text(json.dumps(seeded_incidents, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    epoch_record = {
        "epoch": EPOCH,
        "merkle_root": root_hex,
        "root": root_hex,
        "chain_tx": os.environ.get("EPOCH_ANCHOR_TX", "local-epoch-1-not-yet-broadcast"),
        "block_number": int(os.environ.get("EPOCH_ANCHOR_BLOCK", "0")),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "leaf_count": len(cids),
        "cids": cids,
        "proofs": proofs_by_cid,
    }
    ep_path = epoch_file()
    ep_path.parent.mkdir(parents=True, exist_ok=True)
    ep_path.write_text(json.dumps(epoch_record, indent=2) + "\n", encoding="utf-8")
    return seeded_incidents, epoch_record


def load_into_neo4j(incidents: list[dict[str, Any]], epoch_record: dict[str, Any]) -> bool:
    graph = get_graph_client()
    if not graph.connect():
        print("Neo4j not reachable — skipping live graph import (local JSON seeds written).")
        return False

    schema_path = REPO_ROOT / "netra" / "graph" / "schema.cypher"
    for stmt in schema_path.read_text(encoding="utf-8").split(";"):
        cleaned = "\n".join(
            line for line in stmt.splitlines() if not line.strip().startswith("//")
        ).strip()
        if cleaned:
            graph.run_cypher(cleaned)

    graph.run_cypher(
        """
        MERGE (e:EpochAnchor {epoch: $epoch})
        SET e.merkle_root = $merkle_root,
            e.chain_tx = $chain_tx,
            e.block_number = $block_number,
            e.timestamp = $timestamp
        """,
        epoch_record,
    )

    for inc in incidents:
        graph.run_cypher(
            """
            MERGE (i:Incident {id: $id})
            SET i.title = $title,
                i.date = $date,
                i.jurisdiction = $jurisdiction,
                i.status = $status,
                i.severity = $severity,
                i.confidence = $confidence,
                i.summary = $summary
            """,
            inc,
        )
        for doc in inc["source_documents"]:
            graph.run_cypher(
                """
                MATCH (i:Incident {id: $inc_id}), (e:EpochAnchor {epoch: $epoch})
                MERGE (d:SourceDocument {id: $id})
                SET d.cid = $cid,
                    d.sha256 = $sha256,
                    d.url = $url,
                    d.doc_type = $doc_type,
                    d.title = $title,
                    d.arweave_tx = $arweave_tx,
                    d.epoch = $epoch
                MERGE (i)-[r:EVIDENCED_BY]->(d)
                SET r.confidence = $evidence_confidence, r.verified_by = 'netra-verify'
                MERGE (d)-[:CITED_IN]->(i)
                MERGE (e)-[a:ANCHORS]->(d)
                SET a.confidence = $anchor_confidence
                """,
                {"inc_id": inc["id"], **doc},
            )
        for law in inc["legal_provisions"]:
            graph.run_cypher(
                """
                MATCH (i:Incident {id: $inc_id})
                MERGE (l:LegalProvision {id: $id})
                SET l.statute = $statute, l.section = $section, l.label = $label
                MERGE (i)-[r:MAY_VIOLATE]->(l)
                SET r.confidence = $conf
                """,
                {"inc_id": inc["id"], "conf": inc["confidence"], **law},
            )
        for auth in inc["authorities"]:
            graph.run_cypher(
                """
                MERGE (a:Authority {id: $id})
                SET a.name = $name
                """,
                auth,
            )
            for law in inc["legal_provisions"]:
                graph.run_cypher(
                    """
                    MATCH (l:LegalProvision {id: $law_id}), (a:Authority {id: $auth_id})
                    MERGE (l)-[:ENFORCED_BY]->(a)
                    """,
                    {"law_id": law["id"], "auth_id": auth["id"]},
                )
            for measure in inc["measures"]:
                graph.run_cypher(
                    """
                    MATCH (a:Authority {id: $auth_id})
                    MERGE (m:Measure {id: $id})
                    SET m.name = $name
                    MERGE (a)-[:CAN_TAKE]->(m)
                    """,
                    {"auth_id": auth["id"], **measure},
                )
        model = inc.get("model")
        if model:
            graph.run_cypher(
                """
                MATCH (i:Incident {id: $inc_id})
                MERGE (m:Model {id: $id})
                SET m.name = $name, m.provider = $provider
                MERGE (i)-[:INVOLVES_MODEL]->(m)
                """,
                {"inc_id": inc["id"], **model},
            )
        for code in inc.get("taxonomy_refs", []):
            graph.run_cypher(
                """
                MATCH (i:Incident {id: $inc_id})
                MERGE (t:TaxonomyNode {code: $code})
                MERGE (i)-[:CLASSIFIED_AS]->(t)
                """,
                {"inc_id": inc["id"], "code": code},
            )
    print(f"Loaded {len(incidents)} incidents and epoch {epoch_record['epoch']} into Neo4j.")
    return True


def main() -> int:
    incidents, epoch_record = seed_files()
    print(f"Seeded {len(incidents)} incidents -> {incidents_file()}")
    print(f"Epoch {epoch_record['epoch']} Merkle root: {epoch_record['merkle_root']}")
    load_into_neo4j(incidents, epoch_record)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
