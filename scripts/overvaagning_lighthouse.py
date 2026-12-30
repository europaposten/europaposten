#!/usr/bin/env python3
"""Pick Lighthouse URLs and judge mobile budgets for The Euro Post."""
from __future__ import annotations

import argparse
import json
import re
import urllib.request
from pathlib import Path
from xml.etree import ElementTree as ET

UA = "TheEuroPostMonitor/1.0 (+https://theeuropost.eu/)"
NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8", "replace")


def sitemap_urls(base: str) -> list[str]:
    xml = fetch(base.rstrip("/") + "/sitemap.xml")
    root = ET.fromstring(xml)
    locs = [el.text.strip() for el in root.findall(".//sm:loc", NS) if el.text]
    pages = []
    for loc in locs:
        if loc.endswith("sitemap.xml") and loc != base.rstrip("/") + "/sitemap.xml":
            try:
                child = ET.fromstring(fetch(loc))
            except Exception:
                continue
            pages.extend(el.text.strip() for el in child.findall(".//sm:loc", NS) if el.text)
        elif loc.endswith(".xml"):
            continue
        else:
            pages.append(loc)
    return pages


def pick_urls(base: str) -> dict:
    base = base.rstrip("/")
    pages = sitemap_urls(base)
    editions = []
    articles = []
    for url in pages:
        path = url[len(base):] if url.startswith(base) else url
        m = re.match(r"^/([a-z]{2})/$", path)
        if m:
            editions.append(url)
        if "/artikler/" in path:
            articles.append(url)
    # Prefer editions that are in the sitemap index (indexable / not thin).
    chosen_eds = editions[:3]
    if len(chosen_eds) < 3:
        for cc in ("dk", "de", "fr", "es", "pl"):
            cand = f"{base}/{cc}/"
            if cand not in chosen_eds:
                chosen_eds.append(cand)
            if len(chosen_eds) == 3:
                break
    chosen_arts = articles[:2]
    if len(chosen_arts) < 2:
        # Fall back to known live fronts if the sitemap is thin-filtered.
        html = fetch(base + "/dk/")
        found = re.findall(r'href="(/dk/artikler/[^"]+/)"', html)
        for href in found:
            url = base + href
            if url not in chosen_arts:
                chosen_arts.append(url)
            if len(chosen_arts) == 2:
                break
    urls = [base + "/"] + chosen_eds[:3] + chosen_arts[:2]
    return {"urls": urls, "editions": chosen_eds[:3], "articles": chosen_arts[:2]}


def judge(report_dir: Path, urls: list[str]) -> dict:
    results = []
    failed = []
    for url in urls:
        # LHCI writes one JSON per run; match by requestedUrl.
        match = None
        for path in report_dir.glob("*.json"):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except Exception:
                continue
            requested = data.get("requestedUrl") or data.get("finalUrl") or ""
            if requested.rstrip("/") == url.rstrip("/") or requested == url:
                match = data
                break
        if not match:
            failed.append({"url": url, "error": "missing lighthouse report"})
            continue
        cats = match.get("categories") or {}
        scores = {
            "performance": round((cats.get("performance") or {}).get("score") or 0, 2),
            "accessibility": round((cats.get("accessibility") or {}).get("score") or 0, 2),
            "seo": round((cats.get("seo") or {}).get("score") or 0, 2),
        }
        html_noindex = False
        try:
            html_noindex = 'name="robots" content="noindex' in fetch(url)
        except Exception:
            pass
        seo_ok = scores["seo"] >= 1.0 or (html_noindex and scores["seo"] >= 0.6)
        ok = scores["performance"] >= 0.85 and scores["accessibility"] >= 0.95 and seo_ok
        rec = {"url": url, "scores": scores, "noindex": html_noindex, "ok": ok}
        results.append(rec)
        if not ok:
            failed.append(rec)
    return {"results": results, "failed": failed}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--base", default="https://theeuropost.eu")
    p.add_argument("--pick-out", default="lighthouse-urls.json")
    p.add_argument("--reports", default="")
    p.add_argument("--judge-out", default="overvaagning-lighthouse.json")
    args = p.parse_args()
    if args.reports:
        urls = json.loads(Path(args.pick_out).read_text(encoding="utf-8"))["urls"]
        judged = judge(Path(args.reports), urls)
        Path(args.judge_out).write_text(json.dumps(judged, indent=2), encoding="utf-8")
        print(json.dumps({"failed": len(judged["failed"])}))
        if judged["failed"]:
            raise SystemExit(1)
        return
    picked = pick_urls(args.base)
    Path(args.pick_out).write_text(json.dumps(picked, indent=2), encoding="utf-8")
    print("\n".join(picked["urls"]))


if __name__ == "__main__":
    main()
