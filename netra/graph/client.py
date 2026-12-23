"""Neo4j evidence graph driver, path lookup, and local seeded-graph reader."""

from __future__ import annotations

import json
import os
from typing import Any

from netra.paths import epoch_file, incidents_file
from netra.rustlib import rust_core

try:
    from neo4j import GraphDatabase  # type: ignore[import-untyped]
except Exception:  # pragma: no cover - optional runtime dep during minimal checks
    GraphDatabase = None  # type: ignore[assignment]


class GraphClient:
    """Singleton-friendly wrapper over Neo4j 5 with read-only local fallback."""

    def __init__(self, uri: str | None = None, user: str | None = None, password: str | None = None) -> None:
        self.uri = uri or os.environ.get("NEO4J_URI", "bolt://localhost:7687")
        self.user = user or os.environ.get("NEO4J_USER", "neo4j")
        self.password = password or os.environ.get("NEO4J_PASSWORD", "netra-dev-password")
        self._driver: Any = None
        self._connected: bool | None = None

    def connect(self) -> bool:
        if self._driver is not None:
            return bool(self._connected)
        if GraphDatabase is None or os.environ.get("NETRA_GRAPH_BACKEND") == "local":
            self._connected = False
            return False
        try:
            driver = GraphDatabase.driver(self.uri, auth=(self.user, self.password))
            driver.verify_connectivity()
            self._driver = driver
            self._connected = True
            return True
        except Exception:
            self._connected = False
            return False

    @property
    def backend(self) -> str:
        return "neo4j" if self._connected else "local_seed"

    def close(self) -> None:
        if self._driver is not None:
            self._driver.close()
            self._driver = None
            self._connected = None

    def run_cypher(self, query: str, params: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        if not self.connect():
            raise RuntimeError("Neo4j is not connected")
        with self._driver.session() as session:
            result = session.run(query, params or {})
            return [record.data() for record in result]

    def _local_incidents(self) -> list[dict[str, Any]]:
        path = incidents_file()
        if not path.is_file():
            return []
        return json.loads(path.read_text(encoding="utf-8"))

    def _local_epoch(self, epoch: int = 1) -> dict[str, Any] | None:
        path = epoch_file() if epoch == 1 else epoch_file().with_name(f"epoch-{epoch}.json")
        if not path.is_file():
            return None
        return json.loads(path.read_text(encoding="utf-8"))

    def list_incidents(self, page: int = 1, limit: int = 20) -> tuple[list[dict[str, Any]], int]:
        page = max(1, page)
        limit = max(1, min(100, limit))
        offset = (page - 1) * limit
        if self.connect():
            rows = self.run_cypher(
                """
                MATCH (i:Incident)
                OPTIONAL MATCH (i)-[:EVIDENCED_BY]->(d:SourceDocument)
                WITH i, collect(d {.id, .cid, .sha256, .url, .doc_type, .title, .arweave_tx}) AS docs
                ORDER BY i.id ASC
                SKIP $offset LIMIT $limit
                RETURN i {.*, source_documents: docs} AS incident
                """,
                {"offset": offset, "limit": limit},
            )
            count_rows = self.run_cypher("MATCH (i:Incident) RETURN count(i) AS total")
            total = int(count_rows[0]["total"]) if count_rows else 0
            if total > 0:
                return [row["incident"] for row in rows], total

        items = self._local_incidents()
        return items[offset : offset + limit], len(items)

    def get_incident(self, incident_id: str) -> dict[str, Any] | None:
        if self.connect():
            rows = self.run_cypher(
                """
                MATCH (i:Incident {id: $id})
                OPTIONAL MATCH (i)-[:EVIDENCED_BY]->(d:SourceDocument)
                OPTIONAL MATCH (i)-[:MAY_VIOLATE]->(l:LegalProvision)
                OPTIONAL MATCH (l)-[:ENFORCED_BY]->(a:Authority)
                OPTIONAL MATCH (a)-[:CAN_TAKE]->(m:Measure)
                OPTIONAL MATCH (i)-[:INVOLVES_MODEL]->(mod:Model)
                OPTIONAL MATCH (i)-[:CLASSIFIED_AS]->(t:TaxonomyNode)
                RETURN i {
                    .*,
                    source_documents: collect(DISTINCT d {.*}),
                    legal_provisions: collect(DISTINCT l {.*}),
                    authorities: collect(DISTINCT a {.*}),
                    measures: collect(DISTINCT m {.*}),
                    model: head(collect(DISTINCT mod {.*})),
                    taxonomy_refs: collect(DISTINCT t.code)
                } AS incident
                """,
                {"id": incident_id},
            )
            if rows:
                return rows[0]["incident"]

        for item in self._local_incidents():
            if item.get("id") == incident_id:
                return item
        return None

    def find_paths(self, entities: list[str], relations: list[str] | None = None) -> list[dict[str, Any]]:
        """Gate 1 & Gate 2 lookup: map entities to nodes and retrieve connecting paths."""
        if not entities:
            return []

        if self.connect():
            rel_filter = ""
            if relations:
                allowed = "|".join(r.upper() for r in relations if r.replace("_", "").isalnum())
                if allowed:
                    rel_filter = f":{allowed}"
            rows = self.run_cypher(
                f"""
                UNWIND $entities AS eid
                MATCH (n)
                WHERE n.id = eid OR n.cid = eid OR n.code = eid
                WITH collect(DISTINCT n) AS nodes
                WHERE size(nodes) > 0
                UNWIND nodes AS src
                OPTIONAL MATCH p = (src)-[{rel_filter}*1..3]-(dst)
                WHERE dst IN nodes AND src <> dst
                RETURN
                    [x IN nodes | coalesce(x.id, x.cid, x.code)] AS matched_entities,
                    [r IN relationships(p) | {{type: type(r), confidence: coalesce(r.confidence, 1.0)}}] AS edges,
                    [x IN nodes(p) | coalesce(x.id, x.cid, x.code)] AS path
                """,
                {"entities": entities},
            )
            if rows:
                return rows

        # Local fallback over seeded incidents for offline verification and tests.
        paths: list[dict[str, Any]] = []
        incidents = self._local_incidents()
        epoch = self._local_epoch(1)
        by_id = {inc["id"]: inc for inc in incidents}
        for inc_id in entities:
            inc = by_id.get(inc_id)
            if not inc:
                continue
            for doc in inc.get("source_documents", []):
                doc_id = doc.get("id") or doc.get("cid")
                if entities[1:] and doc_id not in entities and doc.get("cid") not in entities:
                    continue
                epoch_node = f"epoch:{epoch['epoch']}" if epoch else "epoch:1"
                paths.append(
                    {
                        "matched_entities": [inc_id, doc_id, epoch_node],
                        "path": [inc_id, doc_id, epoch_node],
                        "edges": [
                            {
                                "type": "EVIDENCED_BY",
                                "confidence": float(doc.get("evidence_confidence", 0.97)),
                            },
                            {
                                "type": "ANCHORS",
                                "confidence": float(doc.get("anchor_confidence", 0.99)),
                            },
                        ],
                        "source_document": doc,
                        "epoch": epoch,
                    }
                )
        return paths

    def verify_hash(self, node: dict[str, Any], raw_bytes: bytes) -> bool:
        """Gate 3 helper: delegate CID recomputation and SHA-256 to Rust core."""
        expected_cid = node.get("cid")
        if not expected_cid:
            return False
        computed_cid = rust_core().recompute_cid(raw_bytes)
        if computed_cid != expected_cid:
            return False
        expected_sha = node.get("sha256")
        if expected_sha:
            computed_sha = rust_core().sha256(raw_bytes).hex()
            if computed_sha.lower() != str(expected_sha).lower():
                return False
        return True

    def get_epoch(self, epoch: int = 1) -> dict[str, Any] | None:
        if self.connect():
            rows = self.run_cypher(
                "MATCH (e:EpochAnchor {epoch: $epoch}) RETURN e {.*} AS epoch",
                {"epoch": epoch},
            )
            if rows:
                return rows[0]["epoch"]
        return self._local_epoch(epoch)

    def get_similar_incidents(self, incident_id: str, limit: int = 5) -> list[dict[str, Any]]:
        if self.connect():
            rows = self.run_cypher(
                """
                MATCH (i:Incident {id: $id})-[r:SIMILAR_TO]-(other:Incident)
                RETURN other.id AS id, other.title AS title, other.jurisdiction AS jurisdiction,
                       other.severity AS severity, r.score AS score
                ORDER BY r.score DESC
                LIMIT $limit
                """,
                {"id": incident_id, "limit": limit},
            )
            if rows:
                return rows

        # Local Jaccard fallback over taxonomy_refs + legal_provisions + authorities.
        target = self.get_incident(incident_id)
        if not target:
            return []

        def features(inc: dict[str, Any]) -> set[str]:
            laws = {p.get("id", "") for p in inc.get("legal_provisions", [])}
            auths = {a.get("id", "") for a in inc.get("authorities", [])}
            tax = set(inc.get("taxonomy_refs", []))
            return {f for f in (laws | auths | tax) if f}

        t_feat = features(target)
        scored: list[dict[str, Any]] = []
        for item in self._local_incidents():
            if item["id"] == incident_id:
                continue
            o_feat = features(item)
            union = len(t_feat | o_feat)
            score = round(len(t_feat & o_feat) / union, 4) if union else 0.0
            scored.append(
                {
                    "id": item["id"],
                    "title": item["title"],
                    "jurisdiction": item["jurisdiction"],
                    "severity": item["severity"],
                    "score": score,
                }
            )
        scored.sort(key=lambda row: row["score"], reverse=True)
        return scored[:limit]

    def export_subgraph(self, limit: int = 100) -> dict[str, Any]:
        """Export nodes and edges in a Cytoscape-ready format."""
        items, _ = self.list_incidents(page=1, limit=limit)
        nodes: dict[str, dict[str, Any]] = {}
        edges: list[dict[str, Any]] = []

        def add_node(node_id: str, label: str, ntype: str, **props: Any) -> None:
            if node_id not in nodes:
                nodes[node_id] = {"data": {"id": node_id, "label": label, "type": ntype, **props}}

        for inc in items:
            iid = inc["id"]
            add_node(
                iid,
                inc["title"][:48],
                "Incident",
                fullTitle=inc["title"],
                severity=inc.get("severity"),
                confidence=inc.get("confidence"),
                jurisdiction=inc.get("jurisdiction"),
            )
            for doc in inc.get("source_documents", []):
                did = doc.get("id") or doc["cid"]
                add_node(did, doc["cid"][:16] + "…", "SourceDocument", cid=doc["cid"], url=doc.get("url"))
                edges.append(
                    {
                        "data": {
                            "id": f"{iid}->EVIDENCED_BY->{did}",
                            "source": iid,
                            "target": did,
                            "label": "EVIDENCED_BY",
                            "confidence": doc.get("evidence_confidence", 0.97),
                        }
                    }
                )
                epoch_id = f"epoch:{doc.get('epoch', 1)}"
                add_node(epoch_id, f"Epoch {doc.get('epoch', 1)}", "EpochAnchor")
                edges.append(
                    {
                        "data": {
                            "id": f"{epoch_id}->ANCHORS->{did}",
                            "source": epoch_id,
                            "target": did,
                            "label": "ANCHORS",
                            "confidence": doc.get("anchor_confidence", 0.99),
                        }
                    }
                )
            for law in inc.get("legal_provisions", []):
                lid = law["id"]
                add_node(lid, f"{law.get('statute', '')} §{law.get('section', '')}".strip(), "LegalProvision")
                edges.append(
                    {
                        "data": {
                            "id": f"{iid}->MAY_VIOLATE->{lid}",
                            "source": iid,
                            "target": lid,
                            "label": "MAY_VIOLATE",
                            "confidence": inc.get("confidence", 0.9),
                        }
                    }
                )
            for auth in inc.get("authorities", []):
                aid = auth["id"]
                add_node(aid, auth["name"][:32], "Authority")
                for law in inc.get("legal_provisions", [])[:1]:
                    edges.append(
                        {
                            "data": {
                                "id": f"{law['id']}->ENFORCED_BY->{aid}",
                                "source": law["id"],
                                "target": aid,
                                "label": "ENFORCED_BY",
                            }
                        }
                    )
            model = inc.get("model")
            if isinstance(model, dict) and model.get("id"):
                mid = model["id"]
                add_node(mid, model.get("name", mid), "Model")
                edges.append(
                    {
                        "data": {
                            "id": f"{iid}->INVOLVES_MODEL->{mid}",
                            "source": iid,
                            "target": mid,
                            "label": "INVOLVES_MODEL",
                        }
                    }
                )
            for code in inc.get("taxonomy_refs", []):
                tid = f"tax:{code}"
                add_node(tid, code, "TaxonomyNode")
                edges.append(
                    {
                        "data": {
                            "id": f"{iid}->CLASSIFIED_AS->{tid}",
                            "source": iid,
                            "target": tid,
                            "label": "CLASSIFIED_AS",
                        }
                    }
                )

        # Deduplicate edges by id
        seen: set[str] = set()
        unique_edges = []
        for edge in edges:
            eid = edge["data"]["id"]
            if eid not in seen:
                seen.add(eid)
                unique_edges.append(edge)

        return {"nodes": list(nodes.values()), "edges": unique_edges, "backend": self.backend}


_CLIENT: GraphClient | None = None


def get_graph_client() -> GraphClient:
    global _CLIENT
    if _CLIENT is None:
        _CLIENT = GraphClient()
    return _CLIENT
