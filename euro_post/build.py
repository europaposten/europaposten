"""Build The Euro Post to public-euro-post/. Does not touch europaposten.dk output."""
from __future__ import annotations

import datetime as dt
import json
import shutil
from pathlib import Path

import build as dk

from article_index import write_euro_post_indexes
from mcp_discovery import write_discovery
from .articles import load_all_articles
from .data import data_page_tables, data_files
from .editions import EDITIONS, SITE
from .i18n import assert_all_languages, sections_for, t, format_date
from . import analytics, headers, images, render, seo

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "public-euro-post"
STATIC = ROOT / "static"
IMAGES = ROOT / "content" / "billeder"
I18N = ROOT / "editions" / "i18n"
EDITIONS_FILE = ROOT / "editions" / "editions.json"
IMAGE_CACHE = ROOT / ".cache" / "euro-post-images"

PAGES = [
    ("om-os", "about_title", "about_summary", "about_body"),
    ("saadan-bruger-vi-ai", "ai_title", "ai_summary", "ai_body"),
    ("redaktionelle-retningslinjer", "guidelines_title", "guidelines_summary", "guidelines_body"),
    ("redaktion-og-metode", "editorial_title", "editorial_summary", "editorial_body"),
    ("rettelser-og-klager", "corrections_title", "corrections_summary", "corrections_body"),
    ("privatlivspolitik", "privacy_title", "privacy_summary", "privacy_body"),
    ("vilkaar", "terms_title", "terms_summary", "terms_body"),
]


