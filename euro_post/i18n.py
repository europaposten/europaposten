"""UI strings for The Euro Post. Every edition language must define every key."""
from __future__ import annotations

import json
from pathlib import Path

from .editions import languages

I18N_DIR = Path(__file__).resolve().parent.parent / "editions" / "i18n"

REQUIRED_KEYS = (
    "skip", "home", "search", "archive", "about_eu", "about", "rss",
    "switch_edition", "hub", "sections_label",
    "section_politik", "section_oekonomi", "section_migration",
    "section_klima", "section_forsvar", "section_bag",
    "footer_sections", "footer_about", "about_page", "editorial",
    "guidelines", "ai_use", "corrections", "privacy", "terms", "data",
    "editor_label", "contact_label", "publisher_label",
    "ai_note", "ai_footer", "empty_front", "empty_list",
    "more_news", "all_articles", "min_read", "edited_by", "updated",
    "sources", "corrections_h", "read_also", "faq_h", "kort_fortalt",
    "search_h", "search_help", "search_placeholder", "search_noscript",
    "share", "link_copied", "read_aloud", "stop_reading", "newsletter",
    "newsletter_text", "search_no_results", "search_results",
    "not_found", "go_home",
    "about_title", "about_summary", "about_body",
    "ai_title", "ai_summary", "ai_body",
    "data_title", "data_summary", "data_intro",
    "guidelines_title", "guidelines_summary", "guidelines_body",
    "corrections_title", "corrections_summary", "corrections_body",
    "privacy_title", "privacy_summary", "privacy_body",
    "terms_title", "terms_summary", "terms_body",
    "editorial_title", "editorial_summary", "editorial_body",
    "archive_title", "archive_summary",
    "front_seo_title", "front_seo_desc",
    "hub_title", "hub_intro", "hub_choose",
    "about_relation", "about_rate", "about_rate_empty", "press_note",
    "section_seo_desc", "archive_seo_desc",
    "hub_data_title", "hub_data_summary", "hub_data_intro",
    "hub_about_title", "hub_about_summary",
    "llms_intro", "data_country_vs_eu", "data_eu_only",
    "month_col", "country_col", "eu_col",
    "type_nyhed", "type_analyse", "type_forklaring", "type_faktatjek",
    "type_long_read", "cookie_title", "cookie_text", "cookie_accept", "cookie_reject",
    "weekdays", "months",
)

_CACHE: dict[str, dict] = {}


def load_strings(lang: str) -> dict:
    if lang not in _CACHE:
        path = I18N_DIR / f"{lang}.json"
        if not path.exists():
            raise FileNotFoundError(f"Missing UI translations: {path}")
        data = json.loads(path.read_text(encoding="utf-8"))
        missing = [k for k in REQUIRED_KEYS if k not in data]
        if missing:
            raise ValueError(f"{lang}: missing UI keys: {', '.join(missing)}")
        if len(data["weekdays"]) != 7 or len(data["months"]) != 12:
            raise ValueError(f"{lang}: weekdays/months length")
        _CACHE[lang] = data
    return _CACHE[lang]


def t(lang: str, key: str, **kwargs) -> str:
    text = load_strings(lang)[key]
    if kwargs:
        return text.format(**kwargs)
    return text


def sections_for(lang: str) -> dict[str, str]:
    s = load_strings(lang)
    return {
        "politik": s["section_politik"],
        "oekonomi": s["section_oekonomi"],
        "migration": s["section_migration"],
        "klima-miljoe": s["section_klima"],
        "forsvar": s["section_forsvar"],
        "bag-facaden": s["section_bag"],
    }


def format_date(lang: str, d, with_weekday: bool = False) -> str:
    s = load_strings(lang)
    months = s["months"]
    weekdays = s["weekdays"]
    # Most European locales: 30 December 2026 / 30. Dezember 2026
    if lang in ("de", "da", "nl", "sv", "fi", "et", "lv", "lt", "cs", "sk", "sl", "hr", "pl", "hu", "ro", "bg"):
        core = f"{d.day}. {months[d.month - 1]} {d.year}"
    elif lang in ("el",):
        core = f"{d.day} {months[d.month - 1]} {d.year}"
    elif lang in ("fr", "es", "it", "pt", "mt"):
        core = f"{d.day} {months[d.month - 1]} {d.year}"
    else:
        core = f"{d.day} {months[d.month - 1]} {d.year}"
    if with_weekday:
        return f"{weekdays[d.weekday()]}, {core}"
    return core


def assert_all_languages() -> None:
    for lang in languages() + ["en"]:
        load_strings(lang)
