"""Consent-based Google Analytics 4 for The Euro Post."""
from __future__ import annotations

import html
import json
from pathlib import Path

MEASUREMENT_ID = "G-ZVME6JPMLM"
STRINGS = json.loads(
    (Path(__file__).resolve().parent.parent / "editions" / "analytics-i18n.json").read_text(encoding="utf-8")
)


def esc(value) -> str:
    return html.escape(str(value), quote=True)


def privacy_url(edition, is_hub: bool = False) -> str:
    return "/privacy/#google-analytics" if is_hub else f"/{edition['cc']}/privatlivspolitik/#google-analytics"


def settings_link(edition, lang: str, is_hub: bool = False) -> str:
    return (f'<li><a href="{esc(privacy_url(edition, is_hub))}" data-cookie-indstillinger hidden>'
            f'{esc(STRINGS[lang]["settings"])}</a></li>')


def consent_banner(edition, lang: str, is_hub: bool, privacy_label: str) -> str:
    code = "hub" if is_hub else edition["cc"]
    s = STRINGS[lang]
    from .i18n import t
    return (
        '<div id="cookie-banner" class="cookie-banner" role="dialog" aria-modal="false" '
        'aria-labelledby="cookie-banner-titel" aria-describedby="cookie-banner-tekst" hidden>'
        '<div class="cookie-banner-indhold">'
        f'<h2 id="cookie-banner-titel" tabindex="-1">{esc(t(lang, "cookie_title"))}</h2>'
        f'<p id="cookie-banner-tekst">{esc(s["text"])} '
        f'<a href="{esc(privacy_url(edition, is_hub))}">{esc(privacy_label)}</a></p>'
        '<div class="cookie-banner-knapper">'
        f'<button type="button" class="cookie-knap" data-cookie-accepter>{esc(t(lang, "cookie_accept"))}</button>'
        f'<button type="button" class="cookie-knap" data-cookie-afvis>{esc(t(lang, "cookie_reject"))}</button>'
        '</div></div></div>\n'
        f'<script src="/static/euro-post-analytics.js" data-maale-id="{esc(MEASUREMENT_ID)}" '
        f'data-edition="{esc(code)}" data-language="{esc(lang)}" defer></script>'
    )


def privacy_section(lang: str) -> str:
    s = STRINGS[lang]
    return (f'<section id="google-analytics"><h2>Google Analytics</h2>'
            f'<p>{esc(s["privacy"])}</p><p>{esc(s["withdrawal"])}</p>'
            '<p><a href="https://policies.google.com/privacy">Google Privacy Policy</a></p></section>')
