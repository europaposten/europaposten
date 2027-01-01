"""HTML rendering for The Euro Post. Same CVI as europaposten.dk; name and language change."""
from __future__ import annotations

import datetime as dt
import json

import build

from . import analytics, images
from .editions import EDITIONS, SITE
from .i18n import format_date, sections_for, t
from .seo import abs_url, dk_primary_url, hreflang_links, json_ld, org_ld, org_id, person_ld, dataset_creator_ld
from .stories import dk_has_counterpart

BASE = SITE["base_url"].rstrip("/")


def _switcher(current_cc: str | None, lang: str, select_id: str = "edition-switcher") -> str:
    opts = [f'<option value="">{build.esc(t(lang, "hub"))}</option>']
    for ed in EDITIONS:
        sel = " selected" if ed["cc"] == current_cc else ""
        opts.append(f'<option value="{ed["cc"]}"{sel}>{build.esc(ed["country_name"])} ({build.esc(ed["language_name"])})</option>')
    return (f'<label class="edition-switcher-label" for="{select_id}">{build.esc(t(lang, "switch_edition"))} '
            f'<select class="edition-switcher" id="{select_id}" data-edition-switcher>{"".join(opts)}</select></label>')


SEARCH_ICON = ('<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" focusable="false" fill="none" '
               'stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/>'
               '<path d="m20 20-3.8-3.8"/></svg>')
MENU_ICON = ('<svg class="icon-menu" viewBox="0 0 24 24" width="24" height="24" aria-hidden="true" focusable="false" fill="none" '
             'stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg>'
             '<svg class="icon-close" viewBox="0 0 24 24" width="24" height="24" aria-hidden="true" focusable="false" fill="none" '
             'stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg>')


def _menu(menu_label: str, date_s: str, links: list[tuple[str, str]], switcher: str) -> str:
    """Hamburger menu (native <details>, works without JavaScript)."""
    items = "".join(f'<li><a href="{href}">{build.esc(label)}</a></li>' for href, label in links)
    date_html = f'<p class="site-menu-date">{build.esc(date_s)}</p>' if date_s else ""
    switch_html = f'<div class="site-menu-edition">{switcher}</div>' if switcher else ""
    return (f'<details class="site-menu" data-site-menu><summary class="header-icon" aria-label="{build.esc(menu_label)}">'
            f'{MENU_ICON}</summary><div class="site-menu-panel">{date_html}<nav aria-label="{build.esc(menu_label)}">'
            f'<ul>{items}</ul></nav>{switch_html}</div></details>')


