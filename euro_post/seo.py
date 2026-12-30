"""SEO, GEO and LLM output for The Euro Post: hreflang, sitemaps, robots, llms.txt, JSON-LD."""
from __future__ import annotations

import datetime as dt
import json
import re
from email.utils import format_datetime

import build

from .editions import EDITIONS, SITE
from .i18n import t
from .stories import DK_PRIMARY, dk_has_counterpart, dk_primary_url, sitemap_hreflang_xml, story_hreflang_html

BASE = SITE["base_url"].rstrip("/")
AI_CRAWLERS = [
    "GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User",
    "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot-Extended",
]


def _plain_html(html: str) -> str:
    text = re.sub(r'<a href="([^"]+)">([^<]*)</a>', r"\2 (\1)", html)
    return re.sub(r"<[^>]+>", "", text).strip()


def abs_url(path: str) -> str:
    path = path.lstrip("/")
    return f"{BASE}/{path}" if path else f"{BASE}/"


def hreflang_links(page_path: str, *, article_slug: str | None = None, articles_by_cc: dict | None = None,
                   story: str | None = None) -> str:
    """page_path is relative to an edition root, e.g. '' or 'om-os/' or 'artikler/slug/'."""
    links = []
    if story and articles_by_cc:
        html = story_hreflang_html(articles_by_cc, story, build.esc)
        if html:
            return html
    if article_slug and articles_by_cc:
        # Same slug in several editions is rare; story: is the link between versions.
        for ed in EDITIONS:
            match = next((a for a in articles_by_cc.get(ed["cc"], []) if a.slug == article_slug), None)
            if match:
                href = dk_primary_url(match.url, article_type=getattr(match, "type", "")) if ed["cc"] == "dk" else abs_url(f"{ed['cc']}/{match.url}")
                links.append(f'<link rel="alternate" hreflang="{ed["hreflang"]}" href="{build.esc(href)}">')
                if ed["cc"] == "dk":
                    links.append(f'<link rel="alternate" hreflang="da" href="{build.esc(href)}">')
        links.append(f'<link rel="alternate" hreflang="x-default" href="{build.esc(BASE + "/")}">')
        return "\n".join(links)
    for ed in EDITIONS:
        href = abs_url(f"{ed['cc']}/{page_path}")
        links.append(f'<link rel="alternate" hreflang="{ed["hreflang"]}" href="{build.esc(href)}">')
    links.append(f'<link rel="alternate" hreflang="x-default" href="{build.esc(BASE + "/")}">')
    links.append(f'<link rel="alternate" hreflang="en" href="{build.esc(BASE + "/")}">')
    return "\n".join(links)


def org_id(edition: dict | None = None) -> str:
    if edition is None:
        return BASE + "/#org"
    return abs_url(edition["cc"] + "/") + "#org"


def org_ld(edition: dict | None = None) -> dict:
    url = BASE + "/"
    lang = "en" if edition is None else edition["lang"]
    prefix = "" if edition is None else edition["prefix"]
    data = {
        "@type": "NewsMediaOrganization",
        "@id": url + "#org",
        "name": SITE["name"],
        "legalName": SITE["publisher"],
        "taxID": "DK" + SITE["publisher_cvr"],
        "url": url,
        "logo": {"@type": "ImageObject", "url": BASE + "/static/logo-512.png", "width": 512, "height": 512},
        "email": SITE["contact_email"],
        "inLanguage": lang,
        "publishingPrinciples": abs_url(prefix + "redaktionelle-retningslinjer/"),
        "correctionsPolicy": abs_url(prefix + "rettelser-og-klager/"),
        "ethicsPolicy": abs_url(prefix + "redaktion-og-metode/"),
        "privacyPolicy": abs_url(prefix + "privatlivspolitik/"),
        "masthead": abs_url(prefix + "redaktion-og-metode/"),
    }
    if edition is not None:
        data.update({
            "@id": org_id(edition),
            "name": edition["name"],
            "url": abs_url(edition["cc"] + "/"),
            "parentOrganization": {
                "@type": "NewsMediaOrganization",
                "@id": BASE + "/#org",
                "name": SITE["name"],
                "url": BASE + "/",
            },
        })
    return data


def person_ld() -> dict:
    return {
        "@type": "Person",
        "@id": BASE + "/#editor",
        "name": SITE["editor"],
        "jobTitle": SITE["editor_title"],
        "worksFor": {"@id": BASE + "/#org"},
    }


def dataset_creator_ld() -> dict:
    return {"@type": "Organization", "@id": BASE + "/#org", "name": SITE["name"], "url": BASE + "/"}


def json_ld(obj) -> str:
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def render_robots(indexable_ccs: set[str] | None = None) -> str:
    blocks = "User-agent: *\nAllow: /\n\n" + "".join(f"User-agent: {u}\nAllow: /\n\n" for u in AI_CRAWLERS)
    lines = [f"Sitemap: {BASE}/sitemap.xml"]
    allowed = indexable_ccs if indexable_ccs is not None else {ed["cc"] for ed in EDITIONS}
    for ed in EDITIONS:
        if ed["cc"] not in allowed:
            continue
        lines.append(f"Sitemap: {BASE}/{ed['cc']}/sitemap.xml")
        lines.append(f"Sitemap: {BASE}/{ed['cc']}/news-sitemap.xml")
    return blocks + "\n".join(lines) + "\n"


