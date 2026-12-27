from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict

from . import __version__, cluster, gaps, load_keywords, load_pages, match_pages


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="keyntry", description="Group keywords by topic and intent.")
    parser.add_argument("keywords", help="CSV with keyword and volume; difficulty and urls are optional")
    parser.add_argument("--pages", help="CSV with url and title of your existing pages, to find gaps")
    parser.add_argument("--threshold", type=float, default=0.5,
                        help="0 to 1; higher makes smaller topics (default 0.5)")
    parser.add_argument("--top", type=int, default=10, help="topics to show (default 10)")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--version", action="version", version=__version__)
    args = parser.parse_args(argv)
    try:
        keywords = load_keywords(args.keywords)
        pages = load_pages(args.pages) if args.pages else []
    except (OSError, ValueError) as error:
        print(f"keyntry: {error}", file=sys.stderr)
        return 1
    topics = cluster(keywords, threshold=args.threshold)
    match_pages(topics, pages, keywords)
    if args.json:
        print(json.dumps([asdict(t) for t in topics], indent=2, ensure_ascii=False, default=sorted))
        return 0

    print(f"{len(keywords)} keywords -> {len(topics)} topics -> {sum(len(t.plans) for t in topics)} pages\n")
    for topic in topics[:args.top]:
        print(f"{topic.name}  ({topic.volume:,}/month)")
        for plan in topic.plans:
            status = "" if not args.pages else f"  -> {plan.covered_by}" if plan.covered_by else "  -> no page yet"
            print(f"  {plan.intent:<14}{plan.volume:>7,}{status}")
            print(f"    {', '.join(k.text for k in plan.keywords)}")
    if args.pages:
        print("\nWrite next")
        for number, (_, plan) in enumerate(gaps(topics)[:5], 1):
            print(f"  {number}. {plan.keywords[0].text} ({plan.intent}, {plan.volume:,}/month)")
    return 0
