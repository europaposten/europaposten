"""Load Euro Post articles from content/euro-post/<cc>/artikler/."""
from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import urlsplit

import build

from .editions import EDITION_BY_CC
from .i18n import sections_for, t
from .stories import parse_scope, parse_story, validate_story_clusters
from .story_files import is_overlay, load_stories, merge_overlay

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content" / "euro-post"
IMAGES = ROOT / "content" / "billeder"

TYPE_KEYS = {
    "nyhed": "type_nyhed",
    "analyse": "type_analyse",
    "forklaring": "type_forklaring",
    "faktatjek": "type_faktatjek",
    "long-read": "type_long_read",
}


# DK-udgaven på theeuropost.eu spejler Europaposten: den læser de samme
# filer som europaposten.dk (content/artikler/) i stedet for en separat
# kopi under content/euro-post/dk/. De danske filer har ikke de
# euro-post-specifikke felter, så de sættes som defaults her; eksplicitte
# værdier i en fil vinder altid og valideres som for andre udgaver.
DK_DEFAULTS = {"lang": "da", "country": "DK", "edition": "euro-post"}


# The Euro Post kopierer kun originalbillederne til /billeder/ i roden.
INLINE_IMG_RE = re.compile(
    r'(<figure class="story-illustration inline-illustration"><img )src="\.\./\.\./billeder/([^"]+)"'
    r'(?: srcset="[^"]*" sizes="[^"]*")?'
)


def euro_inline_images(body_html: str) -> str:
    return INLINE_IMG_RE.sub(lambda m: f'{m.group(1)}src="/billeder/{m.group(2)}"', body_html)


def _blank_ill(meta: dict) -> bool:
    """Overlayet har ikke selv valgt en illustration."""
    return not str(meta.get("_overlay_illustration", "") or "").strip()


