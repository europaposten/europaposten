"""Fælles historiefil for pan-EU-historier i The Euro Post.

En historie i flere udgaver består af:
  content/euro-post/stories/<story-id>/story.md   fælles fakta: dato, sektion, illustration,
                                                  fælles kilder, billedtekster pr. sprog/udgave,
                                                  evt. SVG-skabelon og tekster pr. sprog
  content/euro-post/<cc>/artikler/<slug>.md       overlay pr. udgave: story: <id>, title, summary,
                                                  slug, lokale kilder og den lokale tekst

Ved bygning flettes overlayet med historiefilen. Felter, som overlayet ikke selv har,
arves fra historiefilen. Artikler uden historiefil (også med story:) læses som hidtil.
Danmark skrives kun i content/artikler/ og flettes ikke.
"""
from __future__ import annotations

import difflib
import html
import re
from pathlib import Path

import build

from .editions import EDITION_BY_CC

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content" / "euro-post"
STORIES = CONTENT / "stories"
IMAGES = ROOT / "content" / "billeder"

# Skalarfelter, der arves fra historiefilen, når overlayet ikke har dem.
INHERIT = (
    "date", "updated", "section", "type", "author", "scope", "draft", "featured",
    "illustration", "illustration_alt", "illustration_credit", "illustration_caption",
    "illustration_photographer", "illustration_license", "illustration_license_url",
    "illustration_source", "kicker",
)
# Felter, der kan oversættes: <felt>.<cc> eller <felt>.<lang> i historiefilen.
LOCALIZED = ("illustration_caption", "illustration_alt", "illustration_credit", "kicker")
PLACEHOLDER_RE = re.compile(r"\{\{\s*([A-Za-z0-9_.-]+)\s*\}\}")
STORY_BODY_MARK = "{{story}}"


def _blank(value) -> bool:
    if value is None:
        return True
    if isinstance(value, list):
        return not [v for v in value if str(v).strip()]
    return not str(value).strip()


def _clean(value) -> str:
    return str(value or "").strip().strip('"').strip("'").strip()


class Story:
    def __init__(self, path: Path):
        self.path = path
        self.dir = path.parent
        self.id = path.parent.name
        self.meta, self.body = build.parse_front_matter(path.read_text(encoding="utf-8"), path)
        declared = _clean(self.meta.get("story"))
        if declared and declared != self.id:
            raise ValueError(f"{path}: story skal være mappenavnet '{self.id}' (er {declared!r})")
        raw = self.meta.get("editions", "all")
        if isinstance(raw, list):
            editions = [_clean(x).lower() for x in raw if _clean(x)]
        else:
            text = _clean(raw).lower()
            editions = ["all"] if text in ("", "all", "alle") else [x.strip() for x in text.split(",") if x.strip()]
        if editions == ["all"]:
            self.editions = set(EDITION_BY_CC)
        else:
            unknown = [cc for cc in editions if cc not in EDITION_BY_CC]
            if unknown:
                raise ValueError(f"{path}: ukendte udgaver i editions: {', '.join(unknown)}")
            self.editions = set(editions)
        self.template = _clean(self.meta.get("illustration_template"))

    def applies_to(self, cc: str) -> bool:
        return cc in self.editions

    def localized(self, key: str, edition: dict):
        cc, lang = edition["cc"], edition["lang"]
        for suffix in (cc, lang):
            value = self.meta.get(f"{key}.{suffix}")
            if not _blank(value):
                return value
        return self.meta.get(key)

    def shared_sources(self, edition: dict) -> list[str]:
        value = self.localized("sources", edition)
        if _blank(value):
            return []
        return [str(v) for v in value] if isinstance(value, list) else [str(value)]

    # ---- SVG-skabelon -------------------------------------------------
    def svg_strings(self, edition: dict) -> dict[str, str]:
        """Tekster til SVG-skabelonen: svg.<lang>.<nøgle>, svg.<cc>.<nøgle> vinder over sprog, en er fallback."""
        table: dict[str, dict[str, str]] = {}
        for key, value in self.meta.items():
            if not key.startswith("svg."):
                continue
            parts = key.split(".", 2)
            if len(parts) != 3:
                continue
            table.setdefault(parts[1].lower(), {})[parts[2]] = str(value)
        merged: dict[str, str] = {}
        for scope in ("en", edition["lang"], edition["cc"]):
            merged.update(table.get(scope, {}))
        return merged

    def render_svg(self, edition: dict) -> str:
        tpl_path = self.dir / self.template
        if not tpl_path.is_file():
            raise ValueError(f"{self.path}: SVG-skabelonen '{self.template}' findes ikke")
        strings = self.svg_strings(edition)
        missing: list[str] = []

        def repl(m):
            key = m.group(1)
            if key not in strings:
                missing.append(key)
                return m.group(0)
            return html.escape(strings[key], quote=True)

        out = PLACEHOLDER_RE.sub(repl, tpl_path.read_text(encoding="utf-8"))
        if missing:
            raise ValueError(
                f"{self.path}: SVG-skabelonen mangler tekst for {edition['cc']}: {', '.join(sorted(set(missing)))}"
            )
        return out

    def svg_output_name(self, edition: dict) -> str:
        return f"stories/{self.id}/{edition['cc']}.svg"


_CACHE: dict[str, Story] | None = None