def layout(edition, root, title, content, description=None, active=None, extra_head="",
           canonical_path=None, seo_title=None, robots=None, page_path="", articles_by_cc=None,
           article_slug=None, is_hub=False, article_type=None, story=None):
    lang = "en" if is_hub else edition["lang"]
    navn = SITE["name"] if is_hub else edition["name"]
    sections = {} if is_hub else sections_for(lang)
    now = dt.datetime.now(build.TZ)
    cur = ' aria-current="page"'
    nav = ""
    if not is_hub:
        nav = "".join(
            f'<li><a href="{root}sektion/{slug}/"{cur if slug == active else ""}>{build.esc(name)}</a></li>'
            for slug, name in sections.items())
    page_title = seo_title or (build.seo_titel(title, navn) if title != navn else title)
    description = build.seo_beskrivelse(description) if description else None
    if is_hub:
        canon = BASE + "/" if not canonical_path else abs_url(canonical_path)
    else:
        canon = abs_url(edition["cc"] + "/") if not canonical_path else abs_url(f"{edition['cc']}/{canonical_path}")
    # DK-udgaven spejler europaposten.dk. Canonical og hreflang peger på
    # europaposten.dk for hver /dk/-side, der har en modpart der.
    dk_mirror = (not is_hub) and edition["cc"] == "dk" and dk_has_counterpart(page_path)
    if dk_mirror:
        canon = dk_primary_url(page_path, article_type=article_type or "")
    extra = extra_head
    if 'rel="canonical"' not in extra:
        extra = f'<link rel="canonical" href="{build.esc(canon)}">\n<meta property="og:url" content="{build.esc(canon)}">\n' + extra
    if story and articles_by_cc:
        href = hreflang_links(page_path, article_slug=article_slug, articles_by_cc=articles_by_cc, story=story)
        if not href and dk_mirror:
            href = (f'<link rel="alternate" hreflang="da" href="{build.esc(canon)}">\n'
                    f'<link rel="alternate" hreflang="da-DK" href="{build.esc(canon)}">\n'
                    f'<link rel="alternate" hreflang="x-default" href="{build.esc(BASE + "/")}">')
    elif dk_mirror:
        href = (f'<link rel="alternate" hreflang="da" href="{build.esc(canon)}">\n'
                f'<link rel="alternate" hreflang="da-DK" href="{build.esc(canon)}">\n'
                f'<link rel="alternate" hreflang="x-default" href="{build.esc(BASE + "/")}">')
    else:
        href = hreflang_links("" if is_hub else page_path, article_slug=article_slug, articles_by_cc=articles_by_cc)
    locale = "en_GB" if is_hub else edition["locale"]
    desc = description or (t("en", "hub_intro") if is_hub else t(lang, "front_seo_desc", country=edition["country_name"], language=edition["language_name"]))
    img = BASE + "/static/og-default.png"
    og = ""
    if "og:type" not in extra:
        og = (f'<meta property="og:type" content="website">\n<meta property="og:title" content="{build.esc(page_title)}">\n'
              f'<meta property="og:description" content="{build.esc(desc)}">\n'
              f'<meta property="og:locale" content="{locale}">\n<meta property="og:image" content="{build.esc(img)}">\n'
              '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
              f'<meta name="twitter:description" content="{build.esc(desc)}">')
    website_ld = json_ld({
        "@context": "https://schema.org", "@type": "WebSite",
        "@id": (BASE + "/#website") if is_hub else abs_url(edition["cc"] + "/") + "#website",
        "name": navn, "url": canon if is_hub else abs_url(edition["cc"] + "/"),
        "inLanguage": lang, "publisher": {"@id": org_id(None if is_hub else edition)},
    })
    rss = "" if is_hub else f'<link rel="alternate" type="application/rss+xml" title="{build.esc(navn)}" href="{root}rss.xml">'
    home = "/" if is_hub else root
    date_s = format_date(lang, now, with_weekday=True)
    skip = t(lang, "skip")
    if is_hub:
        search_html = '<span class="header-icon header-search-placeholder" aria-hidden="true"></span>'
        menu_links = [("/", t("en", "hub")), ("/about/", t("en", "about")), ("/data/", t("en", "data"))]
    else:
        search_html = (f'<a class="header-icon header-search" href="{root}soeg/" aria-label="{build.esc(t(lang, "search"))}">'
                       f'{SEARCH_ICON}</a>')
        menu_links = [
            (f"{root}soeg/", t(lang, "search")),
            (f"{root}arkiv/", t(lang, "archive")),
            (f"{root}om-os/", t(lang, "about")),
            (f"{root}rss.xml", t(lang, "rss")),
        ]
    menu_html = _menu(t(lang, "menu"), date_s, menu_links, _switcher(None if is_hub else edition["cc"], lang, "edition-switcher-menu"))
    footer_about = ""
    if not is_hub:
        footer_about = (
            f'<li><a href="{root}om-os/">{build.esc(t(lang, "about_page"))}</a></li>'
            f'<li><a href="{root}redaktion-og-metode/">{build.esc(t(lang, "editorial"))}</a></li>'
            f'<li><a href="{root}redaktionelle-retningslinjer/">{build.esc(t(lang, "guidelines"))}</a></li>'
            f'<li><a href="{root}saadan-bruger-vi-ai/">{build.esc(t(lang, "ai_use"))}</a></li>'
            f'<li><a href="{root}rettelser-og-klager/">{build.esc(t(lang, "corrections"))}</a></li>'
            f'<li><a href="{root}privatlivspolitik/">{build.esc(t(lang, "privacy"))}</a></li>'
            f'<li><a href="{root}vilkaar/">{build.esc(t(lang, "terms"))}</a></li>'
            f'<li><a href="{root}data/">{build.esc(t(lang, "data"))}</a></li>'
        f'<li><a href="{root}soeg/">{build.esc(t(lang, "search"))}</a></li>'
        f'<li><a href="{root}sitemap.xml">Sitemap</a></li>'
            f'<li><a href="{root}arkiv/">{build.esc(t(lang, "archive"))}</a> · <a href="{root}rss.xml">RSS</a></li>'
        )
    hub_privacy = (f'<li><a href="/privacy/">{build.esc(t(lang, "privacy"))}</a></li>') if is_hub else ""
    tagline = t("en", "hub_intro") if is_hub else t(lang, "front_seo_desc", country=edition["country_name"], language=edition["language_name"])
    ai_footer = t(lang, "ai_footer")
    # EU-data CSS/JS kun på sider med eu-data-elementer (GA4-tiltag 1.1.2027).
    eu_data = "eu-data-" in content
    eu_data_css = '<link rel="stylesheet" href="/static/eu-data-charts.css">' if eu_data else ""
    eu_data_js = ('<script src="/static/js/eu-data-charts.js" defer></script>\n'
                  '<script src="/static/js/eu-data-packs.js" defer></script>') if eu_data else ""
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{build.esc(page_title)}</title>
<meta name="description" content="{build.esc(desc)}">
<link rel="stylesheet" href="/static/style.css">
{eu_data_css}
<link rel="stylesheet" href="/static/euro-post.css">
{rss}
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/static/favicon.svg" type="image/svg+xml">
{website_ld}
<meta name="robots" content="{robots or 'max-image-preview:large'}">
<meta property="og:site_name" content="{build.esc(navn)}">
<meta name="twitter:card" content="summary_large_image">
{og}
{href}
{extra}
</head>
<body>
<a class="skip" href="#indhold">{build.esc(skip)}</a>
<header class="masthead">
  <div class="brand wrap">
    {search_html}
    <div class="brand-text">
      <a href="{home}" class="logo">{build.esc(navn)}</a>
      <p class="tagline">{build.esc(tagline if is_hub else edition['country_name'] + " · " + SITE['name'])}</p>
    </div>
    {menu_html}
  </div>
  <nav class="sections" aria-label="{build.esc(t(lang, 'sections_label'))}">
    <ul class="wrap"><li><a href="{home if is_hub else root}"{' aria-current="page"' if active == 'forside' else ''}>{build.esc(t(lang, 'home'))}</a></li>{nav}</ul>
  </nav>
