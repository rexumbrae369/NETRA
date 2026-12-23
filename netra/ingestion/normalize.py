"""Canonical byte encoding and incident normalization."""

from __future__ import annotations

import re
from typing import Any


def canonical_bytes(text: str) -> bytes:
    """Normalize line endings and trailing newline before CID hashing."""
    normalized = text.replace("\r\n", "\n").replace("\r", "\n").strip() + "\n"
    return normalized.encode("utf-8")


def normalize_incident(raw: dict[str, Any]) -> dict[str, Any]:
    """Normalize whitespace and required keys on an incoming incident draft."""
    title = re.sub(r"\s+", " ", str(raw.get("title", ""))).strip()
    summary = re.sub(r"\s+", " ", str(raw.get("summary", ""))).strip()
    return {
        "id": str(raw.get("id", "")).strip(),
        "title": title,
        "date": str(raw.get("date", "")).strip(),
        "jurisdiction": str(raw.get("jurisdiction", "India")).strip(),
        "status": str(raw.get("status", "open")).strip(),
        "severity": str(raw.get("severity", "medium")).strip().lower(),
        "confidence": float(raw.get("confidence", 0.5)),
        "summary": summary,
        "source_documents": list(raw.get("source_documents", [])),
        "legal_provisions": list(raw.get("legal_provisions", [])),
        "authorities": list(raw.get("authorities", [])),
        "measures": list(raw.get("measures", [])),
        "model": raw.get("model"),
        "taxonomy_refs": list(raw.get("taxonomy_refs", [])),
    }
