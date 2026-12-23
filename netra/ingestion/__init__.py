"""Ingestion utilities for RSS feeds, PDFs, and canonical record normalization."""

from netra.ingestion.normalize import canonical_bytes, normalize_incident
from netra.ingestion.pdf import extract_pdf_text
from netra.ingestion.rss import fetch_rss_entries

__all__ = [
    "canonical_bytes",
    "extract_pdf_text",
    "fetch_rss_entries",
    "normalize_incident",
]
