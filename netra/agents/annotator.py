"""Incident annotator attaching taxonomy classifications and provenance defaults."""

from __future__ import annotations

from typing import Any

from netra.agents.classifier import classify


def annotate_incident(incident: dict[str, Any], *, min_score: float = 0.5) -> dict[str, Any]:
    """Enrich an incident dictionary with classified OWASP/MITRE codes."""
    corpus = " ".join(
        [
            str(incident.get("title", "")),
            str(incident.get("summary", "")),
            " ".join(
                str(doc.get("title", "")) for doc in incident.get("source_documents", [])
            ),
        ]
    )
    scores = classify(corpus)
    existing = list(incident.get("taxonomy_refs") or [])
    merged = list(dict.fromkeys(existing + [code for code, s in scores.items() if s >= min_score]))
    enriched = dict(incident)
    enriched["taxonomy_refs"] = merged
    enriched["classification_scores"] = scores
    return enriched
