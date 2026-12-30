#!/usr/bin/env python3
"""Crawl live theeuropost.eu sitemaps and report broken internal and external links."""
from __future__ import annotations

import argparse
import json
import re
import time
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlparse
from xml.etree import ElementTree as ET

UA = "TheEuroPostMonitor/1.0 (+https://theeuropost.eu/)"
SITEMAP_NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
SKIP_EXT = {".jpg", ".jpeg", ".png", ".webp", ".avif", ".svg", ".gif", ".css", ".js", ".xml", ".txt", ".json", ".ico", ".pdf"}


class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag != "a":
            return
        href = dict(attrs).get("href")
        if href:
            self.hrefs.append(href)


def fetch(url: str, timeout: int = 20) -> tuple[int, bytes, str]:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read(), resp.headers.get("Content-Type", "")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read() if exc.fp else b"", exc.headers.get("Content-Type", "") if exc.headers else ""
    except Exception:
        return 0, b"", ""


def sitemap_locs(xml_bytes: bytes) -> tuple[list[str], list[str]]:
    root = ET.fromstring(xml_bytes)
    tag = root.tag.rsplit("}", 1)[-1]
    locs = [el.text.strip() for el in root.findall(".//sm:loc", SITEMAP_NS) if el.text]
    if tag == "sitemapindex":
        return locs, []
    return [], locs


def collect_pages(start: str, delay: float) -> list[str]:
    seen_maps = set()
    pages = []
    queue = [start]
    while queue:
        sm = queue.pop(0)
        if sm in seen_maps:
            continue
        seen_maps.add(sm)
        status, body, _ = fetch(sm)
        time.sleep(delay)
        if status != 200:
            continue
        nested, urls = sitemap_locs(body)
        queue.extend(nested)
        pages.extend(urls)
    # unique, stable
    out = []
    seen = set()
    for url in pages:
        if url not in seen:
            seen.add(url)
            out.append(url)
    return out


def is_internal(url: str, host: str) -> bool:
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https") and parsed.netloc in (host, "www." + host)


def check_links(base: str, delay: float, max_pages: int | None = None) -> dict:
    host = urlparse(base).netloc
    pages = collect_pages(base.rstrip("/") + "/sitemap.xml", delay)
    if max_pages:
        pages = pages[:max_pages]
    broken_internal = []
    broken_external = []
    warnings = []
    checked = {}

    def status_of(url: str) -> int:
        if url not in checked:
            code, _, _ = fetch(url)
            checked[url] = code
            time.sleep(delay)
        return checked[url]

    for page in pages:
        code, body, ctype = fetch(page)
        time.sleep(delay)
        if code != 200:
            broken_internal.append({"page": page, "url": page, "status": code})
            continue
        if "html" not in ctype and not body.lstrip().startswith(b"<"):
            continue
        parser = LinkParser()
        try:
            parser.feed(body.decode("utf-8", "replace"))
        except Exception:
            continue
        for href in parser.hrefs:
            if href.startswith(("mailto:", "tel:", "javascript:", "#")):
                continue
            abs_url = urljoin(page, href)
            parsed = urlparse(abs_url)
            if parsed.scheme not in ("http", "https"):
                continue
            path = parsed.path.lower()
            if any(path.endswith(ext) for ext in SKIP_EXT):
                # still check internal assets lightly
                if not is_internal(abs_url, host):
                    continue
            st = status_of(abs_url.split("#", 1)[0])
            rec = {"page": page, "url": abs_url, "status": st}
            if is_internal(abs_url, host):
                if st == 0 or st >= 400:
                    broken_internal.append(rec)
            else:
                if st in (403, 429):
                    warnings.append(rec)
                elif st == 0 or st >= 400:
                    broken_external.append(rec)
    return {
        "pages": len(pages),
        "checked_urls": len(checked),
        "broken_internal": broken_internal,
        "broken_external": broken_external,
        "warnings": warnings,
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--base", default="https://theeuropost.eu")
    p.add_argument("--delay", type=float, default=0.4)
    p.add_argument("--max-pages", type=int, default=0)
    p.add_argument("--out", default="overvaagning-links.json")
    args = p.parse_args()
    report = check_links(args.base, args.delay, args.max_pages or None)
    Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in report.items()}))
    if report["broken_internal"] or report["broken_external"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