</header>
<main id="indhold" class="wrap">
{content}
</main>
<footer class="footer">
  <div class="wrap footer-grid">
    <div>
      <p class="logo small">{build.esc(navn)}</p>
      <p>{build.esc(tagline)}</p>
    </div>
    <div>
      <p><strong>{build.esc(t(lang, 'footer_sections'))}</strong></p>
      <ul>{''.join(f'<li><a href="{root}sektion/{s}/">{build.esc(n)}</a></li>' for s, n in sections.items())}</ul>
    </div>
    <div>
      <p><strong>{build.esc(t(lang, 'footer_about'))}</strong></p>
      <ul>{footer_about}{hub_privacy}<li><a href="/">{build.esc(t(lang, 'hub'))}</a></li>{analytics.settings_link(edition, lang, is_hub)}</ul>
    </div>
  </div>
  <div class="wrap footer-edition">
    {_switcher(None if is_hub else edition["cc"], lang, "edition-switcher-footer")}
  </div>
  <div class="wrap footer-legal">
    <p><strong>{build.esc(t(lang, 'editor_label'))}:</strong> {build.esc(SITE['editor'])} · <strong>{build.esc(t(lang, 'contact_label'))}:</strong> <a href="mailto:{build.esc(SITE['contact_email'])}">{build.esc(SITE['contact_email'])}</a></p>
    <p>{build.esc(t(lang, 'publisher_label'))}: {build.esc(SITE['publisher'])} (CVR {build.esc(SITE['publisher_cvr'])}).</p>
  </div>
  <p class="wrap fineprint">{build.esc(ai_footer)} © {now.year} {build.esc(SITE['name'])}</p>
</footer>
{analytics.consent_banner(edition, lang, is_hub, t(lang, 'privacy'))}
{eu_data_js}
<script src="/static/euro-post-switcher.js" defer></script>
<script src="/static/site-menu.js" defer></script>
</body>
</html>
"""


def card(a, root, size="normal", priority=False):
    tag = "h2" if size == "lead" else "h3"; kicker = a.section_name if (a.kicker or a.section_name).casefold() == a.type_name.casefold() else (a.kicker or a.section_name)
    sizes = {"lead": images.SIZES_LEAD, "side": images.SIZES_SIDE, "list": images.SIZES_LIST}.get(size, images.SIZES_CARD)
    img = images.picture_html(a.image_url, a.illustration_alt or a.title, sizes=sizes, css_class="teaser-img teaser-img-graf" if build.is_graphic(a) else "teaser-img",
                              lazy=not priority, priority=priority, esc=build.esc) if a.illustration else ""
    return f"""<article class="teaser teaser-{size}">
  <a class="teaser-link" href="{root}{a.url}">{img}
    <p class="kicker kicker-{a.section}">{build.esc(a.type_name)} · {build.esc(kicker)}</p>
    <{tag} class="teaser-title">{build.esc(a.title)}</{tag}>
    <p class="teaser-summary">{build.esc(a.summary)}</p>
  </a>
  <p class="meta">{build.esc(t(a.lang, 'edited_by'))} {build.esc(SITE['editor'])} · <time datetime="{a.date.isoformat()}">{build.esc(format_date(a.lang, a.date))}</time></p>
