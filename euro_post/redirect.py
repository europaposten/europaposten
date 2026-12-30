"""Edition choice for theeuropost.eu/. Only the root URL redirects.

Order: remembered cookie, then Accept-Language, then IP country, then the hub.
Crawlers are not redirected. Edition subpages never redirect.
"""
from __future__ import annotations

import re
from urllib.parse import parse_qs

from .editions import EDITION_BY_CC, EDITION_BY_COUNTRY, EDITIONS, SITE

COOKIE = SITE.get("cookie", "euro_post_edition")

# Language -> default edition when the tag has no usable region.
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
    "en": "ie",
}

# Shared languages: IP country can pick a sibling edition.
SHARED_LANG_IP = {
    "de": {"AT": "at", "LU": "lu"},
    "el": {"CY": "cy"},
    "fr": {"BE": "be", "LU": "lu"},
    "nl": {"BE": "be"},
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
        tag = lang.strip().lower()
        if tag and tag != "*":
            items.append((q, tag))
    items.sort(key=lambda x: x[0], reverse=True)
    return [lang for _, lang in items]


def edition_from_language(lang_tag: str, country: str | None = None) -> str | None:
    tag = lang_tag.lower().replace("_", "-")
    primary = tag.split("-", 1)[0]
    region = tag.split("-", 1)[1].upper() if "-" in tag else ""
    country_code = (country or "").upper()

    # Swedish in Finland: sv-FI goes to FI only when the IP is FI.
    if primary == "sv" and region == "FI":
        return "fi" if country_code == "FI" else "se"

    if region and region in EDITION_BY_COUNTRY:
        ed = EDITION_BY_COUNTRY[region]
        if ed["lang"] == primary or (primary in ("en", "ga") and ed["cc"] == "ie"):
            return ed["cc"]
        # German in Luxembourg, French in Belgium, etc.
        shared = SHARED_LANG_IP.get(primary, {})
        if region in shared:
            return shared[region]
        if primary == "de" and region == "LU":
            return "lu"

    shared = SHARED_LANG_IP.get(primary)
    if shared and country_code in shared:
        return shared[country_code]
    if primary == "en":
        return "ie"
    return LANG_DEFAULT_CC.get(primary)


def edition_from_path(path: str | None) -> str | None:
    path_only = (path or "/").split("?", 1)[0]
    parts = [p for p in path_only.split("/") if p]
    if parts and parts[0] in EDITION_BY_CC:
        return parts[0]
    return None


def choose_edition(
    *,
    path: str = "/",
    cookie_header: str | None = None,
    country: str | None = None,
    accept_language: str | None = None,
    user_agent: str | None = None,
    query: str | None = None,
) -> dict:
    """Return {action, cc, location, set_cookie, clear_cookie, reason}.

    action is 'redirect' (302), 'hub' (serve the English/EU hub) or 'pass'.
    Only path '/' or '' is eligible. Any other path returns action 'pass'.
    """
    path_only = (path or "/").split("?", 1)[0]
    if path_only not in ("/", ""):
        return {
            "action": "pass",
            "cc": None,
            "location": None,
            "set_cookie": None,
            "clear_cookie": False,
            "reason": "subpage",
        }

    if is_crawler(user_agent):
        return {
            "action": "hub",
            "cc": None,
            "location": None,
            "set_cookie": None,
            "clear_cookie": False,
            "reason": "crawler",
        }

    if query:
        chosen = (parse_qs(query).get("edition") or [None])[0]
        if chosen:
            chosen = chosen.lower()
            if chosen == "hub":
                return {
                    "action": "hub",
                    "cc": None,
                    "location": None,
                    "set_cookie": None,
                    "clear_cookie": True,
                    "reason": "switcher-hub",
                }
            if chosen in EDITION_BY_CC:
                return {
                    "action": "redirect",
                    "cc": chosen,
                    "location": f"/{chosen}/",
                    "set_cookie": chosen,
                    "clear_cookie": False,
                    "reason": "switcher",
                }

    cookie_cc = parse_cookie(cookie_header)
    if cookie_cc:
        return {
            "action": "redirect",
            "cc": cookie_cc,
            "location": f"/{cookie_cc}/",
            "set_cookie": None,
            "clear_cookie": False,
            "reason": "cookie",
        }

    country_code = (country or "").upper()
    for lang in parse_accept_language(accept_language):
        cc = edition_from_language(lang, country_code or None)
        if cc:
            return {
                "action": "redirect",
                "cc": cc,
                "location": f"/{cc}/",
                "set_cookie": None,
                "clear_cookie": False,
                "reason": "language",
            }

    if country_code in EDITION_BY_COUNTRY:
        cc = EDITION_BY_COUNTRY[country_code]["cc"]
        return {
            "action": "redirect",
            "cc": cc,
            "location": f"/{cc}/",
            "set_cookie": None,
            "clear_cookie": False,
            "reason": "geo",
        }

    return {
        "action": "hub",
        "cc": None,
        "location": None,
        "set_cookie": None,
        "clear_cookie": False,
        "reason": "fallback",
    }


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
