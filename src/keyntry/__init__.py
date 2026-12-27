"""Group keywords by topic and intent, and find pages you are missing."""

from __future__ import annotations

import csv
from pathlib import Path

from .cluster import Keyword, PagePlan, Topic, cluster, gaps, match_pages
from .words import intent

__version__ = "0.1.0"
__all__ = [
    "Keyword", "PagePlan", "Topic", "cluster", "gaps", "intent", "load_keywords", "load_pages", "match_pages",
]


def _rows(path: str | Path, *needed: str) -> list[dict[str, str]]:
    with Path(path).open(encoding="utf-8-sig", newline="") as file:
        rows = [{(k or "").strip().lower(): (v or "") for k, v in row.items() if not isinstance(v, list)}
                for row in csv.DictReader(file)]
    if rows and (missing := [n for n in needed if n not in rows[0]]):
        raise ValueError(f"{path} has no column: {', '.join(missing)}")
    return rows


def load_keywords(path: str | Path) -> list[Keyword]:
    """Columns: keyword, volume, and optionally difficulty and urls (separated by |)."""
    found: dict[str, Keyword] = {}
    for number, row in enumerate(_rows(path, "keyword"), 2):
        text = " ".join(row["keyword"].lower().split())
        if not text:
            continue
        try:
            volume = int(float(row.get("volume", "").replace(",", "") or 0))
            difficulty = float(row["difficulty"]) if row.get("difficulty", "").strip() else None
        except ValueError as error:
            raise ValueError(f"{path}, line {number}: {error}") from error
        urls = frozenset(u.strip() for u in row.get("urls", "").split("|") if u.strip())
        if text not in found or volume > found[text].volume:
            found[text] = Keyword(text, volume, difficulty, urls)
    return list(found.values())


def load_pages(path: str | Path) -> list[tuple[str, str]]:
    return [(row["url"], row["title"]) for row in _rows(path, "url", "title")]
