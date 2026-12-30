#!/usr/bin/env python3
"""Opret en ny pan-EU-historie med fælles historiefil og overlay-kladde pr. udgave.

Kør:
  python3 scripts/ny_historie.py <story-id> --editions all
  python3 scripts/ny_historie.py <story-id> --editions de,fr,pl --date 2027-01-05

Skriver:
  content/euro-post/stories/<story-id>/story.md          fælles fakta, kilder, billede/graf
  content/euro-post/<cc>/artikler/<dato>-<story-id>-<cc>.md   overlay-kladde (draft: ja) med
                                                          lokal rubrik, indledning og en
                                                          "Lokal vinkel"-sektion, der skal udfyldes
  content/euro-post/stories/<story-id>/dk.md             kladde til den danske udgave, som skrives
                                                          som almindelig artikel i content/artikler/

Eksisterende filer overskrives ikke (brug --force).
"""
from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from euro_post.editions import EDITION_BY_CC  # noqa: E402
from euro_post.stories import STORY_RE  # noqa: E402

CONTENT = ROOT / "content" / "euro-post"

STORY_TEMPLATE = """---
story: {sid}
date: {day}
section: politik
type: Nyhed
scope: eu
draft: ja
editions: {editions}
# Fælles billede eller graf for alle udgaver (ligger i content/billeder/):
# illustration: ""
# illustration_credit: ""
# Billedtekst og alt-tekst pr. udgave (cc) eller sprog (lang), fx:
# illustration_caption.de: ""
# illustration_alt.de: ""
# Valgfri SVG-skabelon i denne mappe med {{{{pladsholdere}}}}, tekster pr. sprog:
# illustration_template: graf.svg
# svg.en.label.title: ""
# svg.de.label.title: ""
# Fælles EU-kilder. sources.<cc> eller sources.<lang> giver en oversat kildeliste:
sources:
  - Navn på EU-kilde | https://
---

<!-- Valgfri fælles tekst på engelsk, fx en tabel. Den udgives aldrig alene som
     artikel i en udgave. Et overlay kan indsætte den med {{story}}. -->
"""

OVERLAY_TEMPLATE = """---
story: {sid}
title: "TODO: lokal rubrik på {lang}"
summary: "TODO: lokal indledning på {lang}"
slug: {slug}
draft: ja
sources:
  - TODO: lokal kilde ({country}) | https://
---

**TODO: by.** TODO: lokal indledning med den nationale vinkel.

## Lokal vinkel

TODO: skriv mindst ét substantielt lokalt afsnit om {country}: nationale regler,
myndigheder, lokale konsekvenser, national debat eller aktører. Oversæt ikke bare
den fælles tekst, og nøjes ikke med at skifte tal ud.

**TODO: kilder:** [TODO: lokal kilde](https://)
"""

DK_NOTE = """---
# Kladde til den danske udgave af {sid}.
# Danmark spejler europaposten.dk, så den danske artikel skrives som almindelig
# artikel i content/artikler/ med story: {sid} og scope: eu. Den flettes ikke
# med historiefilen, så den skal selv have billede, kilder og dato.
---
"""


def parse_editions(value: str) -> list[str]:
    value = (value or "all").strip().lower()
    if value in ("all", "alle"):
        return list(EDITION_BY_CC)
    ccs = [x.strip() for x in value.split(",") if x.strip()]
    unknown = [cc for cc in ccs if cc not in EDITION_BY_CC]
    if unknown:
        raise SystemExit("ukendte udgaver: " + ", ".join(unknown))
    return ccs


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Opret historiefil og overlay-kladder til en pan-EU-historie")
    parser.add_argument("story_id")
    parser.add_argument("--editions", default="all", help="'all' eller kommaseparerede landekoder, fx de,fr,pl")
    parser.add_argument("--date", default=date.today().isoformat())
    parser.add_argument("--force", action="store_true", help="Overskriv eksisterende filer")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    sid = args.story_id.strip()
    if not STORY_RE.fullmatch(sid):
        raise SystemExit("story-id skal være små bogstaver, tal og bindestreger")
    ccs = parse_editions(args.editions)
    editions_value = "all" if set(ccs) == set(EDITION_BY_CC) else ", ".join(ccs)
    files: list[tuple[Path, str]] = []
    sdir = CONTENT / "stories" / sid
    files.append((sdir / "story.md", STORY_TEMPLATE.format(sid=sid, day=args.date, editions=editions_value)))
    for cc in ccs:
        ed = EDITION_BY_CC[cc]
        if cc == "dk":
            files.append((sdir / "dk.md", DK_NOTE.format(sid=sid)))
            continue
        slug = f"{sid}-{cc}"
        files.append((
            CONTENT / cc / "artikler" / f"{args.date}-{slug}.md",
            OVERLAY_TEMPLATE.format(sid=sid, slug=slug, lang=ed["lang"], country=ed["country_name"]),
        ))
    for path, text in files:
        rel = path.relative_to(ROOT)
        if path.exists() and not args.force:
            print(f"Springer over (findes): {rel}")
            continue
        if args.dry_run:
            print(f"Ville skrive {rel}")
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        print(f"Skrev {rel}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