</article>"""


def render_hub(articles_by_cc):
    items = []
    for ed in EDITIONS:
        n = len(articles_by_cc.get(ed["cc"], []))
        items.append(
            f'<a href="/{ed["cc"]}/" data-set-edition="{ed["cc"]}"><strong>{build.esc(ed["country_name"])}</strong>'
            f'<span>{build.esc(ed["name"])} · {build.esc(ed["language_name"])} · {n}</span></a>'
        )
    content = f"""
<header class="page-head">
  <h1>{build.esc(t('en', 'hub_title'))}</h1>
  <p>{build.esc(t('en', 'hub_intro'))}</p>
</header>
<h2 class="rubric">{build.esc(t('en', 'hub_choose'))}</h2>
<div class="hub-editions">{''.join(items)}</div>
<p><a href="/mcp/">MCP server</a> for ChatGPT, Claude and Cursor. Endpoint: <code>https://mcp.theeuropost.eu/mcp</code>.</p>
"""
    ld = {"@context": "https://schema.org", "@graph": [org_ld(None), person_ld(), {
        "@type": "WebSite", "@id": BASE + "/#website", "url": BASE + "/",
        "name": SITE["name"], "inLanguage": "en", "publisher": {"@id": BASE + "/#org"},
    }, {
        "@type": "CollectionPage", "@id": BASE + "/#collection", "url": BASE + "/",
        "name": SITE["name"], "description": t("en", "hub_intro"), "inLanguage": "en",
        "isPartOf": {"@id": BASE + "/#website"}, "publisher": {"@id": BASE + "/#org"},
        "hasPart": [{"@type": "WebPage", "url": abs_url(ed["cc"] + "/"), "name": ed["name"]} for ed in EDITIONS],
    }]}
    head = json_ld(ld)
    return layout(None, "/", SITE["name"], content, description=t("en", "hub_intro"),
                  extra_head=head, seo_title=t("en", "hub_title"), is_hub=True, page_path="")


def thin_min_articles() -> int:
    try:
        return max(0, int(SITE.get("thin_edition_min_articles", 5)))
    except (TypeError, ValueError):
        return 5


def edition_is_thin(arts) -> bool:
    return len(arts or []) < thin_min_articles()


def edition_robots(arts, extra=None):
    """Front and section pages stay out of the index while the edition is thin."""
    if extra:
        return extra
    if edition_is_thin(arts):
        return "noindex, follow"
    return None


def render_index(edition, arts, articles_by_cc):
    lang = edition["lang"]
    root = ""
    lead_html = ""
    if not arts:
        content = f"<p>{build.esc(t(lang, 'empty_front'))}</p>"
    else:
        # Samme lead-regel som europaposten.dk (build.forside_lead): en featured
        # artikel er kun tophistorie på udgivelsesdagen, ellers nyeste artikel.
        # Uden det driver DK-forsiden fra europaposten.dk på featured-dage.
        lead = build.forside_lead(arts)
        rest = [a for a in arts if a is not lead]
        side = "".join(card(a, root, "side") for a in rest[:2])
        grid = "".join(card(a, root) for a in rest[2:14])
        lead_html = card(lead, root, "lead", priority=True)
        more = f'<section class="front-more"><h2 class="rubric">{build.esc(t(lang, "more_news"))}</h2><div class="cards">{grid}</div></section>' if grid else ""
        content = f"""
<h1 class="visually-hidden">{build.esc(edition['name'])}</h1>
<div class="front-top">
  {lead_html}
  <div class="front-side-cards">{side}</div>