class EuroArticle:
    def __init__(self, path: Path, edition: dict, defaults: dict | None = None):
        meta, body = build.parse_front_matter(path.read_text(encoding="utf-8"), path)
        # Overlay til en fælles historiefil: arv alt, som overlayet ikke selv har.
        story_file = None
        if not defaults and is_overlay(meta):
            meta, body, story_file = merge_overlay(meta, body, edition, path)
        self.story_file = story_file
        for key, value in (defaults or {}).items():
            if not str(meta.get(key, "")).strip():
                meta[key] = value
        for req in ("title", "date", "summary", "section", "lang", "country", "edition"):
            if req not in meta:
                raise ValueError(f"{path.name}: mangler feltet '{req}' i front matter")
        if str(meta["edition"]).strip() != "euro-post":
            raise ValueError(f"{path.name}: edition skal være euro-post")
        if str(meta["lang"]).strip() != edition["lang"]:
            raise ValueError(f"{path.name}: lang skal være {edition['lang']}")
        if str(meta["country"]).strip().upper() != edition["country"]:
            raise ValueError(f"{path.name}: country skal være {edition['country']}")
        sections = sections_for(edition["lang"])
        if defaults:
            sections = {**sections, "klar-tale": "Klar Tale"}
        if meta["section"] not in sections:
            raise ValueError(f"{path.name}: ukendt sektion '{meta['section']}'")
        self.path = path
        self.edition = edition
        self.title = meta["title"]
        self.summary = meta["summary"]
        self.description = (meta.get("description") or "").strip()
        self.section = meta["section"]
        self.section_name = sections[self.section]
        self.date = build.parse_dato(meta["date"])
        upd = meta.get("updated")
        self.updated = build.parse_dato(upd) if upd else None
        if self.updated is not None and self.updated <= self.date:
            self.updated = None
        self.modified = self.updated or self.date
        self.author = meta.get("author", "The Euro Post")
        raw_type = build.slugify(meta.get("type", "nyhed"))
        if raw_type in TYPE_KEYS:
            self.type = raw_type
            self.type_name = t(edition["lang"], TYPE_KEYS[self.type])
        elif defaults:
            # Spejlede DK-typer (fx ministersvar, dagens-tegning) findes ikke
            # i euro-post-i18n; behold det danske navn i stedet for "Nyhed".
            self.type = raw_type
            self.type_name = str(meta.get("type", "Nyhed")).strip()
        else:
            self.type = "nyhed"
            self.type_name = t(edition["lang"], TYPE_KEYS[self.type])
        self.kicker = meta.get("kicker", "")
        self.draft = str(meta.get("draft", "nej")).lower() in ("ja", "yes", "true")
        self.featured = str(meta.get("featured", "nej")).lower() in ("ja", "yes", "true")
        self.sources = [build.parse_source(s) for s in meta.get("sources", []) or []]
        # Dagens tegning er satiretegning med kreditering, ikke en nyhed
        # med kilder; den udgives uden sources paa europaposten.dk.
        if not self.draft and not self.sources and raw_type != "dagens-tegning":
            raise ValueError(f"{path.name}: udgivet artikel skal have mindst én kilde")
        self.kort_fortalt = [str(x).strip() for x in meta.get("kort_fortalt", []) or [] if str(x).strip()]
        self.faq = [tuple(x.strip() for x in f.split("|", 1)) for f in meta.get("faq", []) or [] if "|" in str(f)]
        self.corrections = [tuple(x.strip() for x in c.split("|", 1)) for c in meta.get("rettelser", []) or [] if "|" in c]
        self.slug = meta.get("slug") or build.slugify(self.title)
        ill = (meta.get("illustration") or "").strip()
        self.illustration = ill.lstrip("/") if ill else ""
        if self.illustration.startswith("billeder/"):
            self.illustration = self.illustration[len("billeder/"):]
        self.illustration_alt = (meta.get("illustration_alt") or "").strip()
        self.illustration_credit = (meta.get("illustration_credit") or "").strip()
        self.illustration_source = IMAGES / self.illustration if self.illustration else None
        self.image_url = f"/billeder/{self.illustration}" if self.illustration else ""
        if self.illustration.startswith("grafik/"):
            name = self.illustration[len("grafik/"):]
            if not name or Path(name).name != name or name in (".", ".."):
                raise ValueError(f"{path.name}: ugyldig graf '{self.illustration}'")
            self.illustration_source = CONTENT / edition["cc"] / "grafik" / name
            self.image_url = f"/{edition['cc']}/grafik/{name}"
            if not self.illustration_source.is_file():
                raise ValueError(f"{path.name}: grafen '{self.illustration}' findes ikke")
        elif (self.illustration and not (IMAGES / self.illustration).exists()
              and not (story_file is not None and story_file.template and _blank_ill(meta))):
            raise ValueError(f"{path.name}: billedet '{self.illustration}' findes ikke i content/billeder/")
        # SVG-skabelon i historiefilen: én graf, lokaliseret pr. udgave ved bygning.
        self.generated_svg = None
        if story_file is not None and story_file.template and _blank_ill(meta):
            name = story_file.svg_output_name(edition)
            self.generated_svg = story_file.render_svg(edition)
            self.illustration = name
            self.illustration_source = None
            self.image_url = f"/billeder/{name}"
        self.illustration_caption = (meta.get("illustration_caption") or "").strip()
        canonical = str(meta.get("canonical") or "").strip()
        if canonical:
            parsed = urlsplit(canonical)
            if parsed.scheme != "https" or not parsed.netloc or any(c.isspace() for c in canonical):
                raise ValueError(f"{path.name}: canonical skal være en absolut https-URL")
        self.canonical = canonical
        self.seo_title = str(meta.get("seo_title") or "").strip()
        self.story = parse_story(meta, path)
        self.scope = parse_scope(meta, path, self.date, self.story)
        self.body_md = body
        self.body_html = euro_inline_images(build.markdown(body))
        words = len(re.findall(r"\w+", body))
        self.minutes = max(1, round(words / 200))
        self.url = f"artikler/{self.slug}/"
        self.lang = edition["lang"]
        self.country = edition["country"]


def load_edition_articles(edition: dict, include_drafts: bool = False) -> list[EuroArticle]:
    if edition["cc"] == "dk":
        # Spejling: samme kilde som europaposten.dk, med DK-defaults.
        folder = CONTENT.parent / "artikler"
        defaults = DK_DEFAULTS
    else:
        folder = CONTENT / edition["cc"] / "artikler"
        defaults = None
    arts = []
    if folder.exists():
        for p in sorted(folder.glob("*.md")):
            a = EuroArticle(p, edition, defaults=defaults)
            if a.draft and not include_drafts:
                continue
            if defaults and build.er_klar_tale(a):
                # Klar Tale har eget omraade paa europaposten.dk og holdes
                # ude af forside/arkiv/RSS der; samme afgraensning her, saa
                # DK-forsiden ikke afviger. Eget klar-tale-omraade paa
                # theeuropost.eu er et separat tiltag.
                continue
            arts.append(a)
    slugs = [a.slug for a in arts]
    dups = {s for s in slugs if slugs.count(s) > 1}
    if dups:
        raise ValueError(f"{edition['cc']}: samme slug bruges flere gange: {dups}")
    arts.sort(key=lambda a: a.date, reverse=True)
    return arts


def load_all_articles() -> dict[str, list[EuroArticle]]:
    load_stories(refresh=True)
    articles = {cc: load_edition_articles(ed) for cc, ed in EDITION_BY_CC.items()}
    validate_story_clusters(articles)
    return articles
