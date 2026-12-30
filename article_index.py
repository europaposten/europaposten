"""Machine-readable article indexes for The Euro Post and europaposten.dk."""
from __future__ import annotations

import json
from pathlib import Path

from euro_post.editions import EDITIONS, SITE
from euro_post.stories import public_article_url

EURO_BASE = SITE["base_url"].rstrip("/")
DK_BASE = "https://europaposten.dk"
MCP_URL = "https://mcp.theeuropost.eu/mcp"


def _iso(value) -> str | None:
    if value is None:
        return None
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return str(value)


def _sources(article) -> list[dict]:
    out = []
    for item in getattr(article, "sources", []) or []:
        if isinstance(item, (list, tuple)) and len(item) >= 2:
            out.append({"title": item[0], "url": item[1]})
        elif isinstance(item, dict):
            out.append({"title": item.get("title") or "", "url": item.get("url") or ""})
    return out


def _corrections(article) -> list[dict]:
    out = []
    for item in getattr(article, "corrections", []) or []:
        if isinstance(item, (list, tuple)) and len(item) >= 2:
            out.append({"date": item[0], "note": item[1]})
    return out


def index_record(article, *, cc: str, edition_name: str, lang: str, country: str, canonical: str) -> dict:
    return {
        "title": article.title,
        "summary": article.summary,
        "lang": lang,
        "country": country,
        "cc": cc,
        "edition": edition_name,
        "date": _iso(article.date),
        "updated": _iso(getattr(article, "updated", None)),
        "section": article.section,
        "section_name": getattr(article, "section_name", article.section),
        "tags": [article.section],
        "type": getattr(article, "type", "") or "",
        "scope": getattr(article, "scope", "") or "",
        "story": getattr(article, "story", "") or "",
        "slug": article.slug,
        "url": canonical,
        "canonical": canonical,
        "sources": _sources(article),
    }


def full_record(article, **kwargs) -> dict:
    rec = index_record(article, **kwargs)
    rec.update({
        "author": getattr(article, "author", "") or "",
        "description": getattr(article, "description", "") or "",
        "body": getattr(article, "body_md", "") or "",
        "corrections": _corrections(article),
        "kicker": getattr(article, "kicker", "") or "",
    })
    return rec


def dumps(data) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(dumps(data), encoding="utf-8")


def euro_canonical(edition: dict, article) -> str:
    return public_article_url(edition, article)


def dk_canonical(article) -> str:
    path = article.url.strip("/")
    if getattr(article, "type", "") == "kronik" and path.startswith("artikler/"):
        path = "kronik/" + path[len("artikler/"):]
    return f"{DK_BASE}/{path}/"


def editions_payload() -> dict:
    editions = []
    for ed in EDITIONS:
        editions.append({
            "cc": ed["cc"],
            "country": ed["country"],
            "lang": ed["lang"],
            "name": ed["name"],
            "country_name": ed["country_name"],
            "language_name": ed["language_name"],
            "url": f"{EURO_BASE}/{ed['cc']}/",
            "canonical": DK_BASE + "/" if ed["cc"] == "dk" else f"{EURO_BASE}/{ed['cc']}/",
            "articles": f"{EURO_BASE}/{ed['cc']}/articles.json",
            "llms": f"{EURO_BASE}/{ed['cc']}/llms.txt",
        })
    return {
        "site": SITE["name"],
        "hub": EURO_BASE + "/",
        "mcp": MCP_URL,
        "editions": editions,
    }


def write_euro_post_indexes(out: Path, articles_by_cc: dict) -> None:
    combined = []
    for ed in EDITIONS:
        arts = articles_by_cc.get(ed["cc"], [])
        edition_items = []
        for article in arts:
            canonical = euro_canonical(ed, article)
            rec = index_record(
                article, cc=ed["cc"], edition_name=ed["name"],
                lang=ed["lang"], country=ed["country"], canonical=canonical,
            )
            edition_items.append(rec)
            combined.append(rec)
            write_json(
                out / "api" / "article" / ed["cc"] / f"{article.slug}.json",
                full_record(
                    article, cc=ed["cc"], edition_name=ed["name"],
                    lang=ed["lang"], country=ed["country"], canonical=canonical,
                ),
            )
        write_json(out / ed["cc"] / "articles.json", {
            "edition": ed["name"],
            "cc": ed["cc"],
            "country": ed["country"],
            "lang": ed["lang"],
            "url": f"{EURO_BASE}/{ed['cc']}/",
            "articles": edition_items,
        })
    combined.sort(key=lambda r: r["date"] or "", reverse=True)
    write_json(out / "api" / "articles.json", {
        "site": SITE["name"],
        "hub": EURO_BASE + "/",
        "mcp": MCP_URL,
        "count": len(combined),
        "articles": combined,
    })
    write_json(out / "api" / "editions.json", editions_payload())


def write_dk_indexes(out: Path, site: dict, arts) -> None:
    items = []
    name = site.get("navn") or "Europaposten"
    for article in arts:
        canonical = dk_canonical(article)
        rec = index_record(
            article, cc="dk", edition_name=name,
            lang="da", country="DK", canonical=canonical,
        )
        items.append(rec)
        write_json(
            out / "api" / "article" / f"{article.slug}.json",
            full_record(
                article, cc="dk", edition_name=name,
                lang="da", country="DK", canonical=canonical,
            ),
        )
        write_json(
            out / "api" / "article" / "dk" / f"{article.slug}.json",
            full_record(
                article, cc="dk", edition_name=name,
                lang="da", country="DK", canonical=canonical,
            ),
        )
    write_json(out / "api" / "articles.json", {
        "site": name,
        "hub": DK_BASE + "/",
        "mcp": MCP_URL,
        "count": len(items),
        "articles": items,
    })