</div>
{more}
<p class="front-archive"><a href="{root}arkiv/">{build.esc(t(lang, "all_articles"))}</a></p>
"""
    ld = {"@context": "https://schema.org", "@graph": [org_ld(edition), person_ld(), {
        "@type": "WebSite", "@id": abs_url(edition["cc"] + "/") + "#website",
        "url": abs_url(edition["cc"] + "/"), "name": edition["name"],
        "inLanguage": lang, "publisher": {"@id": org_id(edition)},
    }, {
        "@type": "CollectionPage", "@id": abs_url(edition["cc"] + "/") + "#collection",
        "url": abs_url(edition["cc"] + "/"), "name": edition["name"],
        "description": t(lang, "front_seo_desc", country=edition["country_name"], language=edition["language_name"]),
        "inLanguage": lang, "isPartOf": {"@id": abs_url(edition["cc"] + "/") + "#website"},
        "publisher": {"@id": org_id(edition)},
        "hasPart": [{"@type": "NewsArticle", "url": abs_url(f"{edition['cc']}/{a.url}"),
                     "headline": a.title} for a in arts[:20]],
    }]}
    translated = t(lang, "front_seo_title", country=edition["country_name"])
    suffix = translated.split(" – ", 1)[1] if " – " in translated else ""
    title = edition["name"]
    if suffix and len(f"{title} – {suffix}") <= build.TITEL_MAKS:
        title = f"{title} – {suffix}"
    desc = t(lang, "front_seo_desc", country=edition["country_name"], language=edition["language_name"])
    return layout(edition, root, edition["name"], content, description=desc, active="forside",
                  extra_head=json_ld(ld), seo_title=title, canonical_path="", page_path="",
                  articles_by_cc=articles_by_cc, robots=edition_robots(arts))



_GRAF_KICKER = ("graf", "gráf", "graph", "chart", "wykres", "ábra",
                "график", "γράφημα", "graafik", "eu i tal")


def _er_eu_tal(a) -> bool:
    k = (getattr(a, "kicker", "") or "").casefold()
    return any(x in k for x in _GRAF_KICKER) or a.slug.startswith("eu-graf")


def _flere_eu_tal_html(edition, a, arts, root, exclude=()):
    """Serie-boks med links mellem EU-graf-artikler i samme udgave (GA4-tiltag
    1.1.2027: intern linking som synlig serie, billigt og reversibelt)."""
    if not _er_eu_tal(a):
        return ""
    udeluk = {x.slug for x in exclude} | {a.slug}
    items = [x for x in arts if x.slug not in udeluk and _er_eu_tal(x)][:5]
    if not items:
        return ""
    lang = edition["lang"]
    lis = "".join(
        f'<li><a href="{root}{x.url}">{build.esc(x.title)}</a> '
        f'<time datetime="{x.date.isoformat()}">{build.esc(format_date(lang, x.date))}</time></li>'
        for x in items)
    return ('<aside class="eu-tal-boks">'
            f'<h2 class="rubric">{build.esc(t(lang, "more_eu_figures"))}</h2>'
            f'<ul>{lis}</ul></aside>')

def render_article(edition, a, arts, articles_by_cc):
    lang = edition["lang"]
    root = "../../"
    others = [x for x in arts if x is not a]
    related = others[:3]
    rel_html = "".join(card(x, root) for x in related)
    meta_desc = build.seo_beskrivelse(a.description or a.summary)
    absu = abs_url(f"{edition['cc']}/{a.url}")
    canon = dk_primary_url(a.url, article_type=a.type) if edition["cc"] == "dk" else absu
    story = getattr(a, "story", "") if getattr(a, "scope", "") == "eu" else ""
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": edition["name"], "item": abs_url(edition["cc"] + "/")},
        {"@type": "ListItem", "position": 2, "name": a.section_name, "item": abs_url(f"{edition['cc']}/sektion/{a.section}/")},
        {"@type": "ListItem", "position": 3, "name": a.title, "item": absu},
    ]}
    news = {
        "@context": "https://schema.org", "@type": "NewsArticle",
        "headline": a.title, "description": meta_desc,
        "datePublished": a.date.isoformat(), "dateModified": a.modified.isoformat(),
        "inLanguage": lang, "mainEntityOfPage": a.canonical or canon,
        "author": person_ld(), "publisher": org_ld(edition),
        "articleSection": a.section_name, "isAccessibleForFree": True,
        "image": BASE + "/static/og-default.png",
    }
    faq_ld = ""
    faq_html = ""
    if a.faq:
        items = a.faq[:3]
        faq_html = ('<section class="faq"><h2>' + build.esc(t(lang, "faq_h")) + "</h2>" + "".join(
            f"<details class=\"faq-item\"><summary>{build.inline_md(q)}</summary><p>{build.inline_md(sv)}</p></details>"
            for q, sv in items) + "</section>")
        faq_ld = json_ld({"@context": "https://schema.org", "@type": "FAQPage",
                          "mainEntity": [{"@type": "Question", "name": q,
                                          "acceptedAnswer": {"@type": "Answer", "text": sv}} for q, sv in items]})
    kort = ""
    if a.kort_fortalt:
        kort = ('<aside class="kort-fortalt"><h2>' + build.esc(t(lang, "kort_fortalt")) + "</h2><ul>"
                + "".join(f"<li>{build.inline_md(x)}</li>" for x in a.kort_fortalt) + "</ul></aside>")
    sources = ""
    if a.type == "long-read" and a.sources:
        sources = '<section class="sources"><h2>' + build.esc(t(lang, "sources")) + "</h2><ul>" + "".join(
            f'<li><a href="{build.esc(u)}" rel="noopener" target="_blank">{build.esc(n)}</a></li>' for n, u in a.sources
        ) + "</ul></section>"
    img_html = ""
    og_image = (f'<meta property="og:image" content="{BASE}/static/og-default.png">\n'
                f'<meta name="twitter:image" content="{BASE}/static/og-default.png">')
    if a.illustration:
        caption = " ".join(x for x in (a.illustration_caption, a.illustration_credit) if x)
        caption_html = f"<figcaption>{build.esc(caption)}</figcaption>" if caption else ""
        pic = images.picture_html(a.image_url, a.illustration_alt or a.title, sizes=images.SIZES_ARTICLE,
                                  lazy=False, priority=True, esc=build.esc)
        img_html = f'<figure class="story-illustration">{pic}{caption_html}</figure>'
        og_src = images.og_image_url(a.image_url, "/static/og-default.png")
        og_abs = og_src if og_src.startswith("http") else BASE + og_src
        og_image = (f'<meta property="og:image" content="{build.esc(og_abs)}">\n'
                    f'<meta name="twitter:image" content="{build.esc(og_abs)}">')
        news["image"] = og_abs
    canonical = a.canonical or canon
    head = f"""<link rel="canonical" href="{build.esc(canonical)}">