def render_sitemap_index(lastmod: str, edition_lastmods: dict[str, str] | None = None,
                         indexable_ccs: set[str] | None = None) -> str:
    items = [f"<sitemap><loc>{BASE}/sitemap-hub.xml</loc><lastmod>{lastmod}</lastmod></sitemap>"]
    edition_lastmods = edition_lastmods or {}
    allowed = indexable_ccs if indexable_ccs is not None else {ed["cc"] for ed in EDITIONS}
    for ed in EDITIONS:
        if ed["cc"] not in allowed:
            continue
        lm = edition_lastmods.get(ed["cc"]) or lastmod
        items.append(f"<sitemap><loc>{BASE}/{ed['cc']}/sitemap.xml</loc><lastmod>{lm}</lastmod></sitemap>")
    return ('<?xml version="1.0" encoding="utf-8"?>'
            '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            + "".join(items) + "</sitemapindex>\n")


def url_entry(loc: str, lastmod: str, extra: str = "") -> str:
    return f"<url><loc>{build.esc(loc)}</loc><lastmod>{build.esc(lastmod)}</lastmod>{extra}</url>"


def render_hub_sitemap(lastmod: str, extra: list[tuple[str, str]] | None = None) -> str:
    seen = {"": lastmod, "llms.txt": lastmod, "llms-full.txt": lastmod, "for-ai/": lastmod}
    for path, lm in extra or []:
        seen[path] = lm or lastmod
    urls = list(seen.items())
    body = "".join(url_entry(abs_url(u), lm) for u, lm in urls)
    return f'<?xml version="1.0" encoding="utf-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>\n'


def render_edition_sitemap(edition: dict, arts, pages: list[str], lastmods: dict[str, str], fallback: str,
                          articles_by_cc: dict | None = None) -> str:
    urls = [""] + pages + [a.url for a in arts]
    story_by_url = {a.url: a.story for a in arts if getattr(a, "story", "") and getattr(a, "scope", "") == "eu"}
    body = []
    for u in urls:
        loc = abs_url(f"{edition['cc']}/{u}")
        lm = lastmods.get(u) or fallback
        extra = ""
        story = story_by_url.get(u)
        if story and articles_by_cc:
            extra = sitemap_hreflang_xml(articles_by_cc, story, build.esc)
        body.append(url_entry(loc, lm, extra))
    return ('<?xml version="1.0" encoding="utf-8"?>'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">'
            + "".join(body) + "</urlset>\n")


def data_file_urls() -> list[str]:
    # Data files live at the site root so every edition can cite the same open files.
    return build.data_filer()


def render_news_sitemap(edition: dict, arts, now=None) -> str:
    now = now or dt.datetime.now(build.TZ)
    recent = [a for a in arts if now - a.date <= dt.timedelta(hours=48) and a.date <= now]
    body = "".join(
        f"<url><loc>{build.esc(abs_url(edition['cc'] + '/' + a.url))}</loc><news:news>"
        f"<news:publication><news:name>{build.esc(edition['name'])}</news:name>"
        f"<news:language>{edition['lang']}</news:language></news:publication>"
        f"<news:publication_date>{a.date.isoformat()}</news:publication_date>"
        f"<news:title>{build.esc(a.title)}</news:title></news:news></url>"
        for a in recent)
    return ('<?xml version="1.0" encoding="utf-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            f'xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">{body}</urlset>\n')


def render_rss(edition: dict, arts) -> str:
    items = ""
    for a in arts[:30]:
        link = abs_url(f"{edition['cc']}/{a.url}")
        items += (f"<item><title>{build.esc(a.title)}</title><link>{build.esc(link)}</link>"
                  f"<guid isPermaLink=\"true\">{build.esc(link)}</guid>"
                  f"<pubDate>{format_datetime(a.date)}</pubDate>"
                  f"<category>{build.esc(a.section_name)}</category>"
                  f"<description>{build.esc(a.summary)}</description></item>\n")
    last = format_datetime(arts[0].date if arts else dt.datetime.now(build.TZ))
    return f"""<?xml version="1.0" encoding="utf-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
<title>{build.esc(edition['name'])}</title>
<link>{build.esc(abs_url(edition['cc'] + '/'))}</link>
<description>{build.esc(t(edition['lang'], 'front_seo_desc', country=edition['country_name'], language=edition['language_name']))}</description>
<language>{edition['lang']}</language>
<lastBuildDate>{last}</lastBuildDate>
<atom:link href="{build.esc(abs_url(edition['cc'] + '/rss.xml'))}" rel="self" type="application/rss+xml"/>
{items}</channel>
</rss>
"""


def render_llms_tidligere(edition: dict, arts) -> str:
    lang = edition["lang"]
    b = abs_url(edition["cc"] + "/")
    intro = t(lang, "llms_intro", domain=SITE["domain"], editor=SITE["editor"],
              country=edition["country_name"], language=edition["language_name"])
    lines = [f"# {edition['name']}", "", f"> {intro}", "",
             f"- [{t(lang, 'about_page')}]({b}om-os/)",
             f"- {_plain_html(t(lang, 'press_note'))}",
             f"- [{t(lang, 'ai_use')}]({b}saadan-bruger-vi-ai/)",
             f"- [{t(lang, 'guidelines')}]({b}redaktionelle-retningslinjer/)",
             f"- [{t(lang, 'editorial')}]({b}redaktion-og-metode/)",
             f"- [{t(lang, 'corrections')}]({b}rettelser-og-klager/)",
             f"- [{t(lang, 'data')}]({b}data/)",
             f"- [RSS]({b}rss.xml), [sitemap]({b}sitemap.xml)",
             f"- [Hub]({BASE}/), [llms-full.txt]({b}llms-full.txt)",
             f"- [MCP](https://mcp.theeuropost.eu/mcp): read-only news and EU data. Setup: {BASE}/mcp/",
             f"- {SITE['contact_email']}", ""]
    if arts:
        lines += ["## Latest", ""]
        lines += [f"- [{a.title}]({abs_url(edition['cc'] + '/' + a.url)}): {a.summary}" for a in arts[:15]]
        lines.append("")
    return "\n".join(lines)


def render_llms(edition: dict, arts) -> str:
    """Kort llms.txt for én udgave på udgavens sprog."""
    import for_ai
    return for_ai.euro_edition_llms(edition, arts, "")


def render_hub_llms() -> str:
    """Kort llms.txt for hubben (engelsk)."""
    import for_ai
    from .articles import load_all_articles
    return for_ai.euro_hub_llms(for_ai.euro_hub_record(load_all_articles()))


def render_llms_full(edition: dict, arts) -> str:
    lang = edition["lang"]
    out = [render_llms_tidligere(edition, arts).rstrip(), "", "## Full guide", "",
           f"# {edition['name']}", "",
           t(lang, "llms_intro", domain=SITE["domain"], editor=SITE["editor"],
             country=edition["country_name"], language=edition["language_name"]),
           "", f"Short version: {abs_url(edition['cc'] + '/llms.txt')}", ""]
    for key, slug in (("about_body", "om-os"), ("ai_body", "saadan-bruger-vi-ai"),
                      ("guidelines_body", "redaktionelle-retningslinjer"),
                      ("editorial_body", "redaktion-og-metode"),
                      ("corrections_body", "rettelser-og-klager")):
        body = t(lang, key, editor=SITE["editor"], email=SITE["contact_email"],
                 country=edition["country_name"], language=edition["language_name"],
                 domain=SITE["domain"], root="")
        if slug == "om-os":
            body += t(lang, "about_relation", domain=SITE["domain"])
        elif slug in ("rettelser-og-klager", "redaktion-og-metode"):
            body += t(lang, "press_note")
        out += [f"## {slug}", body, ""]
    out += ["## Articles", ""]
    for a in arts:
        out.append(f"- [{a.title}]({abs_url(edition['cc'] + '/' + a.url)}) ({a.date.date().isoformat()}): {a.summary}")
    out.append("")
    return "\n".join(out)


def render_hub_llms_tidligere() -> str:
    lines = [f"# {SITE['name']}", "",
             f"> EU news for all 27 member states. Editor-in-chief: {SITE['editor']}. "
             f"Publisher: {SITE['publisher']} (CVR {SITE['publisher_cvr']}). Hub: {BASE}/",
             f"europaposten.dk was registered with Pressenævnet on 3 December 2026, case no. 2026-11672. "
             f"See https://www.pressenaevnet.dk/hvem-kan-man-klage-over/. "
             f"That registration covers europaposten.dk, not theeuropost.eu.",
             "", "## Editions", "",
             f"- [Open data]({BASE}/data/)", ""]
    for ed in EDITIONS:
        lines.append(f"- [{ed['name']}]({abs_url(ed['cc'] + '/')}) — [llms.txt]({abs_url(ed['cc'] + '/llms.txt')})")
    lines += ["", "## MCP", "",
             f"- Endpoint: https://mcp.theeuropost.eu/mcp",
             f"- Setup: {BASE}/mcp/",
             f"- Article index: {BASE}/api/articles.json",
             "", "## Optional", "", f"- [llms-full.txt]({BASE}/llms-full.txt)", ""]
    return "\n".join(lines)


def render_hub_llms_full(articles_by_cc: dict) -> str:
    lines = [render_hub_llms_tidligere(), "", "## All editions, full guides", ""]
    for ed in EDITIONS:
        lines.append(f"### {ed['name']}")
        lines.append(render_llms_full(ed, articles_by_cc.get(ed["cc"], [])))
    return "\n".join(lines)
