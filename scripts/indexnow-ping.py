#!/usr/bin/env python3
"""Ping IndexNow (Bing, Yandex m.fl.) med URL'er fra sitemap eller kommandolinjen.

Fejler ikke bygningen: ved HTTP-fejl afsluttes med en advarsel og exit 1,
så GitHub Actions kan sætte continue-on-error på trinnet.
"""
from __future__ import annotations

import json
import sys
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


def main() -> int:
    key_path = find_key_file()
    key = key_path.read_text(encoding="utf-8").strip()
    urls = [u for u in sys.argv[1:] if u] or urls_from_sitemap()
    return submit(key, urls)


if __name__ == "__main__":
    raise SystemExit(main())