<meta property="og:type" content="article">
<meta property="og:title" content="{build.esc(a.title)}">
<meta property="og:description" content="{build.esc(meta_desc)}">
<meta name="twitter:description" content="{build.esc(meta_desc)}">
<meta property="og:url" content="{build.esc(canonical)}">
<meta property="og:locale" content="{edition['locale']}">
{og_image}
<meta property="article:published_time" content="{a.date.isoformat()}">
<meta property="article:modified_time" content="{a.modified.isoformat()}">
{json_ld(crumbs)}
{json_ld(news)}
{faq_ld}
"""
    corr_html = ""
    if a.corrections:
        corr_html = ('<section class="corrections" id="rettelser"><h2>' + build.esc(t(lang, "corrections_h")) + "</h2><ul>" + "".join(
            f"<li><strong>{build.esc(d)}:</strong> {build.inline_md(tx)}</li>" for d, tx in a.corrections) + "</ul></section>")
    updated = ""
    if a.updated:
        updated = f" · {build.esc(t(lang, 'updated'))} <time datetime=\"{a.updated.isoformat()}\">{build.esc(format_date(lang, a.updated))}</time>"
    content = f"""
<article class="story">
  <header class="story-head">
    <p class="kicker kicker-{a.section}">{build.esc(a.type_name)} · <a href="{root}sektion/{a.section}/">{build.esc(a.section_name)}</a></p>
    <h1>{build.esc(a.title)}</h1>
    {img_html}
    <p class="standfirst">{build.esc(a.summary)}</p>
    <p class="meta">{build.esc(t(lang, 'edited_by'))} {build.esc(SITE['editor'])} · <time datetime="{a.date.isoformat()}">{build.esc(format_date(lang, a.date))}</time>{updated} · {a.minutes} {build.esc(t(lang, 'min_read'))}</p>
  </header>
  {kort}
  <div class="article-tools" data-copied-label="{build.esc(t(lang, "link_copied"))}" data-read-label="{build.esc(t(lang, "read_aloud"))}" data-stop-label="{build.esc(t(lang, "stop_reading"))}" data-lang="{build.esc(edition["locale"])}"><button type="button" class="tool-btn" data-share>{build.esc(t(lang, "share"))}</button><button type="button" class="tool-btn" data-read-aloud>{build.esc(t(lang, "read_aloud"))}</button><span class="tool-status" role="status" aria-live="polite"></span></div>
  <div class="story-body">{images.rewrite_inline_pictures(a.body_html, build.esc)}</div><script src="/static/euro-artikel.js" defer></script>
  {corr_html}
  <footer class="story-foot">
    {faq_html}{sources}
    <p class="ai-note">{build.esc(t(lang, 'ai_note', editor=SITE['editor'], email=SITE['contact_email']))} <a href="{root}saadan-bruger-vi-ai/">{build.esc(t(lang, 'ai_use'))}</a></p>
  </footer>
