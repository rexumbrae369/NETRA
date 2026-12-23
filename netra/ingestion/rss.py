"""RSS feed ingestor for Indian regulatory advisories and AI-harm reports."""

from __future__ import annotations

from typing import Any

import feedparser


def fetch_rss_entries(url: str, *, limit: int = 25) -> list[dict[str, Any]]:
    """Fetch and parse an RSS/Atom feed into normalized entry dictionaries."""
    parsed = feedparser.parse(url)
    entries: list[dict[str, Any]] = []
    for entry in parsed.entries[:limit]:
        entries.append(
            {
                "title": str(entry.get("title", "")).strip(),
                "link": str(entry.get("link", "")).strip(),
                "published": str(entry.get("published", "")).strip(),
                "summary": str(entry.get("summary", "")).strip(),
                "source": str(parsed.feed.get("title", url)).strip(),
            }
        )
    return entries
