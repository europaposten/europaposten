#!/usr/bin/env python3
"""Open, update or close the single overvaagning issue from monitor results."""
from __future__ import annotations

import argparse
import json
import os
import urllib.error
import urllib.request
from pathlib import Path

LABEL = "overvaagning"
TITLE = "[overvågning] theeuropost.eu"


def api(method: str, url: str, token: str, payload=None):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "TheEuroPostMonitor",
        "X-GitHub-Api-Version": "2022-11-28",
    })
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = resp.read()
            return resp.status, json.loads(body) if body else {}
    except urllib.error.HTTPError as exc:
        body = exc.read()
        try:
            parsed = json.loads(body) if body else {}
        except Exception:
            parsed = {"message": body.decode("utf-8", "replace")}
        return exc.code, parsed


def ensure_label(repo: str, token: str) -> None:
    status, _ = api("GET", f"https://api.github.com/repos/{repo}/labels/{LABEL}", token)
    if status == 404:
        api("POST", f"https://api.github.com/repos/{repo}/labels", token, {
            "name": LABEL, "color": "0e8a16", "description": "Ugentlig overvågning af theeuropost.eu",
        })


def find_issue(repo: str, token: str) -> dict | None:
    status, items = api("GET", f"https://api.github.com/repos/{repo}/issues?labels={LABEL}&state=all&per_page=20", token)
    if status != 200 or not isinstance(items, list):
        return None
    for item in items:
        if item.get("title") == TITLE:
            return item
    return items[0] if items else None


def render_body(links: dict, lighthouse: dict) -> str:
    lines = ["Ugentlig teknisk overvågning af https://theeuropost.eu.", ""]
    lines.append(f"- Sider i sitemap: {links.get('pages', 0)}")
    lines.append(f"- Tjekkede URL'er: {links.get('checked_urls', 0)}")
    lines.append(f"- Ødelagte interne links: {len(links.get('broken_internal') or [])}")
    lines.append(f"- Ødelagte eksterne links: {len(links.get('broken_external') or [])}")
    lines.append(f"- Advarsler (403/429 eksternt): {len(links.get('warnings') or [])}")
    lines.append("")
    for title, key in (("Interne fejl", "broken_internal"), ("Eksterne fejl", "broken_external"), ("Advarsler", "warnings")):
        rows = links.get(key) or []
        if not rows:
            continue
        lines.append(f"## {title}")
        for row in rows[:40]:
            lines.append(f"- {row.get('status')} {row.get('url')} (fra {row.get('page')})")
        lines.append("")
    lines.append("## Lighthouse (mobil)")
    for row in lighthouse.get("results") or []:
        s = row.get("scores") or {}
        lines.append(
            f"- {row.get('url')}: performance {s.get('performance')}, "
            f"accessibility {s.get('accessibility')}, SEO {s.get('seo')}"
            + (" (noindex)" if row.get("noindex") else "")
        )
    for row in lighthouse.get("failed") or []:
        if row.get("error"):
            lines.append(f"- Mangler rapport: {row.get('url')} ({row['error']})")
    lines.append("")
    lines.append("Budget: performance ≥ 85, accessibility ≥ 95, SEO = 100 på indekserbare sider.")
    return "\n".join(lines) + "\n"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--links", default="overvaagning-links.json")
    p.add_argument("--lighthouse", default="overvaagning-lighthouse.json")
    p.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", "europaposten/europaposten"))
    args = p.parse_args()
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        raise SystemExit("GITHUB_TOKEN mangler")
    links = json.loads(Path(args.links).read_text(encoding="utf-8")) if Path(args.links).exists() else {}
    lighthouse = json.loads(Path(args.lighthouse).read_text(encoding="utf-8")) if Path(args.lighthouse).exists() else {}
    failed = bool(links.get("broken_internal") or links.get("broken_external") or lighthouse.get("failed"))
    ensure_label(args.repo, token)
    issue = find_issue(args.repo, token)
    body = render_body(links, lighthouse)
    if failed:
        if issue:
            api("PATCH", issue["url"], token, {"title": TITLE, "body": body, "state": "open", "labels": [LABEL]})
            api("POST", issue["comments_url"], token, {"body": "Overvågningen fejlede igen. Se den opdaterede beskrivelse."})
        else:
            api("POST", f"https://api.github.com/repos/{args.repo}/issues", token, {
                "title": TITLE, "body": body, "labels": [LABEL],
            })
        raise SystemExit(1)
    if issue and issue.get("state") == "open":
        api("POST", issue["comments_url"], token, {"body": "Overvågningen er grøn. Lukker issuet."})
        api("PATCH", issue["url"], token, {"state": "closed", "body": body})
    print("green" if not failed else "failed")


if __name__ == "__main__":
    main()