</article>
{_flere_eu_tal_html(edition, a, arts, root, exclude=related)}
<section class="related"><h2 class="rubric">{build.esc(t(lang, 'read_also'))}</h2><div class="cards">{rel_html}</div></section>
"""
    return layout(edition, root, a.seo_title or a.title, content, description=meta_desc, active=a.section,
                  extra_head=head, canonical_path=a.url, page_path=a.url,
                  articles_by_cc=articles_by_cc, article_slug=a.slug,
                  robots=None, article_type=a.type, story=story or None)


def render_list(edition, title, intro, arts, articles_by_cc, canonical_path, active=None, robots=None,
               description=None):
    lang = edition["lang"]
    root = "../../" if canonical_path.count("/") >= 2 else "../"
    if canonical_path.startswith("sektion/") or canonical_path.startswith("artikler/"):
        root = "../../"
    elif canonical_path:
        root = "../"
    blocks = "".join(card(a, root, "list") for a in arts) or f"<p>{build.esc(t(lang, 'empty_list'))}</p>"
    content = f'<header class="page-head"><h1>{build.esc(title)}</h1><p>{build.esc(intro)}</p></header><div class="cards">{blocks}</div>'
    desc = description or intro
    extra = json_ld({
        "@context": "https://schema.org", "@type": "CollectionPage",
        "url": abs_url(f"{edition['cc']}/{canonical_path}"), "name": title,
        "description": desc, "inLanguage": lang, "publisher": {"@id": org_id(edition)},
        "hasPart": [{"@type": "NewsArticle", "url": abs_url(f"{edition['cc']}/{a.url}"),
                     "headline": a.title} for a in arts[:20]],
    })
    return layout(edition, root, title, content, description=desc, active=active,
                  extra_head=extra, canonical_path=canonical_path, page_path=canonical_path,
                  articles_by_cc=articles_by_cc,
                  robots=robots if robots is not None else edition_robots(arts))


def render_static_page(edition, slug, title, summary, body_html, articles_by_cc, extra="", robots=None):
    lang = edition["lang"]
    root = "../"
    content = f"""
<article class="story about">
  <header class="story-head"><h1>{build.esc(title)}</h1>
  <p class="standfirst">{build.esc(summary)}</p></header>
  <div class="story-body">{body_html}</div>
</article>"""
    if slug == "om-os" and not extra:
        extra = json_ld({"@context": "https://schema.org", "@graph": [
            {"@type": "AboutPage", "@id": abs_url(f"{edition['cc']}/om-os/") + "#about",
             "url": abs_url(f"{edition['cc']}/om-os/"), "name": title, "description": summary,
             "inLanguage": lang, "publisher": {"@id": org_id(edition)},
             "mainEntity": {"@id": org_id(edition)}},
            org_ld(edition), person_ld(),
        ]})
    elif slug in ("redaktion-og-metode",) and not extra:
        extra = json_ld({"@context": "https://schema.org", "@graph": [org_ld(edition), person_ld()]})
    arts = articles_by_cc.get(edition["cc"], [])
    return layout(edition, root, title, content, description=summary, extra_head=extra,
                  canonical_path=f"{slug}/", page_path=f"{slug}/", articles_by_cc=articles_by_cc,
                  robots=robots or ("noindex, follow" if slug == "soeg" else None))


def page_body(edition, key_body, key_title=None):
    lang = edition["lang"]
    return t(lang, key_body, editor=SITE["editor"], email=SITE["contact_email"],
             country=edition["country_name"], language=edition["language_name"],
             domain=SITE["domain"], root="../")


def publishing_rate_html(edition, arts) -> str:
    lang = edition["lang"]
    if not arts:
        return t(lang, "about_rate_empty")
    first = min(a.date.date() for a in arts)
    days = (dt.datetime.now(build.TZ).date() - first).days + 1
    avg = len(arts) / max(days, 1)
    rate = f"{avg:.1f}".replace(".", ",") if lang in ("da", "de", "nl", "sv", "fi", "et", "lv", "lt", "cs", "sk", "sl", "hr", "pl", "hu", "ro", "bg", "el", "fr", "es", "it", "pt", "mt") else f"{avg:.1f}"
    return t(lang, "about_rate", count=str(len(arts)), rate=rate,
             first_date=format_date(lang, first), root="../")


def about_body_html(edition, arts) -> str:
    lang = edition["lang"]
    body = page_body(edition, "about_body")
    relation = t(lang, "about_relation", domain=SITE["domain"])
    press = t(lang, "press_note")
    if press not in body:
        body += press
    return body + relation + publishing_rate_html(edition, arts)


def render_hub_data(file_links: list[tuple[str, str]]) -> str:
    items = []
    for ed in EDITIONS:
        items.append(
            f'<li><a href="/{ed["cc"]}/data/">{build.esc(ed["name"])}</a>'
            f' <span>{build.esc(ed["country_name"])}</span></li>'
        )
    files = "".join(
        f'<li><a href="/{build.esc(path)}">{build.esc(path)}</a></li>' for path, _lm in file_links
    )
    content = f"""
<header class="page-head">
  <h1>{build.esc(t('en', 'hub_data_title'))}</h1>
  <p>{build.esc(t('en', 'hub_data_summary'))}</p>
