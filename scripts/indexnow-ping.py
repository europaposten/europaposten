#!/usr/bin/env python3
"""Ping IndexNow (Bing, Yandex m.fl.) kun med de sider, der er ændret.

Bing anbefaler ikke at sende store batches. Derfor:
  indexnow-ping.py --changed <git-range>   artikler ændret i range (fx "før..efter") + forsiden, i små grupper
  indexnow-ping.py URL [URL ...]           præcis de angivne URL'er, i små grupper
  indexnow-ping.py --all                   hele sitemap (kun manuelt, fx efter stor ombygning), i små grupper
Uden argumenter pinges kun forsiden.

Fejler ikke bygningen: ved HTTP-fejl afsluttes med en advarsel og exit 1,
så GitHub Actions kan sætte continue-on-error på trinnet.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOST = "europaposten.dk"
ENDPOINT = "https://api.indexnow.org/indexnow"
SITEMAP_NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}


def find_key_file() -> Path:
    files = sorted((ROOT / "indexnow").glob("*.txt"))
    if not files:
        raise SystemExit("Ingen IndexNow-nøgle i indexnow/*.txt")
    return files[0]


def urls_from_sitemap() -> list[str]:
    local = ROOT / "public" / "sitemap.xml"
    if local.exists():
        tree = ET.parse(local)
    else:
        with urllib.request.urlopen(f"https://{HOST}/sitemap.xml", timeout=30) as r:
            tree = ET.parse(r)
    urls = [el.text.strip() for el in tree.findall(".//sm:loc", SITEMAP_NS) if el.text]
    if not urls:
        urls = [el.text.strip() for el in tree.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc") if el.text]
    if not urls:
        raise SystemExit("Ingen URL'er i sitemap.xml")
    return urls


def submit(key: str, urls: list[str]) -> int:
    body = json.dumps(
        {"host": HOST, "key": key, "keyLocation": f"https://{HOST}/{key}.txt", "urlList": urls},
        ensure_ascii=False,
    ).encode("utf-8")
    req = urllib.request.Request(
        ENDPOINT,
        data=body,
        method="POST",
        headers={"Content-Type": "application/json; charset=utf-8"},
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            status = r.status
            print(f"IndexNow {status}, {len(urls)} URL'er")
            return 0 if status in (200, 202) else 1
    except urllib.error.HTTPError as e:
        print(f"IndexNow HTTP {e.code}: {e.read()[:500]!r}", file=sys.stderr)
        return 1


GRUPPE = 10  # højst så mange URL'er pr. kald


def changed_urls(rng: str) -> list[str]:
    """Forside + de artikler (ikke kladder), hvis .md-fil er tilføjet/ændret i git-range."""
    try:
        out = subprocess.run(["git", "diff", "--name-only", "--diff-filter=AM", rng, "--", "content/artikler"],
                             cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return [f"https://{HOST}/"]
    urls = [f"https://{HOST}/"]
    for f in out:
        p = ROOT / f
        if not p.exists():
            continue
        t = p.read_text(encoding="utf-8")
        head = t.split("---")[1] if t.startswith("---") else ""
        if re.search(r"^draft:\s*(ja|yes|true)\s*$", head, re.M | re.I):
            continue
        m = re.search(r"^slug:\s*[\"']?([^\"'\n]+?)[\"']?\s*$", head, re.M)
        slug = m.group(1) if m else re.sub(r"^\d{4}-\d{2}-\d{2}-", "", p.stem)
        urls.append(f"https://{HOST}/artikler/{slug}/")
    return urls


def main() -> int:
    key_path = find_key_file()
    key = key_path.read_text(encoding="utf-8").strip()
    args = sys.argv[1:]
    if args[:1] == ["--all"]:
        urls = urls_from_sitemap()
    elif args[:1] == ["--changed"] and len(args) > 1:
        urls = changed_urls(args[1])
    else:
        urls = [u for u in args if u] or [f"https://{HOST}/"]
    rc = 0
    for i in range(0, len(urls), GRUPPE):
        if i:
            time.sleep(2)
        rc |= submit(key, urls[i:i + GRUPPE])
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
