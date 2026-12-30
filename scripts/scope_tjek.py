#!/usr/bin/env python3
"""Tjek at artikler har gyldigt scope, og at nye artikler angiver det.

Kør: python3 scripts/scope_tjek.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import build  # noqa: E402
from euro_post.articles import load_all_articles, load_edition_articles  # noqa: E402
from euro_post.editions import EDITION_BY_CC  # noqa: E402
from euro_post.stories import validate_story_clusters  # noqa: E402


def main() -> int:
    site, sections = build.load_config()
    arts = build.load_articles(sections, include_drafts=True)
    for a in arts:
        if a.scope not in ("eu", "national"):
            print(f"{a.path.name}: ugyldig scope", file=sys.stderr)
            return 1
    by_cc = {cc: load_edition_articles(ed, include_drafts=True) for cc, ed in EDITION_BY_CC.items()}
    validate_story_clusters(by_cc)
    published = load_all_articles()
    n_eu = sum(1 for arts in published.values() for a in arts if a.scope == "eu")
    print(f"Scope OK: {len(arts)} danske artikler, {n_eu} EU-versioner i The Euro Post")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