</header>
{t('en', 'hub_data_intro')}
<h2>Editions</h2>
<ul>{''.join(items)}</ul>
<h2>Data files</h2>
<ul>{files}</ul>
"""
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": abs_url("data/") + "#collection",
         "url": abs_url("data/"), "name": t("en", "hub_data_title"),
         "description": t("en", "hub_data_summary"), "inLanguage": "en",
         "publisher": {"@id": org_id(None)}},
        {"@type": "Dataset", "@id": abs_url("data/") + "#dataset",
         "name": t("en", "hub_data_title"), "description": t("en", "hub_data_summary"),
         "url": abs_url("data/"), "inLanguage": "en",
         "license": "https://creativecommons.org/licenses/by/4.0/",
         "creator": dataset_creator_ld(), "publisher": dataset_creator_ld(),
         "isAccessibleForFree": True,
         "spatialCoverage": {"@type": "Place", "name": "European Union"},
         "distribution": [{"@type": "DataDownload",
                           "contentUrl": abs_url(path),
                           "encodingFormat": "text/csv" if path.endswith(".csv") else "application/json"}
                          for path, _lm in file_links]},
    ]}
    return layout(None, "/", t("en", "hub_data_title"), content,
                  description=t("en", "hub_data_summary"), extra_head=json_ld(ld),
                  seo_title=t("en", "hub_data_title"), is_hub=True, page_path="data/",
                  canonical_path="data/")


def render_hub_mcp() -> str:
    content = """
<header class="page-head">
  <h1>MCP server</h1>
  <p>The Euro Post publishes a public, read-only MCP server for the 27 national editions and for Europaposten. No login. Cite the canonical article URL.</p>
</header>
<p>Endpoint: <code>https://mcp.theeuropost.eu/mcp</code>. The same Worker also answers on its workers.dev URL. Setup notes for ChatGPT, Claude and Cursor are below. Danish readers can use <a href="https://europaposten.dk/mcp/">europaposten.dk/mcp/</a>.</p>
<h2>What the server returns</h2>
<ul>
  <li><code>search_articles</code>: search by query, country, language, section and date.</li>
  <li><code>get_article</code>: full article text, sources and correction notes.</li>
  <li><code>latest_news</code>: newest articles, optionally for one edition.</li>
  <li><code>list_editions</code>: the 27 editions with local names and URLs.</li>
  <li><code>query_eu_data</code>: votes, grants, Eurostat series and the other open tables on api.europaposten.dk.</li>
  <li><code>cite</code>: a ready citation with the local outlet name, title, date and canonical URL.</li>
</ul>
<p>Article indexes used by the server: <a href="/api/articles.json">/api/articles.json</a> and <a href="/de/articles.json">/de/articles.json</a> (same pattern for every edition).</p>
<h2>ChatGPT</h2>
<p>In ChatGPT, open Settings, then Connectors or Apps, and add a remote MCP server. Paste <code>https://mcp.theeuropost.eu/mcp</code>. Leave authentication empty. After it connects, ask for EU news and request a citation with the article link.</p>
<h2>Claude</h2>
<p>In Claude, open Settings, then Connectors, and add a custom connector with the URL <code>https://mcp.theeuropost.eu/mcp</code>. No API key. In Claude Desktop the same URL goes in the MCP server list as a remote HTTP server.</p>
<h2>Cursor</h2>
<p>In Cursor, open MCP settings and add a server with this JSON:</p>
<pre><code>{
  "mcpServers": {
    "the-euro-post": {
      "url": "https://mcp.theeuropost.eu/mcp"
    }
  }
}</code></pre>
<p>When you quote a story, use the canonical URL from <code>cite</code> or <code>get_article</code>. Danish articles live on europaposten.dk. Other editions live on theeuropost.eu.</p>
"""
    return layout(None, "/", "MCP server", content,
                  description="Public read-only MCP server for The Euro Post. Add https://mcp.theeuropost.eu/mcp in ChatGPT, Claude or Cursor.",
                  seo_title="MCP server | The Euro Post", is_hub=True, page_path="mcp/",
                  canonical_path="mcp/")


def render_redirect(target: str, title: str = "Redirect") -> str:
    dest = target if target.startswith("http") else abs_url(target.lstrip("/"))
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{build.esc(title)}</title>
<link rel="canonical" href="{build.esc(dest)}">
<meta name="robots" content="noindex, follow">
<meta http-equiv="refresh" content="0; url={build.esc(dest)}">
<script>location.replace({json.dumps(dest)});</script>
</head>
<body>
<p><a href="{build.esc(dest)}">{build.esc(dest)}</a></p>
</body>
</html>
"""
