"""Shared story id, scope, cross-edition links and hreflang for one story in 27 editions."""
from __future__ import annotations

import datetime as dt
import re
from pathlib import Path

from .editions import EDITIONS, SITE

ROOT = Path(__file__).resolve().parent.parent
DK_PRIMARY = "https://europaposten.dk"
EURO_POST = SITE["base_url"].rstrip("/")
STORY_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SCOPES = ("eu", "national")
# Articles dated on or after this day must declare scope. Older files may omit it.
SCOPE_REQUIRED_FROM = dt.date(2026, 12, 31)

# Paths that exist on europaposten.dk and are mirrored under theeuropost.eu/dk/.
DK_COUNTERPART_PAGES = {
    "",
    "arkiv/",
    "data/",
    "soeg/",
    "om-os/",
    "redaktion-og-metode/",
    "redaktionelle-retningslinjer/",
    "saadan-bruger-vi-ai/",
    "rettelser-og-klager/",
    "privatlivspolitik/",
    "vilkaar/",
}


def parse_story(meta: dict, path: Path) -> str:
    raw = str(meta.get("story") or "").strip()
    if not raw:
        return ""
    if not STORY_RE.fullmatch(raw):
        raise ValueError(f"{path.name}: story skal være et slug med små bogstaver, tal og bindestreger")
    return raw


def parse_scope(meta: dict, path: Path, date, story: str) -> str:
    raw = str(meta.get("scope") or "").strip().lower()
    if raw:
        if raw not in SCOPES:
            raise ValueError(f"{path.name}: scope skal være 'eu' eller 'national'")
        return raw
    day = date.date() if hasattr(date, "date") else date
    if day >= SCOPE_REQUIRED_FROM:
        raise ValueError(f"{path.name}: nye artikler skal have scope: eu eller scope: national")
    return "eu" if story else "national"


def dk_has_counterpart(page_path: str) -> bool:
    path = page_path or ""
    if path in DK_COUNTERPART_PAGES:
        return True
    return path.startswith(("sektion/", "artikler/"))


def dk_primary_url(page_path: str, *, article_type: str = "") -> str:
    path = (page_path or "").strip("/")
    if article_type == "kronik" and path.startswith("artikler/"):
        path = "kronik/" + path[len("artikler/"):]
    return f"{DK_PRIMARY}/{path}/" if path else f"{DK_PRIMARY}/"


def public_article_url(edition: dict, article) -> str:
    """Canonical public URL. Danish stories live on europaposten.dk."""
    if edition["cc"] == "dk":
        return dk_primary_url(article.url, article_type=getattr(article, "type", "") or "")
    return f"{EURO_POST}/{edition['cc']}/{article.url}"


def story_versions(articles_by_cc: dict, story: str) -> list[tuple[dict, object]]:
    if not story:
        return []
    found = []
    by_cc = {e["cc"]: e for e in EDITIONS}
    for cc, arts in articles_by_cc.items():
        edition = by_cc.get(cc)
        if not edition:
            continue
        for article in arts:
            if getattr(article, "story", "") == story and getattr(article, "scope", "") == "eu":
                found.append((edition, article))
                break
    found.sort(key=lambda item: item[0]["cc"])
    return found


def other_country_links(articles_by_cc: dict, story: str, current_cc: str) -> list[tuple[dict, object, str]]:
    links = []
    for edition, article in story_versions(articles_by_cc, story):
        if edition["cc"] == current_cc:
            continue
        links.append((edition, article, public_article_url(edition, article)))
    return links


def other_countries_html(links: list[tuple[dict, object, str]], heading: str, esc) -> str:
    if not links:
        return ""
    items = []
    for edition, article, href in links:
        items.append(
            f'<li><a href="{esc(href)}" hreflang="{esc(edition["hreflang"])}">'
            f'{esc(edition["name"])}</a>'
            f'<span class="other-country-title">{esc(article.title)}</span></li>'
        )
    return (
        f'<nav class="other-countries" aria-label="{heading}">'
        f"<h2>{heading}</h2><ul>{''.join(items)}</ul></nav>"
    )


def story_hreflang_pairs(articles_by_cc: dict, story: str) -> list[tuple[str, str]]:
    """(hreflang, canonical url) for every published version of a story."""
    pairs = []
    for edition, article in story_versions(articles_by_cc, story):
        href = public_article_url(edition, article)
        pairs.append((edition["hreflang"], href))
        if edition["cc"] == "dk":
            pairs.append(("da", href))
    return pairs


def story_hreflang_html(articles_by_cc: dict, story: str, esc) -> str:
    pairs = story_hreflang_pairs(articles_by_cc, story)
    if len(pairs) < 2:
        return ""
    links = [f'<link rel="alternate" hreflang="{code}" href="{esc(href)}">' for code, href in pairs]
    links.append(f'<link rel="alternate" hreflang="x-default" href="{esc(EURO_POST + "/")}">')
    return "\n".join(links)


def sitemap_hreflang_xml(articles_by_cc: dict, story: str, esc) -> str:
    pairs = story_hreflang_pairs(articles_by_cc, story)
    if len(pairs) < 2:
        return ""
    parts = [
        f'<xhtml:link rel="alternate" hreflang="{code}" href="{esc(href)}"/>'
        for code, href in pairs
    ]
    parts.append(f'<xhtml:link rel="alternate" hreflang="x-default" href="{esc(EURO_POST + "/")}"/>')
    return "".join(parts)


def validate_story_clusters(articles_by_cc: dict) -> None:
    """A story id used in more than one edition must be scope eu in each of them."""
    by_story: dict[str, list[tuple[str, object]]] = {}
    for cc, arts in articles_by_cc.items():
        for article in arts:
            story = getattr(article, "story", "")
            if story:
                by_story.setdefault(story, []).append((cc, article))
    for story, items in by_story.items():
        countries = {cc for cc, _ in items}
        if len(countries) < 2:
            continue
        for cc, article in items:
            if getattr(article, "scope", "") != "eu":
                name = getattr(getattr(article, "path", None), "name", story)
                raise ValueError(
                    f"{name}: story '{story}' findes i flere udgaver og skal have scope: eu"
                )
