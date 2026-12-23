"""PDF evidence text extractor backed by pypdf."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

from pypdf import PdfReader


def extract_pdf_text(source: bytes | str | Path) -> str:
    """Extract concatenated page text from a PDF byte buffer or file path."""
    if isinstance(source, bytes):
        reader = PdfReader(BytesIO(source))
    else:
        reader = PdfReader(str(source))
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n\n".join(part.strip() for part in pages if part.strip()).strip()
