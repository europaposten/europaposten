"""Edition choice for theeuropost.eu/. Only the root URL redirects.

Cookie overrides geo. Crawlers are not redirected. Edition subpages never redirect.
English/EU hub at / is the fallback.
"""
from __future__ import annotations

import re
from urllib.parse import parse_qs

from .editions import EDITION_BY_CC, EDITION_BY_COUNTRY, EDITIONS, SITE

COOKIE = SITE.get("cookie", "euro_post_edition")

# Language -> default edition when the visitor country is unknown or outside the EU.
LANG_DEFAULT_CC = {
    "de": "de",
    "fr": "fr",
    "nl": "nl",
    "el": "gr",
    "da": "dk",
    "sv": "se",
    "fi": "fi",
    "es": "es",
    "it": "it",
    "pt": "pt",
    "pl": "pl",
    "ro": "ro",
    "cs": "cz",
    "sk": "sk",
    "sl": "si",
    "hu": "hu",
    "bg": "bg",
    "hr": "hr",
    "et": "ee",
    "lv": "lv",
    "lt": "lt",
    "mt": "mt",
    "ga": "ie",
    "lb": "lu",
}

CRAWLER_RE = re.compile(
    r"(googlebot|google-inspectiontool|storebot-google|bingbot|bingpreview|slurp|"
    r"duckduckbot|baiduspider|yandex|facebookexternalhit|twitterbot|linkedinbot|"
    r"applebot|gptbot|chatgpt-user|oai-searchbot|claudebot|claude-searchbot|"
    r"claude-user|perplexitybot|perplexity-user|google-extended|applebot-extended|"
    r"bytespider|ccbot|anthropic|semrush|ahrefs|mj12bot|dotbot|petalbot|"
    r"ia_archiver|archive.org_bot|rogerbot|screaming frog)",
    re.I,
)


def is_crawler(user_agent: str | None) -> bool:
    return bool(user_agent and CRAWLER_RE.search(user_agent))


def parse_cookie(cookie_header: str | None, name: str = COOKIE) -> str | None:
    if not cookie_header:
        return None
    for part in cookie_header.split(";"):
        key, _, value = part.strip().partition("=")
        if key == name:
            cc = value.strip().lower()
            return cc if cc in EDITION_BY_CC else None
    return None


def parse_accept_language(header: str | None) -> list[str]:
    if not header:
        return []
    items = []
    for raw in header.split(","):
        piece = raw.strip()
        if not piece:
            continue
        lang, _, rest = piece.partition(";")
        q = 1.0
        if rest.strip().startswith("q="):
            try:
                q = float(rest.strip()[2:])
            except ValueError:
                q = 0.0
        items.append((q, lang.strip().lower()))
    items.sort(key=lambda x: x[0], reverse=True)
    return [lang for _, lang in items]


def edition_from_language(lang_tag: str, country: str | None = None) -> str | None:
    tag = lang_tag.lower().replace("_", "-")
    primary = tag.split("-", 1)[0]
    region = tag.split("-", 1)[1].upper() if "-" in tag else ""
    if region and region in EDITION_BY_COUNTRY:
        ed = EDITION_BY_COUNTRY[region]
        if ed["lang"] == primary or (primary in ("en", "ga") and ed["cc"] == "ie"):
            return ed["cc"]
    if country and country.upper() in EDITION_BY_COUNTRY:
        ed = EDITION_BY_COUNTRY[country.upper()]
        if ed["lang"] == primary:
            return ed["cc"]
    # English without a country match stays on the hub (x-default / fallback).
    if primary == "en":
        return None
    return LANG_DEFAULT_CC.get(primary)


def choose_edition(
    *,
    path: str = "/",
    cookie_header: str | None = None,
    country: str | None = None,
    accept_language: str | None = None,
    user_agent: str | None = None,
    query: str | None = None,
) -> dict:
    """Return {action, cc, location, set_cookie, reason}.

    action is 'redirect' (302) or 'hub' (serve the English/EU hub).
    Only path '/' or '' is eligible. Any other path returns action 'pass'.
    """
    path_only = (path or "/").split("?", 1)[0]
    if path_only not in ("/", ""):
        return {"action": "pass", "cc": None, "location": None, "set_cookie": None, "reason": "subpage"}

    if is_crawler(user_agent):
        return {"action": "hub", "cc": None, "location": None, "set_cookie": None, "reason": "crawler"}

    if query:
        chosen = (parse_qs(query).get("edition") or [None])[0]
        if chosen and chosen.lower() in EDITION_BY_CC:
            cc = chosen.lower()
            return {
                "action": "redirect",
                "cc": cc,
                "location": f"/{cc}/",
                "set_cookie": cc,
                "reason": "switcher",
            }

    cookie_cc = parse_cookie(cookie_header)
    if cookie_cc:
        return {
            "action": "redirect",
            "cc": cookie_cc,
            "location": f"/{cookie_cc}/",
            "set_cookie": None,
            "reason": "cookie",
        }

    country_code = (country or "").upper()
    if country_code in EDITION_BY_COUNTRY:
        cc = EDITION_BY_COUNTRY[country_code]["cc"]
        return {
            "action": "redirect",
            "cc": cc,
            "location": f"/{cc}/",
            "set_cookie": None,
            "reason": "geo",
        }

    for lang in parse_accept_language(accept_language):
        cc = edition_from_language(lang, country_code or None)
        if cc:
            return {
                "action": "redirect",
                "cc": cc,
                "location": f"/{cc}/",
                "set_cookie": None,
                "reason": "language",
            }

    return {"action": "hub", "cc": None, "location": None, "set_cookie": None, "reason": "fallback"}


def alias_target(path: str) -> str | None:
    """Permanent aliases for moved or guessed URLs. Returns a site path or None."""
    path_only = (path or "/").split("?", 1)[0]
    if not path_only.endswith("/") and "." not in path_only.rsplit("/", 1)[-1]:
        path_only += "/"
    if path_only in ("/om/", "/about/"):
        return "/"
    parts = [p for p in path_only.split("/") if p]
    if len(parts) == 2 and parts[0] in EDITION_BY_CC and parts[1] in ("om", "about"):
        if parts[0] == "dk":
            return "https://europaposten.dk/om-os/"
        return f"/{parts[0]}/om-os/"
    return None


def edition_prefixes() -> list[str]:
    return [e["prefix"] for e in EDITIONS]
