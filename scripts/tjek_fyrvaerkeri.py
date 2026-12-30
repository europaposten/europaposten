#!/usr/bin/env python3
"""Faktatjek af fyrværkerihistorien (story: fyrvaerkeri-eu-2026) i alle 27 udgaver.

Tjekker frontmatter, nøgletal mod SWD(2025) 268, det delte stockfoto, kildelinks i brødteksten
og at der ikke er nyhedsbrev, "Læs i andre lande"-blok, krydshenvisning til andre udgaver
eller rettelsesnote. Med --links tjekkes også HTTP-status for alle kilde-URL'er.

Kør: python3 scripts/tjek_fyrvaerkeri.py [--links]
"""
from __future__ import annotations

import glob
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build  # noqa: E402
from euro_post.editions import EDITION_BY_CC  # noqa: E402
from euro_post.story_files import is_overlay, merge_overlay  # noqa: E402

STORY = "fyrvaerkeri-eu-2026"
PHOTO = "fyrvaerkeri-stockfoto.jpg"
PHOTOGRAPHER = "Craig Adderley"
LICENSE = "Pexels License"
LICENSE_URL = "https://www.pexels.com/license/"
SOURCE = "https://www.pexels.com/photo/fireworks-display-1503520/"
# SWD(2025) 268: import ca. 407 mio. euro (2024); 60 Safety Gate-indberetninger (2024),
# det højeste antal siden 2015; 58,3 % (233 af 400) ikke-konforme i ICSMS-kontrol.
FIGURES = ("407", "58")
FORBIDDEN = (
    r"nyhedsbrev", r"newsletter", r"Læs i andre lande", r"andre lande",
    r"øvrige 26 udgaver", r"other 26 editions", r"übrigen 26 Ausgaben", r"26 autres éditions",
    r"andere 26 edities", r'class="corrections"', r'id="rettelser"',
)
EDITION_CCS = {e["cc"] for e in (lambda d: d["editions"] if isinstance(d, dict) else d)(json.loads((ROOT / "editions/editions.json").read_text(encoding="utf-8")))}
SECTIONS = {"politik", "oekonomi", "migration", "klima-miljoe", "forsvar", "bag-facaden"}


def articles() -> list[Path]:
    files = [Path(p) for p in glob.glob(str(ROOT / "content/artikler/*.md"))]
    files += [Path(p) for p in glob.glob(str(ROOT / "content/euro-post/*/artikler/*.md"))]
    return sorted(f for f in files if f"story: {STORY}" in f.read_text(encoding="utf-8") or f'story: "{STORY}"' in f.read_text(encoding="utf-8"))


def check_url(url: str) -> str:
    import urllib.request
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            final = r.geturl()
            code = r.status
    except urllib.error.HTTPError as e:
        return f"{e.code}"
    except Exception as e:  # timeout, DNS
        return f"fejl {type(e).__name__}"
    # En dyb URL, der ender på forsiden, er reelt død.
    from urllib.parse import urlparse
    if urlparse(url).path.strip("/") and not urlparse(final).path.strip("/"):
        return f"{code} -> forside ({final})"
    return str(code)


def main() -> int:
    links = "--links" in sys.argv
    errors: list[str] = []
    files = articles()
    editions = set()
    urls: dict[str, str] = {}
    if not (ROOT / "content/billeder" / PHOTO).is_file():
        errors.append(f"Stockfoto mangler: content/billeder/{PHOTO}")
    for f in files:
        text = f.read_text(encoding="utf-8")
        meta, body = build.parse_front_matter(text, f)
        cc = f.parts[-3] if "euro-post" in f.parts else "dk"
        if cc != "dk" and is_overlay(meta):
            # Overlay: tjek den flettede artikel (historiefil + overlay), som den udgives.
            meta, body, _story = merge_overlay(meta, body, EDITION_BY_CC[cc], f)
        name = f"{cc}/{f.name}"
        if cc != "dk" and cc not in EDITION_CCS:
            errors.append(f"{name}: mappen content/euro-post/{cc} er ikke en udgave, så artiklen bliver ikke udgivet")
        editions.add(cc)
        for req in ("title", "date", "summary", "section", "slug", "story", "scope"):
            if not str(meta.get(req, "")).strip():
                errors.append(f"{name}: mangler {req}")
        if cc != "dk":
            for req in ("edition", "country", "lang"):
                if not str(meta.get(req, "")).strip():
                    errors.append(f"{name}: mangler {req}")
        if meta.get("scope") != "eu":
            errors.append(f"{name}: scope skal være eu for en historie i flere udgaver (er {meta.get('scope')!r})")
        if meta.get("section") not in SECTIONS:
            errors.append(f"{name}: ukendt sektion {meta.get('section')!r}")
        if meta.get("illustration") != PHOTO:
            errors.append(f"{name}: illustration skal være {PHOTO} (er {meta.get('illustration')!r})")
        cap = str(meta.get("illustration_caption", ""))
        if "F1" not in cap or "18" not in cap:
            errors.append(f"{name}: billedteksten henviser ikke til kategori-tabellen i teksten")
        if not str(meta.get("illustration_alt", "")).strip():
            errors.append(f"{name}: illustration_alt mangler")
        for key, expected in (("illustration_photographer", PHOTOGRAPHER), ("illustration_license", LICENSE), ("illustration_license_url", LICENSE_URL), ("illustration_source", SOURCE)):
            if meta.get(key) != expected:
                errors.append(f"{name}: {key} skal være {expected!r} (er {meta.get(key)!r})")
        credit = str(meta.get("illustration_credit", ""))
        if PHOTOGRAPHER not in credit or "Pexels" not in credit:
            errors.append(f"{name}: illustration_credit krediterer ikke fotografen/Pexels")
        if "407" not in body:
            errors.append(f"{name}: nøgletal 407 (mio. euro import 2024) mangler")
        if "58" in body and not re.search(r"58[.,]3", body):
            errors.append(f"{name}: 58,3 % er gengivet forkert")
        if re.search(r"\b60\b", body) and "2015" not in body:
            errors.append(f"{name}: 60 Safety Gate-indberetninger skal angives som højeste antal siden 2015")
        srcs = [build.parse_source(s) for s in meta.get("sources", []) or []]
        if len(srcs) < 2:
            errors.append(f"{name}: færre end to kilder")
        for title, url in srcs:
            if not url.startswith("http") or title.startswith('"') or url.endswith('"'):
                errors.append(f"{name}: kilde i forkert format: {title} | {url}")
            elif url not in body:
                errors.append(f"{name}: kilden {url} er ikke linket i brødteksten")
            urls[url] = name
        for pat in FORBIDDEN:
            if re.search(pat, body, re.I):
                errors.append(f"{name}: indeholder {pat!r}")
        if meta.get("rettelser"):
            errors.append(f"{name}: har rettelsesnote")
    if len(editions) != 27:
        errors.append(f"historien findes i {len(editions)} udgaver, forventet 27: {sorted(editions)}")
    if links:
        for url, name in sorted(urls.items()):
            res = check_url(url)
            # EUR-Lex svarer 202 til automatiske klienter (bot-kontrol); 403 betyder blokeret bot, ikke død side.
            ok = res.startswith(("200", "202", "403"))
            print(f"{'OK ' if ok else 'FEJL'} {res} {name} {url}")
            if not ok:
                errors.append(f"{name}: {url} svarer {res}")
    for e in errors:
        print("FEJL:", e)
    print(f"{len(files)} artikler, {len(editions)} udgaver, {len(errors)} fejl")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
