"""FastMCP server exposing 5 NETRA tools to autonomous agents.

Tools:
  1. search_incidents
  2. get_evidence_chain
  3. classify_incident
  4. verify_claim
  5. get_similar_incidents
"""

from __future__ import annotations

from typing import Any

from fastmcp import FastMCP

from netra.agents.classifier import classify
from netra.agents.verifier import VerifierAgent
from netra.graph.client import get_graph_client


def create_server() -> FastMCP:
    mcp = FastMCP("NETRA Evidence Observatory")

    @mcp.tool()
    def search_incidents(query: str = "", jurisdiction: str = "", limit: int = 10) -> list[dict[str, Any]]:
        """Search Indian AI-harm incidents by keyword and/or jurisdiction."""
        graph = get_graph_client()
        items, _ = graph.list_incidents(page=1, limit=100)
        q = query.strip().lower()
        jur = jurisdiction.strip().lower()
        results: list[dict[str, Any]] = []
        for item in items:
            if jur and jur not in str(item.get("jurisdiction", "")).lower():
                continue
            haystack = " ".join(
                [
                    str(item.get("id", "")),
                    str(item.get("title", "")),
                    str(item.get("summary", "")),
                    " ".join(str(p.get("statute", "")) for p in item.get("legal_provisions", [])),
                ]
            ).lower()
            if q and q not in haystack:
                continue
            results.append(
                {
                    "id": item["id"],
                    "title": item["title"],
                    "date": item.get("date"),
                    "jurisdiction": item.get("jurisdiction"),
                    "severity": item.get("severity"),
                    "status": item.get("status"),
                    "confidence": item.get("confidence"),
                    "taxonomy_refs": item.get("taxonomy_refs", []),
                }
            )
            if len(results) >= limit:
                break
        return results

    @mcp.tool()
    def get_evidence_chain(incident_id: str) -> dict[str, Any]:
        """Run the five-gate Rust-backed verifier on an incident's evidence chain."""
        verifier = VerifierAgent(get_graph_client())
        return verifier.verify_incident(incident_id).to_dict()

    @mcp.tool()
    def classify_incident(incident_text: str) -> dict[str, float]:
        """Classify incident text into OWASP LLM Top 10 & MITRE ATLAS codes."""
        return classify(incident_text)

    @mcp.tool()
    def verify_claim(incident_id: str, expected_root_hex: str = "") -> dict[str, Any]:
        """Verify an incident claim, optionally checking against a caller-supplied anchor root."""
        verifier = VerifierAgent(get_graph_client())
        override = expected_root_hex.strip() or None
        return verifier.verify_incident(incident_id, onchain_root_override=override).to_dict()

    @mcp.tool()
    def get_similar_incidents(incident_id: str, limit: int = 5) -> list[dict[str, Any]]:
        """Return incidents most similar in legal/regulatory/taxonomy graph space."""
        return get_graph_client().get_similar_incidents(incident_id, limit=limit)

    return mcp


def main() -> None:
    create_server().run()


if __name__ == "__main__":
    main()