def load_stories(refresh: bool = False) -> dict[str, Story]:
    global _CACHE
    if _CACHE is None or refresh:
        stories: dict[str, Story] = {}
        if STORIES.is_dir():
            for path in sorted(STORIES.glob("*/story.md")):
                story = Story(path)
                stories[story.id] = story
        _CACHE = stories
    return _CACHE


def is_overlay(meta: dict) -> bool:
    sid = _clean(meta.get("story"))
    return bool(sid) and sid in load_stories()


def merge_overlay(meta: dict, body: str, edition: dict, path: Path) -> tuple[dict, str, Story]:
    """Flet et overlay med sin historiefil. Overlayets egne værdier vinder altid."""
    sid = _clean(meta.get("story"))
    story = load_stories().get(sid)
    if story is None:
        raise ValueError(f"{path.name}: historiefilen content/euro-post/stories/{sid}/story.md findes ikke")
    cc = edition["cc"]
    if not story.applies_to(cc):
        raise ValueError(f"{path.name}: historien '{sid}' gælder ikke for udgaven {cc} (se editions i story.md)")
    merged = dict(meta)
    merged["_overlay_illustration"] = str(meta.get("illustration") or "").strip()
    for key in INHERIT:
        if not _blank(merged.get(key)):
            continue
        value = story.localized(key, edition) if key in LOCALIZED else story.meta.get(key)
        if not _blank(value):
            merged[key] = value
    # Fælles kilder først, derefter overlayets lokale kilder.
    local = merged.get("sources") or []
    if isinstance(local, str):
        local = [local]
    shared = story.shared_sources(edition)
    seen = set()
    sources = []
    for item in list(shared) + list(local):
        if item not in seen:
            seen.add(item)
            sources.append(item)
    merged["sources"] = sources
    # Udgavens identitet kommer fra mappen, ikke fra filen.
    merged.setdefault("edition", "euro-post")
    if _blank(merged.get("edition")):
        merged["edition"] = "euro-post"
    if _blank(merged.get("lang")):
        merged["lang"] = edition["lang"]
    if _blank(merged.get("country")):
        merged["country"] = edition["country"]
    if _blank(merged.get("scope")):
        merged["scope"] = "eu"
    if _blank(merged.get("slug")):
        merged["slug"] = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", path.stem)
    # Brødtekst: overlayet er selve artiklen for udgaven. {{story}} kan indsætte fælles
    # afsnit (fx en tabel), men den fælles tekst bruges aldrig alene som udgavens artikel.
    if not body.strip():
        raise ValueError(
            f"{path.name}: overlayet til '{sid}' har ingen egen tekst. Hver udgave skal have sin egen "
            "lokale vinkel; den fælles tekst bruges ikke som artikel."
        )
    if STORY_BODY_MARK in body:
        body = body.replace(STORY_BODY_MARK, story.body.strip())
    merged["_overlay_sources"] = list(local)
    merged["_overlay_body"] = body
    draft = str(merged.get("draft", "nej")).strip().lower() in ("ja", "yes", "true")
    problems = local_angle_problems(meta, body, story, edition, path)
    if problems and not draft:
        raise ValueError("; ".join(problems))
    return merged, body, story


MIN_LOCAL_WORDS = 60
MAX_SHARED_SIMILARITY = 0.6


def _words(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())


def _without_numbers(text: str) -> str:
    return re.sub(r"\d+([.,]\d+)?", "#", " ".join(_words(text)))


def local_angle_problems(meta: dict, body: str, story: "Story", edition: dict, path: Path) -> list[str]:
    """Krav til national vinkel i et overlay (Silas, 30.12.2026).

    - lokal rubrik (title) og lokal indledning (summary)
    - mindst én lokal kilde i overlayet selv
    - en substantiel lokal tekst (mindst MIN_LOCAL_WORDS ord ud over evt. indsat fælles tekst)
    - teksten må ikke bare være den fælles tekst med udskiftede tal
    """
    name = f"{edition['cc']}/{path.name}"
    problems = []
    for key in ("title", "summary"):
        if _blank(meta.get(key)):
            problems.append(f"{name}: overlayet mangler lokal {key}")
    local_sources = meta.get("sources") or []
    if isinstance(local_sources, str):
        local_sources = [local_sources]
    if not [x for x in local_sources if str(x).strip()]:
        problems.append(f"{name}: overlayet har ingen lokal kilde")
    own = body
    shared = story.body.strip()
    if shared:
        own = own.replace(shared, "\n\n")
    # Kildelinjen nederst tæller ikke som lokal tekst.
    paragraphs = [x for x in re.split(r"\n\s*\n", own) if x.strip()]
    if paragraphs and re.match(r"^\*\*[^*]+:\*\*", paragraphs[-1].strip()) and "](http" in paragraphs[-1]:
        paragraphs = paragraphs[:-1]
    local_words = len(_words("\n".join(paragraphs)))
    if local_words < MIN_LOCAL_WORDS:
        problems.append(
            f"{name}: den lokale vinkel er for kort ({local_words} ord, mindst {MIN_LOCAL_WORDS}). "
            "Skriv et substantielt lokalt afsnit om nationale regler, myndigheder, konsekvenser, debat eller aktører."
        )
    if shared:
        ratio = difflib.SequenceMatcher(None, _without_numbers(shared), _without_numbers(body)).ratio()
        if ratio > MAX_SHARED_SIMILARITY:
            problems.append(
                f"{name}: teksten ligner den fælles tekst for meget ({ratio:.0%}), også uden tal. "
                "Hver udgave skal have sin egen nationale vinkel."
            )
    return problems