def write(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def kilde_dato(*paths) -> str | None:
    """Seneste git-dato blandt kildefiler. Bruges som lastmod, ikke byggetidspunktet."""
    datoer = [dk.git_dato(p) for p in paths if p]
    datoer = [d for d in datoer if d]
    return max(datoer) if datoer else None


def data_kilde_dato() -> str | None:
    filer = []
    platform = STATIC / "data" / "eu-platform"
    if platform.exists():
        filer.extend(p for p in platform.rglob("*") if p.is_file())
    filer.extend((STATIC / "data").glob("*.csv"))
    return kilde_dato(*filer)


def build():
    assert_all_languages()
    articles_by_cc = load_all_articles()
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(STATIC, OUT / "static")
    eu_data = STATIC / "data" / "eu-platform"
    if eu_data.exists():
        shutil.copytree(eu_data, OUT / "data" / "eu-platform")
    if (STATIC / "favicon.ico").exists():
        shutil.copyfile(STATIC / "favicon.ico", OUT / "favicon.ico")
    if IMAGES.exists():
        shutil.copytree(IMAGES, OUT / "billeder")

    now = dt.datetime.now(dk.TZ)
    hub_dato = kilde_dato(EDITIONS_FILE, I18N / "en.json", ROOT / "euro_post" / "build.py") or "2026-12-30"
    for ed in EDITIONS:
        dest = OUT / ed["cc"]
        for article in articles_by_cc[ed["cc"]]:
            if article.illustration.startswith("grafik/"):
                target = dest / article.illustration
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(article.illustration_source, target)
            elif getattr(article, "generated_svg", None) is not None:
                target = OUT / "billeder" / article.illustration
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(article.generated_svg, encoding="utf-8")
    images.build_variants(articles_by_cc, IMAGES, ROOT / "content" / "euro-post", OUT, IMAGE_CACHE)
    for ed in EDITIONS:
        for article in articles_by_cc[ed["cc"]]:
            if getattr(article, "generated_svg", None) is not None:
                svg_path = OUT / "billeder" / article.illustration
                if svg_path.is_file():
                    images.generate_for_file(svg_path, article.image_url, OUT, IMAGE_CACHE)
            elif article.illustration.startswith("grafik/"):
                gpath = OUT / ed["cc"] / article.illustration
                if gpath.is_file():
                    images.generate_for_file(gpath, article.image_url, OUT, IMAGE_CACHE)
    indexable_ccs = {ed["cc"] for ed in EDITIONS if not render.edition_is_thin(articles_by_cc[ed["cc"]])}
    write(OUT / "index.html", render.render_hub(articles_by_cc))
    write(OUT / "llms.txt", seo.render_hub_llms())
    write(OUT / "llms-full.txt", seo.render_hub_llms_full(articles_by_cc))
    import for_ai
    _rec = for_ai.euro_hub_record(articles_by_cc)
    write(OUT / "for-ai" / "index.html", for_ai.euro_hub_html(_rec, articles_by_cc))
    write(OUT / "for-ai.html", for_ai.euro_hub_html(_rec, articles_by_cc, root="/"))
    write(OUT / "for-ai.json", for_ai.dumps(_rec))
    write(OUT / "for-ai.txt", for_ai.euro_hub_txt(_rec))
    write(OUT / "mcp" / "index.html", render.render_hub_mcp())
    write(OUT / "privacy" / "index.html", render.layout(
        None, "/", t("en", "privacy_title"),
        f'<header class="page-head"><h1>{dk.esc(t("en", "privacy_title"))}</h1></header>'
        + t("en", "privacy_body", editor=SITE["editor"], email=dk.esc(SITE["contact_email"]),
            country="", language="", domain=SITE["domain"], root="../")
        + analytics.privacy_section("en"),
        description=t("en", "privacy_summary"), is_hub=True, page_path="privacy/",
        canonical_path="privacy/"))
    write_euro_post_indexes(OUT, articles_by_cc)
    write_discovery(OUT, "theeuropost.eu")
    write(OUT / "robots.txt", seo.render_robots(indexable_ccs))
    file_lastmods = []
    for rel in data_files():
        src = ROOT / rel if rel.startswith("static/") else STATIC / rel[len("data/"):] if rel.startswith("data/") else ROOT / rel
        if rel.startswith("data/eu-platform/"):
            src = STATIC / "data" / "eu-platform" / rel[len("data/eu-platform/"):]
        elif rel.startswith("static/data/"):
            src = ROOT / rel
        file_lastmods.append((rel, dk.git_dato(src) or data_kilde_dato() or hub_dato))
    data_dato_hub = data_kilde_dato() or hub_dato
    write(OUT / "data" / "index.html", render.render_hub_data(file_lastmods))
    write(OUT / "sitemap-hub.xml", seo.render_hub_sitemap(
        max([hub_dato, data_dato_hub] + [lm for _p, lm in file_lastmods]),
        [("data/", data_dato_hub), ("mcp/", hub_dato), ("privacy/", hub_dato)] + file_lastmods))
    write(OUT / "om" / "index.html", render.render_redirect("/", "About"))
    write(OUT / "about" / "index.html", render.render_redirect("/", "About"))

    page_slugs = [p[0] + "/" for p in PAGES] + ["data/", "arkiv/", "soeg/"]
    edition_lastmods = {}
    for ed in EDITIONS:
        arts = articles_by_cc[ed["cc"]]
        dest = OUT / ed["cc"]
        write(dest / "index.html", render.render_index(ed, arts, articles_by_cc))
        for a in arts:
            write(dest / a.url / "index.html", render.render_article(ed, a, arts, articles_by_cc))
        sections = sections_for(ed["lang"])
        i18n_dato = kilde_dato(I18N / f"{ed['lang']}.json", EDITIONS_FILE) or hub_dato
        data_dato = data_kilde_dato() or i18n_dato
        seneste_artikel = arts[0].modified.isoformat() if arts else i18n_dato
        lastmods = {"": seneste_artikel}
        for a in arts:
            lastmods[a.url] = a.modified.isoformat()
        for slug, name in sections.items():
            sa = [a for a in arts if a.section == slug]
            write(dest / "sektion" / slug / "index.html",
                  render.render_list(ed, name, name, sa, articles_by_cc, f"sektion/{slug}/", active=slug,
                                     robots=render.edition_robots(arts),
                                     description=t(ed["lang"], "section_seo_desc", section=name,
                                                   country=ed["country_name"], language=ed["language_name"],
                                                   edition=ed["name"])))
            lastmods[f"sektion/{slug}/"] = sa[0].modified.isoformat() if sa else i18n_dato
        write(dest / "arkiv" / "index.html",
              render.render_list(ed, t(ed["lang"], "archive_title"), t(ed["lang"], "archive_summary"),
                                 arts, articles_by_cc, "arkiv/",
                                 description=t(ed["lang"], "archive_seo_desc",
                                               country=ed["country_name"], edition=ed["name"])))
        lastmods["arkiv/"] = seneste_artikel
        for slug, title_k, sum_k, body_k in PAGES:
            lang = ed["lang"]
            title = t(lang, title_k, country=ed["country_name"], language=ed["language_name"])
            summary = t(lang, sum_k, country=ed["country_name"], language=ed["language_name"])
            if slug == "om-os":
                body = render.about_body_html(ed, arts)
            else:
                body = render.page_body(ed, body_k)
                if slug == "privatlivspolitik":
                    body += analytics.privacy_section(lang)
                if slug in ("rettelser-og-klager", "redaktion-og-metode", "vilkaar"):
                    note = t(lang, "press_note")
                    if note not in body:
                        body += note
            write(dest / slug / "index.html",
                  render.render_static_page(ed, slug, title, summary, body, articles_by_cc))
            lastmods[f"{slug}/"] = i18n_dato
        about_target = "https://europaposten.dk/om-os/" if ed["cc"] == "dk" else f"{ed['cc']}/om-os/"
        write(dest / "om" / "index.html", render.render_redirect(about_target, t(ed["lang"], "about_title")))
        write(dest / "about" / "index.html", render.render_redirect(about_target, t(ed["lang"], "about_title")))
        # Search (like europaposten.dk/soeg/): index + JS form page
        lang = ed["lang"]
        idx = [{"t": a.title, "s": getattr(a, "summary", ""), "e": getattr(a, "section_name", ""),
                "k": getattr(a, "section", ""), "y": getattr(a, "type_name", ""),
                "d": format_date(lang, a.date),
                "i": getattr(a, "image_url", "") if getattr(a, "illustration", "") else "",
                "u": f"/{ed['cc']}/{a.url}"} for a in arts]
        write(dest / "soeg-data.json", json.dumps(idx, ensure_ascii=False))
        esc = render.build.esc
        search_body = (
            f'<form class="soeg-form" id="soeg-form" role="search" data-index="/{ed["cc"]}/soeg-data.json" '
            f'data-no-results="{esc(t(lang, "search_no_results"))}" data-results="{esc(t(lang, "search_results"))}">'
            f'<label class="sr-only" for="soeg-q">{esc(t(lang, "search"))}</label>'
            f'<input id="soeg-q" name="q" type="search" placeholder="{esc(t(lang, "search_placeholder"))}" autocomplete="off">'
            f'<button type="submit">{esc(t(lang, "search"))}</button></form>'
            f'<p id="soeg-status" role="status" aria-live="polite"></p><div id="soeg-resultater"></div>'
            f'<noscript><p>{esc(t(lang, "search_noscript"))}</p></noscript>'
            '<script src="/static/euro-soeg.js" defer></script>')
        write(dest / "soeg" / "index.html", render.render_static_page(
            ed, "soeg", t(lang, "search_h"), t(lang, "search_help", n=str(len(arts))), search_body, articles_by_cc, robots="noindex, follow"))
        # Per-edition 404 in the edition language
        nf_body = (f'<p>{esc(t(lang, "not_found"))}</p>'
            f'<p><a href="/{ed["cc"]}/">{esc(t(lang, "go_home"))}</a> · '
            f'<a href="/{ed["cc"]}/soeg/">{esc(t(lang, "search"))}</a></p>')
        write(dest / "404.html", render.render_static_page(
            ed, "404", "404", t(lang, "not_found"), nf_body, articles_by_cc))
        # data page with HTML tables and Dataset JSON-LD
        lang = ed["lang"]
        data_title = t(lang, "data_title")
        data_sum = t(lang, "data_summary", country=ed["country_name"])
        tables = data_page_tables(ed)
        body = t(lang, "data_intro") + tables
        files = dk.data_filer()
        abs_data = seo.abs_url(f"{ed['cc']}/data/")
        ds = {
            "@context": "https://schema.org", "@graph": [
                {"@type": "CollectionPage", "@id": abs_data + "#collection", "url": abs_data,
                 "name": data_title, "description": data_sum, "inLanguage": lang,
                 "publisher": {"@id": seo.org_id(ed)}},
                {"@type": "Dataset", "@id": abs_data + "#dataset", "name": data_title,
                 "description": data_sum if len(data_sum) >= 50 else data_sum + " " + t(lang, "data_intro").replace("<p>", "").replace("</p>", ""),
                 "url": abs_data, "inLanguage": lang,
                 "license": "https://creativecommons.org/licenses/by/4.0/",
                 "creator": seo.dataset_creator_ld(), "publisher": seo.dataset_creator_ld(),
                 "isAccessibleForFree": True,
                 "spatialCoverage": {"@type": "Place", "name": ed["country_name"]},
                 "distribution": [{"@type": "DataDownload",
                                   "contentUrl": SITE["base_url"].rstrip("/") + "/" + f,
                                   "encodingFormat": "text/csv" if f.endswith(".csv") else "application/json"}
                                  for f in files]},
            ]
        }
        # Dataset description must be 50-5000 chars for the existing DK test rules; keep Euro Post aligned.
        desc = ds["@graph"][1]["description"]
        if len(desc) < 50:
            ds["@graph"][1]["description"] = (desc + " " + data_title + " " + ed["country_name"] + " Eurostat TED CC BY 4.0.").strip()
        write(dest / "data" / "index.html",
              render.render_static_page(ed, "data", data_title, data_sum, body, articles_by_cc, extra=seo.json_ld(ds)))
        lastmods["data/"] = data_dato
        write(dest / "rss.xml", seo.render_rss(ed, arts))
        edition_pages = [p[0] + "/" for p in PAGES] + ["data/", "arkiv/"] + [f"sektion/{s}/" for s in sections]
        write(dest / "sitemap.xml", seo.render_edition_sitemap(ed, arts, edition_pages, lastmods, i18n_dato, articles_by_cc))
        write(dest / "news-sitemap.xml", seo.render_news_sitemap(ed, arts, now))
        write(dest / "llms.txt", seo.render_llms(ed, arts))
        write(dest / "llms-full.txt", seo.render_llms_full(ed, arts))
        edition_lastmods[ed["cc"]] = max(lastmods.values()) if lastmods else i18n_dato

    write(OUT / "sitemap.xml", seo.render_sitemap_index(
        max([hub_dato] + list(edition_lastmods.values()) + [lm for _p, lm in file_lastmods]),
        edition_lastmods, indexable_ccs))
    nf = render.layout(EDITIONS[0], "/", t(EDITIONS[0]["lang"], "not_found"),
                       f'<header class="page-head"><h1>{dk.esc(t("en", "not_found"))}</h1>'
                       f'<p><a href="/">{dk.esc(t("en", "go_home"))}</a></p></header>',
                       robots="noindex")
    write(OUT / "404.html", nf)
    mapping = headers.fingerprint_static(STATIC, OUT / "static")
    for html_path in OUT.rglob("*.html"):
        text = html_path.read_text(encoding="utf-8")
        rewritten = headers.rewrite_asset_urls(text, mapping)
        if rewritten != text:
            html_path.write_text(rewritten, encoding="utf-8")
    (OUT / ".nojekyll").write_text("")
    n_arts = sum(len(v) for v in articles_by_cc.values())
    print(f"Bygget The Euro Post: {len(EDITIONS)} udgaver, {n_arts} artikler til {OUT}")


if __name__ == "__main__":
    build()
