#!/usr/bin/env python3
"""Europaposten – lille statisk site-generator uden eksterne afhængigheder.

Brug:
    python3 build.py                 Byg hele sitet til mappen ./public
    python3 build.py ny "Overskrift" [sektion]
                                     Opret en ny artikel-skabelon i content/artikler/
    python3 build.py serve [port]    Byg og start en lokal webserver (standard: 8080)

Artikler er Markdown-filer med "front matter" øverst (se README.md).
Kræver kun Python 3.9+ (standardbiblioteket).
"""
from __future__ import annotations

import configparser
import datetime as dt
import html
import re
import shutil
import subprocess
import csv
import json
import sys
import unicodedata
from email.utils import format_datetime
from pathlib import Path
from zoneinfo import ZoneInfo

try:  # Pillow er valgfri: uden den bygges sitet som før, bare uden responsive billedstørrelser
    from PIL import Image, ImageOps
except ImportError:  # pragma: no cover
    Image = None
    ImageOps = None

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content" / "artikler"
IMAGES = ROOT / "content" / "billeder"
STATIC = ROOT / "static"
OUT = ROOT / "public"
TZ = ZoneInfo("Europe/Copenhagen")

UGEDAGE = ["mandag", "tirsdag", "onsdag", "torsdag", "fredag", "lørdag", "søndag"]
MAANEDER = ["januar", "februar", "marts", "april", "maj", "juni", "juli",
            "august", "september", "oktober", "november", "december"]


# ---------------------------------------------------------------- konfiguration
def load_config():
    cp = configparser.ConfigParser(inline_comment_prefixes=(";",))
    cp.optionxform = str  # bevar store/små bogstaver
    cp.read(ROOT / "config.ini", encoding="utf-8")
    site = dict(cp["site"])
    site["base_url"] = site.get("base_url", "").rstrip("/")
    site["vis_annoncepladser"] = site.get("vis_annoncepladser", "nej").lower() in ("ja", "yes", "true", "1")
    site["cf_analytics_token"] = site.get("cf_analytics_token", "").strip()
    site["ga4_measurement_id"] = site.get("ga4_measurement_id", "").strip()
    site.setdefault("seo_undertitel", "EU-nyheder med dansk vinkel")
    site.setdefault("seo_beskrivelse", site["beskrivelse"])
    sections = dict(cp["sektioner"])
    red = dict(cp["redaktion"]) if cp.has_section("redaktion") else {}
    site["redaktoer"] = red.get("ansvarshavende", "").strip()
    site["redaktoer_titel"] = red.get("titel", "Ansvarshavende redaktør").strip()
    site["anmeldt_pressenaevnet"] = red.get("anmeldt_pressenaevnet", "").strip()
    return site, sections


# Artikeltyper (front matter 'type'). Rækkefølgen bruges på oversigtssider.
ARTIKELTYPER = {
    "nyhed": "Nyhed", "analyse": "Analyse", "forklaring": "Forklaring",
    "faktatjek": "Faktatjek", "ministersvar": "Ministersvar", "long-read": "Long read",
    "dagens-tegning": "Dagens tegning", "ugen-i-eu": "Ugen i EU", "klar-tale": "Klar Tale",
    "kronik": "Kronik",
}

# Klar Tale (løsning 1): kun /klar-tale/ og egne URL'er, ikke
# forside/arkiv/kategori-lister/hoved-RSS.
def er_klar_tale(a):
    return (getattr(a, "type", "") == "klar-tale" or getattr(a, "section", "") == "klar-tale"
            or getattr(a, "slug", "").startswith("klar-tale-"))

def uden_klar_tale(arts):
    return [a for a in arts if not er_klar_tale(a)]


# Sager: løbende historier med egen side på /sag/<slug>/. Artikler knyttes til med 'sag: slug, slug' i front matter.
SAGER = {
    "budgetregler": ("Gæld og budgetregler", "EU's budgetregler, den danske budgetlov og hvordan oprustningen presser de offentlige finanser."),
    "eu-budget": ("EU-budgettet", "Forhandlingerne om EU's årsbudgetter og det næste langtidsbudget for 2028–2034: regeringens krav om et lavere udgiftsniveau, Parlamentets krav om mere og det irske formandskabs forhandlingsboks."),
    "groenland": ("Grønland og EU", "EU's voksende engagement i Grønland – fra Kommissionens udspil og beredskabssamarbejde til påvirkningsforsøg og stormagtspres."),
    "forsvar-droner": ("Forsvar og droner", "Droneobservationerne over Danmark, Borris-sagen og EU's nye forsvarsprojekter og -programmer – og hvor Danmark er med."),
    "klimaregler": ("Klimaregler under pres", "Udskydelser og lempelser af EU's klimalove – metan, kvotehandel, ETS2 og CO2-krav til biler – og hvor Danmark og de danske MEP'er står."),
    "udrejsecentre": ("Udrejsecentre og Rwanda", "EU's nye udsendelsesregler, udrejsecentre uden for EU og Danmarks forhandlinger med Rwanda – og hvad retsforbeholdet betyder."),
    "rusland": ("Rusland og hybride trusler", "Russisk påvirkning, valg og hybride angreb – og hvordan Danmark og EU svarer igen."),
    "inflation": ("Inflation", "Forbrugerpriserne i EU og Danmark, målt med det harmoniserede forbrugerprisindeks (HICP)."),
}
# Entiteter til NewsArticle-schema (about/mentions). Kun kerneinstitutioner
# med Wikidata-sameAs (ID'er verificeret på wikidata.org 15. dec. 2026).
# En entitet tages kun med, når den nævnes eksplicit i artiklens front
# matter (kicker, titel, manchet, sag-navn eller sektion) - aldrig ud fra
# brødteksten, så schemaet ikke påstår mere, end artiklen selv signalerer.
ENTITETER = [
    ("Europa-Kommissionen", "https://www.wikidata.org/wiki/Q8880",
     ("europa-kommissionen", "eu-kommissionen", "kommissionen")),
    ("Europa-Parlamentet", "https://www.wikidata.org/wiki/Q8889",
     ("europa-parlamentet", "eu-parlamentet", "parlamentet")),
    ("Det Europæiske Råd", "https://www.wikidata.org/wiki/Q8886",
     ("det europæiske råd", "europæiske råd")),
    ("Folketinget", "https://www.wikidata.org/wiki/Q209151",
     ("folketinget", "folketing")),
    ("Danmarks Nationalbank", "https://www.wikidata.org/wiki/Q683252",
     ("danmarks nationalbank", "nationalbanken")),
    ("Eurostat", "https://www.wikidata.org/wiki/Q217659",
     ("eurostat",)),
]


def artikel_entiteter(a):
    """Schema.org-entiteter fra front matter, i nævnelsesrækkefølge.

    Første entitet bruges som 'about', resten som 'mentions'.
    """
    felter = [a.kicker, a.title, a.summary,
              " ".join(SAGER[s][0] for s in a.sager if s in SAGER),
              a.section_name]
    fundne = []
    for felt in felter:
        tekst = (felt or "").casefold()
        hits = []
        for navn, same_as, aliaser in ENTITETER:
            for alias in aliaser:
                m = re.search(r"(?<![0-9a-zæøå-])" + re.escape(alias) + r"s?(?![0-9a-zæøå-])", tekst)
                if m:
                    hits.append((m.start(), navn, same_as))
                    break
        for _, navn, same_as in sorted(hits):
            if navn not in [e["name"] for e in fundne]:
                fundne.append({"@type": "Organization", "name": navn, "sameAs": same_as})
    return fundne


# Introtekst på sektionssider (valgfri). Sektioner uden tekst får standardteksten.
SEKTION_BESKRIVELSE = {
    "bag-facaden": "Bag facaden graver i EU-maskinens kroge: lobbymøder, MEP'ernes løn og tillæg, interesseerklæringer, gaver, rejser og dyre projekter. Skarp i tonen, præcis i fakta: Alt bygger på offentlige registre, regnskaber og afstemninger, som vi linker til. Vi omtaler kun folks offentlige virke – aldrig deres privatliv – og den, historien handler om, får sin side med.",
}
# Meta description til sektionssiderne (den synlige introtekst ovenfor er uændret).
SEKTION_META = {
    "politik": "EU-politik med dansk vinkel: hvad Kommissionen, Rådet og Parlamentet beslutter, og hvad danske ministre og MEP'er gør.",
    "oekonomi": "EU's økonomi set fra Danmark: budget, moms, afgifter, inflation og EU-grafer, der sammenligner Danmark med de andre lande.",
    "migration": "EU's migrations- og asylpolitik med dansk vinkel: migrationspagten, tilbagesendelser, udrejsecentre og retsforbeholdet.",
    "klima-miljoe": "EU's klima- og miljøregler og hvad de betyder for Danmark: kvotehandel, CO2-krav, landbrug, fiskeri og energi.",
    "forsvar": "EU's forsvar og sikkerhed med dansk vinkel: Ukraine, droner, oprustning, sanktioner og Danmarks forsvarspolitik.",
    "bag-facaden": "Bag facaden graver i EU-maskinens kroge: lobbymøder, MEP'ernes tillæg, gaver og dyre projekter. Bygget på offentlige registre.",
}
TYPE_BESKRIVELSE = {
    "nyhed": "Nyheder om beslutninger, afstemninger og forslag i EU – med dansk vinkel og link til primærkilderne.",
    "analyse": "Analyser sætter en EU-sag i perspektiv. De er tydeligt markeret som analyse og holdt adskilt fra nyhedsstoffet.",
    "forklaring": "Forklaringer gør en EU-sag eller et begreb forståeligt fra bunden – med dansk vinkel og link til primærkilderne.",
    "faktatjek": "Faktatjek efterprøver konkrete påstande om EU mod primærkilderne og viser, hvad der holder, og hvad der ikke gør.",
    "ministersvar": "Her samler Europaposten danske ministres officielle svar til Folketinget og Europaudvalget om EU-sager. Hver artikel gennemgår svaret i egne ord, forklarer betydningen for Danmark og linker direkte til kilden på ft.dk.",
    "long-read": "Længere, gennemresearchede artikler om de store EU-sager med dansk vinkel og en samlet kildeliste.",
    "ugen-i-eu": "Ugen i EU er søndagens overblik over den kommende uges ministermøder, topmøder, afstemninger og danske EU-sager – med link til Rådets, Parlamentets og Folketingets egne sider.",
    "klar-tale": "Nyheder skrevet i let dansk: letlæste nyheder om kommunen, dine rettigheder og EU.",
    "kronik": "Kronikker er gæsteindlæg fra eksterne skribenter. De udtrykker skribentens egen holdning, ikke Europapostens. Kronikkerne samles på siden Kronikker.",
    "dagens-tegning": "Dagens satiriske tegning om en aktuel EU-sag – med kort kommentar og link til artiklen bag. Tegningerne viser aldrig genkendelige virkelige personer.",
}


def cookie_banner(site, root) -> str:
    """Samtykkebanner til Google Analytics 4. Skjult som udgangspunkt; cookie-samtykke.js viser det,
    hvis den besøgende ikke har valgt endnu. GA4 indlæses kun efter 'Accepter statistik'."""
    if not site.get("ga4_measurement_id"):
        return ""
    mid = esc(site["ga4_measurement_id"])
    return (
        '<div id="cookie-banner" class="cookie-banner" role="dialog" aria-modal="false" '
        'aria-labelledby="cookie-banner-titel" aria-describedby="cookie-banner-tekst" hidden>'
        '<div class="cookie-banner-indhold">'
        '<h2 id="cookie-banner-titel" tabindex="-1">Cookies til statistik</h2>'
        '<p id="cookie-banner-tekst">Vi tæller besøg med Cloudflare Web Analytics, som ikke bruger cookies. '
        'Hvis du siger ja, bruger vi også Google Analytics til at se, hvilke sider der bliver læst, og hvor besøgene kommer fra. '
        'Google Analytics sætter cookies i din browser. Siger du nej, virker sitet præcis som ellers. '
        'Du kan altid ændre dit valg under Cookieindstillinger nederst på siden. '
        f'<a href="{root}privatlivspolitik/#3-cookies-og-google-analytics">Læs om cookies og privatliv</a></p>'
        '<div class="cookie-banner-knapper">'
        '<button type="button" class="cookie-knap" data-cookie-accepter>Accepter statistik</button>'
        '<button type="button" class="cookie-knap" data-cookie-afvis>Afvis</button>'
        '</div></div></div>\n'
        f'<script src="{root}static/cookie-samtykke.js" data-maale-id="{mid}" defer></script>'
    )


def analytics_snippet(site) -> str:
    """Cloudflare Web Analytics: cookiefri, ingen persondata. Tom, hvis token mangler."""
    tok = site.get("cf_analytics_token", "")
    if not tok:
        return ""
    return ("<script defer src=\"https://static.cloudflareinsights.com/beacon.min.js\" "
            f"data-cf-beacon='{{\"token\": \"{esc(tok)}\"}}'></script>")


# ---------------------------------------------------------------- hjælpere
def slugify(text: str) -> str:
    text = text.lower()
    for a, b in (("æ", "ae"), ("ø", "oe"), ("å", "aa"), ("ü", "u"), ("ö", "o"), ("ä", "a")):
        text = text.replace(a, b)
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    if len(text) > 60:  # klip ved et ordskel
        text = text[:60].rsplit("-", 1)[0]
    return text.strip("-") or "artikel"


def dansk_dato(d: dt.datetime, med_ugedag=False, med_tid=False) -> str:
    s = f"{d.day}. {MAANEDER[d.month - 1]} {d.year}"
    if med_ugedag:
        s = f"{UGEDAGE[d.weekday()].capitalize()} {s}"
    if med_tid:
        s += f" kl. {d:%H.%M}"
    return s


def esc(s) -> str:
    return html.escape(str(s), quote=True)


# ---------------------------------------------------------------- front matter
def parse_front_matter(text: str, path: Path):
    """Simpel YAML-agtig parser: 'nøgle: værdi' og lister med '- '."""
    if not text.startswith("---"):
        raise ValueError(f"{path.name}: mangler front matter (skal starte med ---)")
    # Del kun ved linjer, der består af "---" (URL'er kan indeholde "---")
    _, fm, body = re.split(r"^---[ \t]*$", text, maxsplit=2, flags=re.M)
    meta, current_list = {}, None
    for raw in fm.strip().splitlines():
        line = raw.rstrip()
        if not line.strip() or line.strip().startswith("#"):
            continue
        if line.lstrip().startswith("- ") and current_list is not None:
            meta[current_list].append(line.lstrip()[2:].strip())
            continue
        key, _, val = line.partition(":")
        key, val = key.strip(), val.strip()
        if val == "":
            meta[key] = []
            current_list = key
        else:
            current_list = None
            if len(val) >= 2 and val[0] == val[-1] and val[0] in "\"'":
                val = val[1:-1]
            meta[key] = val
    return meta, body.strip()


def parse_source(item: str):
    """'Titel | https://url' -> (titel, url)."""
    if "|" in item:
        title, url = item.rsplit("|", 1)
        return title.strip(), url.strip()
    return item, item


# ---------------------------------------------------------------- mini-markdown
def inline_md(s: str) -> str:
    s = esc(s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+|mailto:[^)\s]+|/[^)\s]*)\)",
               lambda m: f'<a href="{m.group(2)}"' + (' rel="noopener" target="_blank"' if m.group(2).startswith("http") else "") + f">{m.group(1)}</a>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![*\w])\*(?!\s)(.+?)(?<!\s)\*(?![*\w])", r"<em>\1</em>", s)
    return s


# Citatboks: en blockquote, hvis sidste linje starter med "— " (lang tankestreg) eller "-- ",
# bliver til et fremhævet citat med afsender. Uden afsenderlinje: almindelig blockquote.
# (Kort tankestreg "– " bruges ikke, fordi den er dansk replikstreg i citater.)
ATTRIB_RE = re.compile(r"^(?:—|--)\s*(.+)$")


def render_quote(lines) -> str:
    lines = [l for l in lines if l]
    attrib = None
    if len(lines) >= 2:
        m = ATTRIB_RE.match(lines[-1])
        if m:
            attrib, lines = m.group(1).strip(), lines[:-1]
    text = inline_md(" ".join(lines))
    if not attrib:
        return f"<blockquote><p>{text}</p></blockquote>"
    # Fjern eventuelle anførselstegn rundt om citatet – citatboksen tegner selv sit tegn
    text = re.sub(r'^(?:&quot;|[”“»«"])\s*|\s*(?:&quot;|[”“»«"])$', "", text)
    return (f'<figure class="pullquote"><blockquote><p>{text}</p></blockquote>'
            f'<figcaption>— {inline_md(attrib)}</figcaption></figure>')


FAKTA_RE = re.compile(r"^:::fakta[ \t]*(.*?)[ \t]*\n(.*?)\n:::[ \t]*$", re.M | re.S)
# Kun lokale grafpakker under /data/eu-platform/. Fremmede URL'er bliver ved med at være escaped tekst.
EU_DATA_CHART_RE = re.compile(
    r'^<div class="eu-data-chart" data-src="(/data/eu-platform/[A-Za-z0-9._/-]+\.json)"></div>$'
)
EU_DATA_BOARD_RE = re.compile(
    r'^<div class="eu-data-board" data-eu-data-board'
    r'(?: data-manifest="/data/eu-platform/manifest\.json")?></div>$'
)
EU_DATA_PACK_RE = re.compile(
    r'^<div class="eu-data-pack" data-eu-data-pack="(energy|ted|lobby|sanctions)"'
    r' data-src="(/data/eu-platform/packs/[A-Za-z0-9._/-]+\.json)"></div>$'
)
# "Det ved vi – og det ved vi ikke" og "Det ved vi / Det ved vi ikke".
VIDEN_TITLE_RE = re.compile(r"^det ved vi\b", re.I)
VIDEN_ITEM_RE = re.compile(
    r"^(?:(?P<bullet>[-*])[ \t]+)?\*\*(?P<label>[^*\n:]+):\*\*[ \t]*(?P<rest>\S.*)$"
)


def _viden_kind(label: str) -> str:
    key = label.casefold().strip()
    if key in ("vi ved ikke", "det ved vi ikke"):
        return "viden-ikke"
    if key in ("vi ved", "det ved vi"):
        return "viden-ved"
    return "viden-note"


def render_viden_factbox(title: str, body: str, n: int) -> str | None:
    """Gruppér Vi ved / Vi ved ikke én gang, når boksen følger det faste mønster.

    Falder tilbage til den almindelige faktaboks, hvis en linje ikke er et
    mærket punkt eller afsnit. Selve sætningerne og linkene ændres ikke.
    """
    if not VIDEN_TITLE_RE.match(title.strip()):
        return None
    parsed = []
    for raw in body.splitlines():
        line = raw.strip()
        if not line:
            continue
        m = VIDEN_ITEM_RE.match(line)
        if not m:
            return None
        parsed.append((m.group("label").strip(), m.group("rest").strip(), bool(m.group("bullet"))))
    if not parsed or not any(_viden_kind(label) != "viden-note" for label, _, _ in parsed):
        return None
    groups: list[dict] = []
    index: dict[str, int] = {}
    for label, rest, bullet in parsed:
        key = label.casefold()
        if key not in index:
            index[key] = len(groups)
            groups.append({"label": label, "kind": _viden_kind(label), "items": [], "bullets": True})
        group = groups[index[key]]
        group["items"].append(rest)
        group["bullets"] = group["bullets"] and bullet
    blocks = []
    for i, group in enumerate(groups):
        hid = f"fakta-{n}-g{i}"
        if group["bullets"]:
            inner = "<ul>" + "".join(f"<li>{inline_md(item)}</li>" for item in group["items"]) + "</ul>"
        else:
            inner = "".join(f"<p>{inline_md(item)}</p>" for item in group["items"])
        blocks.append(
            f'<section class="viden-group {group["kind"]}" aria-labelledby="{hid}">'
            f'<h3 id="{hid}">{inline_md(group["label"])}</h3>{inner}</section>'
        )
    pair = any(g["kind"] == "viden-ved" for g in groups) and any(g["kind"] == "viden-ikke" for g in groups)
    grid = "viden-grid viden-pair" if pair else "viden-grid"
    return (
        f'<aside class="factbox factbox-viden" aria-labelledby="fakta-{n}">'
        f'<h2 id="fakta-{n}">{inline_md(title)}</h2>'
        f'<div class="{grid}">{"".join(blocks)}</div></aside>'
    )


def markdown(md: str) -> str:
    # Faktaboks: ':::fakta Titel' ... ':::' (fx "Det ved vi – og det ved vi ikke")
    boxes = []

    def _box(m):
        title = m.group(1).strip() or "Fakta"
        n = len(boxes)
        viden = render_viden_factbox(title, m.group(2), n)
        boxes.append(viden or f'<aside class="factbox"><h2>{inline_md(title)}</h2>{markdown(m.group(2))}</aside>')
        return f"\n\n@@FAKTABOKS{n}@@\n\n"
    md = FAKTA_RE.sub(_box, md)
    out, para, listbuf, quote, table = [], [], [], [], []

    def cells(row):
        return [c.strip() for c in row.strip().strip("|").split("|")]

    def flush():
        nonlocal para, listbuf, quote, table
        if table:
            rows = [r for r in table if not re.fullmatch(r"\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?", r.strip())]
            head, body = rows[0], rows[1:]
            html = "<div class=\"table-wrap\"><table><thead><tr>" + "".join(f"<th>{inline_md(c)}</th>" for c in cells(head)) + "</tr></thead><tbody>"
            html += "".join("<tr>" + "".join(f"<td>{inline_md(c)}</td>" for c in cells(r)) + "</tr>" for r in body)
            out.append(html + "</tbody></table></div>")
            table = []
        if para:
            out.append("<p>" + inline_md(" ".join(para)) + "</p>")
            para = []
        if listbuf:
            out.append("<ul>" + "".join(f"<li>{inline_md(i)}</li>" for i in listbuf) + "</ul>")
            listbuf = []
        if quote:
            out.append(render_quote(quote))
            quote = []

    for line in md.splitlines():
        st = line.strip()
        if not st:
            flush()
        elif re.fullmatch(r"@@FAKTABOKS\d+@@", st):
            flush()
            out.append(boxes[int(st[11:-2])])
        elif EU_DATA_CHART_RE.fullmatch(st):
            flush()
            src = EU_DATA_CHART_RE.fullmatch(st).group(1)
            out.append(f'<div class="eu-data-chart" data-src="{esc(src)}"></div>')
        elif EU_DATA_BOARD_RE.fullmatch(st):
            flush()
            out.append('<div class="eu-data-board" data-eu-data-board data-manifest="/data/eu-platform/manifest.json"></div>')
        elif EU_DATA_PACK_RE.fullmatch(st):
            flush()
            pack = EU_DATA_PACK_RE.fullmatch(st)
            out.append(
                f'<div class="eu-data-pack" data-eu-data-pack="{esc(pack.group(1))}"'
                f' data-src="{esc(pack.group(2))}"></div>'
            )
        elif st.startswith("!billede "):
            # Billede i brødteksten: !billede fil.jpg | alt-tekst | billedtekst | kreditering (markdown)
            flush()
            parts = [x.strip() for x in st[len("!billede "):].split(" | ")]
            if len(parts) != 4 or not all(parts):
                raise ValueError(f"!billede kræver 4 felter (fil | alt | billedtekst | kreditering): {st}")
            fil, alt, cap, credit = parts
            if not (IMAGES / fil).exists():
                raise ValueError(f"billedet '{fil}' findes ikke i content/billeder/")
            out.append(
                f'<figure class="story-illustration inline-illustration">'
                f'<img {img_attrs("../../", fil, SIZES_ARTIKEL)} alt="{esc(alt)}"{_dim(fil)} loading="lazy" decoding="async">'
                f'<figcaption class="illustration-credit"><span class="illustration-caption">{inline_md(cap)}</span> '
                f'<span class="illustration-credit-line">{inline_md(credit)}</span></figcaption></figure>')
        elif st.startswith("#"):
            flush()
            level = min(len(st) - len(st.lstrip("#")), 4)
            level = max(level, 2)  # h1 er forbeholdt overskriften
            htxt = st.lstrip('#').strip()
            out.append(f'<h{level} id="{slugify(htxt)}">{inline_md(htxt)}</h{level}>')
        elif st.startswith("|") and st.endswith("|"):
            if para or listbuf or quote:
                flush()
            table.append(st)
        elif st.startswith(("- ", "* ")):
            if para or quote or table:
                flush()
            listbuf.append(st[2:])
        elif st.startswith(">"):
            if para or listbuf or table:
                flush()
            quote.append(st[1:].strip())
        else:
            if listbuf or quote or table:
                flush()
            para.append(st)
    flush()
    return "\n".join(out)


# ---------------------------------------------------------------- artikler
def parse_dato(s: str):
    """Parser front matter-datoer: 'ÅÅÅÅ-MM-DD', 'ÅÅÅÅ-MM-DD HH:MM' eller ISO med T/sekunder."""
    d = s.strip().replace("T", " ")
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            return dt.datetime.strptime(d, fmt).replace(tzinfo=TZ)
        except ValueError:
            continue
    raise ValueError(f"Ugyldig dato i front matter: {s!r}")


class Article:
    def __init__(self, path: Path, sections: dict):
        meta, body = parse_front_matter(path.read_text(encoding="utf-8"), path)
        for req in ("title", "date", "summary", "section"):
            if req not in meta:
                raise ValueError(f"{path.name}: mangler feltet '{req}' i front matter")
        self.path = path
        self.title = meta["title"]
        self.seo_title = str(meta.get("seo_title") or "").strip()
        self.summary = meta["summary"]
        # Valgfri egen meta description (fx når to artikler ellers ville dele beskrivelse)
        self.description = (meta.get("description") or "").strip()
        self.section = meta["section"]
        if self.section not in sections:
            raise ValueError(f"{path.name}: ukendt sektion '{self.section}'. Gyldige: {', '.join(sections)}")
        self.section_name = sections[self.section]
        self.date = parse_dato(meta["date"])
        upd = meta.get("updated")
        self.updated = parse_dato(upd) if upd else None
        if self.updated is not None and self.updated <= self.date:
            self.updated = None  # en "opdatering" før/samtidig med publicering er ikke en opdatering
        self.modified = self.updated or self.date
        self.author = meta.get("author", "Europaposten-redaktionen")
        t = slugify(meta.get("type", "Nyhed"))
        if t not in ARTIKELTYPER:
            raise ValueError(f"{path.name}: ukendt type '{meta.get('type')}'. Gyldige: {', '.join(ARTIKELTYPER.values())}")
        self.type, self.type_name = t, ARTIKELTYPER[t]
        # Dagens tegning: 'relateret: slug' peger på artiklen bag tegningen
        self.relateret = (meta.get("relateret") or "").strip()
        if t == "dagens-tegning" and not (meta.get("illustration") or "").strip():
            raise ValueError(f"{path.name}: Dagens tegning kræver 'illustration'")
        # Rettelser: liste af 'ÅÅÅÅ-MM-DD | Hvad blev rettet'
        self.corrections = [tuple(x.strip() for x in c.split("|", 1)) for c in meta.get("rettelser", []) or [] if "|" in c]
        self.kicker = meta.get("kicker", "")
        self.sager = [x.strip() for x in str(meta.get("sag", "") or "").split(",") if x.strip()]
        for sg in self.sager:
            if sg not in SAGER:
                raise ValueError(f"{path.name}: ukendt sag '{sg}'. Gyldige: {', '.join(SAGER)}")
        self.draft = str(meta.get("draft", "nej")).lower() in ("ja", "yes", "true")
        self.featured = str(meta.get("featured", "nej")).lower() in ("ja", "yes", "true")
        self.sources = [parse_source(s) for s in meta.get("sources", []) or []]
        # GEO-formater: 'kort_fortalt' (liste af fakta) og 'faq' (liste af 'Spørgsmål | Svar')
        self.kort_fortalt = [str(x).strip() for x in meta.get("kort_fortalt", []) or [] if str(x).strip()]
        self.faq = [tuple(x.strip() for x in f.split("|", 1)) for f in meta.get("faq", []) or [] if "|" in str(f)]
        self.slug = meta.get("slug") or slugify(self.title)
        # Lead-illustration: filnavn under content/billeder/ (jpg/png/svg/webp)
        ill = (meta.get("illustration") or "").strip()
        self.illustration = ill.lstrip("/") if ill else ""
        if self.illustration.startswith("billeder/"):
            self.illustration = self.illustration[len("billeder/"):]
        self.illustration_alt = (meta.get("illustration_alt") or "").strip()
        self.illustration_credit = (meta.get("illustration_credit") or "").strip()
        # Billedtekst og rettighedsoplysninger (bruges især ved arkivfotos)
        self.illustration_caption = (meta.get("illustration_caption") or "").strip()
        self.illustration_photographer = (meta.get("illustration_photographer") or "").strip()
        self.illustration_license = (meta.get("illustration_license") or "").strip()
        self.illustration_license_url = (meta.get("illustration_license_url") or "").strip()
        self.illustration_source = (meta.get("illustration_source") or "").strip()
        if self.illustration:
            if not (IMAGES / self.illustration).exists():
                raise ValueError(f"{path.name}: billedet '{self.illustration}' findes ikke i content/billeder/")
            if not self.illustration_credit and not self.illustration_photographer:
                raise ValueError(f"{path.name}: billedet mangler kreditering (illustration_credit eller illustration_photographer)")
            if self.illustration_photographer and not (self.illustration_license and self.illustration_source):
                raise ValueError(f"{path.name}: arkivfoto skal have både illustration_license og illustration_source")
        from euro_post.stories import parse_scope, parse_story
        self.story = parse_story(meta, path)
        self.scope = parse_scope(meta, path, self.date, self.story)
        self.body_md = body
        self.body_html = markdown(body)
        words = len(re.findall(r"\w+", body))
        self.minutes = max(1, round(words / 200))
        self.url = f"artikler/{self.slug}/"


def load_articles(sections, include_drafts=False):
    arts = []
    for p in sorted(CONTENT.glob("*.md")):
        a = Article(p, sections)
        if a.draft and not include_drafts:
            continue
        arts.append(a)
    slugs = [a.slug for a in arts]
    dups = {s for s in slugs if slugs.count(s) > 1}
    if dups:
        raise ValueError(f"Samme slug bruges flere gange: {dups}")
    arts.sort(key=lambda a: a.date, reverse=True)
    return arts


# ---------------------------------------------------------------- skabeloner
def ad_slot(site, name, label="Annonceplads"):
    """Markeret plads til fremtidige annoncer/affiliate. Indeholder INGEN annoncekode."""
    comment = f"<!-- ANNONCEPLADS: {name} – indsæt annonce/affiliate-kode her senere -->"
    if not site["vis_annoncepladser"]:
        return comment
    return f'{comment}<aside class="ad-slot" data-slot="{name}" aria-hidden="true"><span>{label} ({name})</span></aside>'


def layout(site, sections, root, title, content, description=None, active=None, extra_head="", canonical_path=None, seo_title=None, robots=None):
    now = dt.datetime.now(TZ)
    cur = ' aria-current="page"'
    nav = "".join(
        f'<li><a href="{root}sektion/{slug}/"{cur if slug == active else ""}>{esc(name)}</a></li>'
        for slug, name in sections.items() if slug != "klar-tale")
    nav += f'<li><a href="{root}type/ugen-i-eu/"{cur if active == "type-ugen-i-eu" else ""}>Ugen i EU</a></li>'
    nav += f'<li><a href="{root}type/ministersvar/"{cur if active == "type-ministersvar" else ""}>Ministersvar</a></li>'
    page_title = seo_title or (seo_titel(title, site['navn']) if title != site["navn"] else f"{site['navn']} – {site['undertitel']}")
    description = seo_beskrivelse(description) if description else None
    if canonical_path is not None and 'rel="canonical"' not in extra_head:
        canon_url = f"{site['base_url']}/{canonical_path}"
        extra_head = f'<link rel="canonical" href="{esc(canon_url)}">\n<meta property="og:url" content="{esc(canon_url)}">\n' + extra_head
    # WebSite-schema (sitenavn til Google) på alle sider – dog ikke hvor siden selv leverer en WebSite (forsiden),
    # så der aldrig er to WebSite-entiteter på samme side.
    if '"@type": "WebSite"' in extra_head:
        website_ld = ""
    else:
        import json as _jw
        website_ld = ('<script type="application/ld+json">' + _jw.dumps(
            {"@context": "https://schema.org", "@type": "WebSite", "@id": site["base_url"] + "/#website",
             "name": site["navn"], "alternateName": "Europaposten.dk", "url": site["base_url"] + "/",
             "inLanguage": "da", "publisher": {"@id": site["base_url"] + "/#org"}}, ensure_ascii=False) + "</script>")
    # EU-data-grafer/-pakker findes kun på datasiden og enkelte artikler: indlæs
    # deres CSS/JS kun der, så forside og artikler ikke betaler for dem (GA4-tiltag
    # 1.1.2027, desktop-bounce; billigt og reversibelt).
    eu_data = "eu-data-" in content
    eu_data_css = f'<link rel="stylesheet" href="{root}static/eu-data-charts.css">' if eu_data else ""
    eu_data_js = (f'<script src="{root}static/js/eu-data-charts.js" defer></script>\n'
                  f'<script src="{root}static/js/eu-data-packs.js" defer></script>') if eu_data else ""
    return f"""<!doctype html>
<html lang="{site.get('sprog', 'da')}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(page_title)}</title>
<meta name="description" content="{esc(description or site['beskrivelse'])}">
<link rel="stylesheet" href="{root}static/style.css">
{eu_data_css}
<link rel="alternate" type="application/rss+xml" title="{esc(site['navn'])}" href="{root}rss.xml">
<link rel="icon" href="{root}favicon.ico" sizes="48x48">
<link rel="icon" href="{root}static/favicon.svg" type="image/svg+xml">
<link rel="icon" href="{root}static/logo-512.png" type="image/png" sizes="512x512">
<link rel="apple-touch-icon" href="{root}static/logo-512.png">
<link rel="manifest" href="{root}manifest.webmanifest">
<meta name="theme-color" content="#ffffff">
{website_ld}
<meta name="robots" content="{robots or 'max-image-preview:large'}">
<meta name="msvalidate.01" content="1A2A1083C751D0C5DDF2DAA129D39614">
<meta property="og:site_name" content="{esc(site['navn'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@Europapostendk">
{social_default_head(site, page_title, description) if 'og:type' not in extra_head else ''}
{extra_head}
</head>
<body>
<a class="skip" href="#indhold">Gå til indhold</a>
<header class="masthead">
  <div class="brand wrap">
    <a class="header-icon header-search" href="{root}soeg/" aria-label="Søg"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.8-3.8"/></svg></a>
    <div class="brand-text">
      <a href="{root}" class="logo">{esc(site['navn'])}</a>
      <p class="tagline">{esc(site['undertitel'])}</p>
    </div>
    <details class="site-menu" data-site-menu><summary class="header-icon" aria-label="Menu"><svg class="icon-menu" viewBox="0 0 24 24" width="24" height="24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg><svg class="icon-close" viewBox="0 0 24 24" width="24" height="24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg></summary><div class="site-menu-panel"><p class="site-menu-date">{dansk_dato(now, med_ugedag=True)}</p><nav aria-label="Menu"><ul><li><a href="{root}soeg/">Søg</a></li><li><a href="{root}arkiv/">Arkiv</a></li><li><a href="{root}om-eu/">Om EU</a></li><li><a href="{root}om-os/">Om os</a></li><li><a href="{root}rss.xml">RSS</a></li><li><a href="https://theeuropost.eu/">The Euro Post – alle udgaver</a></li></ul></nav></div></details>
  </div>
  <nav class="sections" aria-label="Sektioner">
    <ul class="wrap"><li><a href="{root}"{' aria-current="page"' if active == 'forside' else ''}>Forside</a></li>{nav}</ul>
  </nav>
</header>
<main id="indhold" class="wrap">
{content}
</main>
<footer class="footer">
  <div class="wrap footer-grid">
    <div>
      <p class="logo small">{esc(site['navn'])}</p>
      <p>{esc(site['beskrivelse'])}</p>
    </div>
    <div>
      <p><strong>Sektioner</strong></p>
      <ul>{''.join(f'<li><a href="{root}sektion/{s}/">{esc(n)}</a></li>' for s, n in sections.items() if s != "klar-tale")}</ul>
    </div>
    <div>
      <p><strong>Om {esc(site['navn'])}</strong></p>
      <ul><li><a href="https://theeuropost.eu/">Del af The Euro Post</a></li><li><a href="{root}redaktion-og-metode/">Redaktion og metode</a></li><li><a href="{root}om-os/">Om Europaposten og redaktionen</a></li><li><a href="{root}forfatter/">Redaktion og skribenter</a></li><li><a href="{root}redaktionelle-retningslinjer/">Redaktionelle retningslinjer</a></li><li><a href="{root}saadan-bruger-vi-ai/">Sådan bruger vi AI</a></li><li><a href="{root}rettelser-og-klager/">Rettelser og klager</a></li><li><a href="{root}ugen-i-eu/">Ugen i EU – arkiv</a></li><li><a href="{root}eu-grafer/">EU-grafer</a></li><li><a href="{root}om-eu/">Om EU – forklaringer</a></li><li><a href="{root}kronik/">Kronikker</a></li><li><a href="{root}emner/">Emner og artikeltyper</a></li><li><a href="https://t.me/europaposten" rel="noopener" target="_blank">Telegram: @europaposten</a></li><li><a href="https://whatsapp.com/channel/0029VbE4AJECBtxH2zLPMs2E" rel="noopener" target="_blank">WhatsApp: Europaposten – EU-nyheder</a></li><li><a href="https://bsky.app/profile/sfabricius.bsky.social" rel="noopener" target="_blank">Bluesky: @sfabricius.bsky.social</a></li><li><a href="{root}vilkaar/">Vilkår for brug og bidrag</a></li><li><a href="{root}privatlivspolitik/">Privatlivspolitik</a></li>{'<li><a href="' + root + 'privatlivspolitik/#3-cookies-og-google-analytics" data-cookie-indstillinger>Cookieindstillinger</a></li>' if site.get("ga4_measurement_id") else ''}<li><a href="{root}arkiv/">Arkiv</a> · <a href="{root}rss.xml">RSS</a></li><li><a href="{root}data/">Åbne data</a></li><li><a href="{root}mcp/">MCP</a></li></ul>
    </div>
  </div>
  <div class="wrap footer-legal">
    <p><strong>Ansvarshavende redaktør:</strong> {esc(site.get('redaktoer', ''))} · <strong>Kontakt:</strong> <a href="mailto:{esc(site['kontakt_email'])}">{esc(site['kontakt_email'])}</a></p>
    <p><a href="https://www.pressenaevnet.dk/hvem-kan-man-klage-over/" rel="noopener" target="_blank">Tilmeldt Pressenævnet</a>{(' (' + esc(site['anmeldt_pressenaevnet']) + ')') if site.get('anmeldt_pressenaevnet') else ''} og omfattet af medieansvarsloven. Udgiver: FabGras Consulting ApS (CVR 40092781). Se <a href="{root}redaktion-og-metode/">Redaktion og metode</a> og <a href="{root}rettelser-og-klager/">Rettelser og klager</a>.</p>
  </div>
  <p class="wrap fineprint">Europaposten er en AI-assisteret redaktion: Kunstig intelligens bruges som værktøj til research og udkast, og den ansvarshavende redaktør har det redaktionelle ansvar for indholdet (<a href="{root}saadan-bruger-vi-ai/">sådan bruger vi AI</a>). Alle artikler linker til deres kilder. © {now.year} {esc(site['navn'])}</p>
</footer>
{eu_data_js}
<script src="{root}static/site-menu.js" defer></script>
{analytics_snippet(site)}
{cookie_banner(site, root)}
</body>
</html>
"""


def social_default_head(site, page_title, description):
    """Delingskort for sider uden egne OG-tags (forside, sektioner, emner), så Facebook/X/LinkedIn viser logo og tekst."""
    img = f"{site['base_url']}/static/og-default.png"
    return (f'<meta property="og:type" content="website">\n<meta property="og:title" content="{esc(page_title)}">\n'
            f'<meta property="og:description" content="{esc(description or site["beskrivelse"])}">\n'
            f'<meta property="og:locale" content="da_DK">\n<meta property="og:image" content="{esc(img)}">\n'
            '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">')


# Kun profiler, der er oprettet og tjekket (se konti.md). Mastodon tilføjes først, når kontoen er godkendt.
SAME_AS = ["https://x.com/Europapostendk",
           "https://www.facebook.com/profile.php?id=61595407197608",
           "https://www.linkedin.com/company/europaposten/",
           "https://bsky.app/profile/europaposten.dk",
           "https://www.youtube.com/@europaposten",
           "https://www.threads.com/@europapostendk",
           "https://flipboard.com/@europaposten",
           "https://t.me/europaposten",
           "https://whatsapp.com/channel/0029VbE4AJECBtxH2zLPMs2E"]


def org_ld(site):
    return {"@type": "NewsMediaOrganization", "@id": site["base_url"] + "/#org", "name": site["navn"],
            "legalName": "FabGras Consulting ApS", "taxID": "DK40092781", "foundingDate": "2026-10",
            "founder": {"@id": site["base_url"] + PERSON_ID},
            "url": site["base_url"] + "/", "logo": {"@type": "ImageObject", "url": site["base_url"] + "/static/logo-512.png",
                                                     "width": 512, "height": 512},
            "email": site["kontakt_email"], "sameAs": SAME_AS, "inLanguage": "da",
            "publishingPrinciples": site["base_url"] + "/redaktionelle-retningslinjer/",
            "correctionsPolicy": site["base_url"] + "/rettelser-og-klager/",
            "ethicsPolicy": site["base_url"] + "/redaktion-og-metode/",
            "verificationFactCheckingPolicy": site["base_url"] + "/redaktion-og-metode/",
            "ownershipFundingInfo": site["base_url"] + "/redaktion-og-metode/",
            "actionableFeedbackPolicy": site["base_url"] + "/rettelser-og-klager/",
            "privacyPolicy": site["base_url"] + "/privatlivspolitik/",
            "masthead": site["base_url"] + "/redaktion-og-metode/",
            "memberOf": {"@type": "Organization", "name": "Pressenævnet",
                         "url": "https://www.pressenaevnet.dk/hvem-kan-man-klage-over/"},
            "parentOrganization": {"@type": "NewsMediaOrganization",
                                   "@id": "https://theeuropost.eu/#org",
                                   "name": "The Euro Post",
                                   "url": "https://theeuropost.eu/"}}


def person_ld(site):
    """Redaktøren som selvstændig Person-entitet (samme @id overalt, defineret på forfattersiden)."""
    ld = {"@type": "Person", "@id": site["base_url"] + PERSON_ID, "name": site.get("redaktoer", ""),
          "jobTitle": site.get("redaktoer_titel", "Ansvarshavende redaktør"), "url": site["base_url"] + FORFATTER_STI,
          "image": site["base_url"] + "/billeder/silas-grasoe.jpg",
          "worksFor": {"@id": site["base_url"] + "/#org"}}
    if PERSON_SAMEAS:
        ld["sameAs"] = PERSON_SAMEAS
    return ld


FORFATTER_STI = "/forfatter/silas-grasoe/"
PERSON_ID = "/forfatter/silas-grasoe/#person"
PERSON_SAMEAS = ["https://x.com/SilasGraso"]

# Navngivne eksterne skribenter / gæsteskribenter (slug -> metadata).
# Tilføj nye skribenter og partnerjournalister her, når samarbejder er aftalt.
EKSTERNE_FORFATTERE: dict[str, dict] = {
    "milton-madriz": {
        "navn": "Milton Madriz",
        "titel": "M.Sc., politolog og universitetsunderviser fra Costa Rica",
        "bio": "Milton Madriz er costaricansk politolog og universitetsunderviser fra San José i Costa Rica. Han har tidligere skrevet for flere europæiske medier.",
        "billede": "milton-madriz.jpg",
        "billede_alt": "Portræt af Milton Madriz",
    },
}

KRONIK_NOTE = "Kronikker og debatindlæg udtrykker skribentens egen holdning, ikke Europapostens."
KRONIK_STI = "kronik/"  # kronikker samles på /kronik/ (ikke /type/kronik/)


def er_kronik(a) -> bool:
    return getattr(a, "type", "") == "kronik"


def type_sti(t: str) -> str:
    return KRONIK_STI if t == "kronik" else f"type/{t}/"

REDAKTOER = ""  # sættes i build()


def ekstern_forfatter_for(a: Article):
    """Returnerer (slug, info) hvis artiklens 'author' matcher en registreret ekstern skribent."""
    navn = (getattr(a, "author", "") or "").strip()
    if not navn or navn.lower() in ("europaposten-redaktionen", "redaktionen", REDAKTOER.lower()):
        return None
    for slug, info in EKSTERNE_FORFATTERE.items():
        if info["navn"].lower() == navn.lower() or slug == slugify(navn):
            return slug, info
    return None


def ekstern_person_ld(site, slug: str, info: dict):
    sti = f"/forfatter/{slug}/"
    ld = {"@type": "Person", "@id": site["base_url"] + sti + "#person",
          "name": info["navn"], "jobTitle": info.get("titel", "Gæsteskribent"),
          "url": site["base_url"] + sti}
    if info.get("billede"):
        ld["image"] = site["base_url"] + "/billeder/" + info["billede"]
    if info.get("beskrivelse") or info.get("bio"):
        ld["description"] = info.get("beskrivelse") or info.get("bio")
    if info.get("sameAs"):
        ld["sameAs"] = info["sameAs"]
    return ld


def byline(a: Article, root="", with_time=True):
    ekst = ekstern_forfatter_for(a)
    if ekst and REDAKTOER:
        slug, info = ekst
        red = (f'Af <a href="{root}forfatter/{slug}/">{esc(info["navn"])}</a> · '
               f'Redigeret af <a href="{root}forfatter/silas-grasoe/">{esc(REDAKTOER)}</a>')
    elif REDAKTOER:
        red = f'Redigeret af <a href="{root}forfatter/silas-grasoe/">{esc(REDAKTOER)}</a>'
    else:
        red = f'Af {esc(a.author)}'
    s = f'<span class="byline">{red}</span> · <time datetime="{a.date.isoformat()}">{dansk_dato(a.date, med_tid=with_time)}</time>'
    return s


def teaser(a: Article, root, size="normal"):
    kicker = esc(a.kicker or a.section_name)
    tag = "h2" if size == "lead" else "h3"
    return f"""<article class="teaser teaser-{size}">
  <a class="teaser-link" href="{root}{a.url}">
    <p class="kicker kicker-{a.section}">{type_label(a)}{kicker}</p>
    <{tag} class="teaser-title">{esc(a.title)}</{tag}>
    <p class="teaser-summary">{esc(a.summary)}</p>
  </a>
  <p class="meta">{byline(a, root, with_time=False)} · {a.minutes} min. læsning</p>
</article>"""


def tegning_link(a, arts, root):
    """Link fra Dagens tegning til artiklen bag."""
    if a.type != "dagens-tegning" or not a.relateret:
        return ""
    m = next((x for x in arts if x.slug == a.relateret), None)
    if not m:
        raise ValueError(f"Dagens tegning '{a.slug}': relateret artikel '{a.relateret}' findes ikke")
    return f'<p class="tegning-relateret">Læs artiklen bag tegningen: <a href="{root}{m.url}">{esc(m.title)}</a></p>'


def type_label(a: Article, root=None) -> str:
    """Lille mærke med artikeltypen (Nyhed, Analyse ...)."""
    inner = esc(a.type_name)
    if root is not None:
        inner = f'<a href="{root}{type_sti(a.type)}">{inner}</a>'
    return f'<span class="type-label type-{a.type}">{inner}</span> '


def kort_tekst(s: str, maks: int = 120) -> str:
    """Første sætning af manchetten, højst `maks` tegn (klippes ved et ordskel)."""
    s = " ".join(s.split())
    first = re.split(r"(?<=[.!?])\s+(?=[A-ZÆØÅ»\"0-9])", s, maxsplit=1)[0]
    if len(first) <= maks:
        return first
    cut = first[:maks].rsplit(" ", 1)[0].rstrip(",;:–- ")
    return cut + "…"


# ---------------------------------------------------------------- responsive billeder
VARIANT_BREDDER = (400, 800)
IMG_INFO: dict[str, dict] = {}  # filnavn -> {"w":, "h":, "varianter": [bredde, ...]}


def lav_billedvarianter():
    """Skalerer billeder fra content/billeder til 400 og 800 px bredde (public/billeder/w400/ osv.), så mobiler ikke henter 1280 px-originalen.

    Originalen røres ikke. Mangler Pillow, springes det over, og siderne bruger bare originalen."""
    IMG_INFO.clear()
    if Image is None or not IMAGES.exists():
        return
    for f in sorted(IMAGES.iterdir()):
        if f.suffix.lower() not in (".jpg", ".jpeg", ".png"):
            continue
        try:
            with Image.open(f) as im:
                im.load()
                w, h = im.size
                info = {"w": w, "h": h, "varianter": []}
                for bredde in VARIANT_BREDDER:
                    if w <= bredde * 1.1:
                        continue
                    ny_h = max(1, round(h * bredde / w))
                    mindre = im.resize((bredde, ny_h), Image.LANCZOS)
                    mappe = OUT / "billeder" / f"w{bredde}"
                    mappe.mkdir(parents=True, exist_ok=True)
                    if f.suffix.lower() == ".png":
                        mindre.save(mappe / f.name, optimize=True)
                    else:
                        mindre.convert("RGB").save(mappe / f.name, quality=80, optimize=True, progressive=True)
                    info["varianter"].append(bredde)
                info["og"] = lav_delingsbilleder(im, f)
                IMG_INFO[f.name] = info
        except Exception as e:  # et ødelagt billede må aldrig vælte hele bygget
            print(f"Advarsel: kunne ikke lave varianter af {f.name}: {e}")


DELINGSFORMAT = {"og": (1200, 630), "16x9": (1200, 675), "4x3": (1200, 900), "1x1": (1200, 1200)}


def lav_delingsbilleder(im, f: Path) -> dict:
    """Genererer delingsbilleder (1200×630 til OG + 16:9/4:3/1:1 til Discover) i public/billeder/og/.

    Fotos beskæres centreret til formatet; PNG-grafer lægges på hvid baggrund uden beskæring,
    så graftekst forbliver læsbar. Returnerer {format: filnavn}."""
    ud = {}
    mappe = OUT / "billeder" / "og"
    mappe.mkdir(parents=True, exist_ok=True)
    rgb = im.convert("RGB")
    for navn, (bw, bh) in DELINGSFORMAT.items():
        if f.suffix.lower() == ".png":
            kopi = rgb.copy()
            kopi.thumbnail((bw, bh), Image.LANCZOS)
            canvas = Image.new("RGB", (bw, bh), (255, 255, 255))
            canvas.paste(kopi, ((bw - kopi.width) // 2, (bh - kopi.height) // 2))
            billede = canvas
        else:
            billede = ImageOps.fit(rgb, (bw, bh), Image.LANCZOS)
        filnavn = f"{f.stem}-{navn}.jpg"
        billede.save(mappe / filnavn, quality=85, optimize=True, progressive=True)
        ud[navn] = filnavn
    return ud


def _dim(fil: str) -> str:
    info = IMG_INFO.get(fil)
    return f' width="{info["w"]}" height="{info["h"]}"' if info else ""


def img_attrs(root: str, fil: str, sizes: str) -> str:
    """src + srcset + sizes for et billede fra content/billeder (kun src, hvis der ingen varianter findes)."""
    src = f'src="{root}billeder/{esc(fil)}"'
    info = IMG_INFO.get(fil)
    if not info or not info["varianter"]:
        return src
    kandidater = [f"{root}billeder/w{b}/{esc(fil)} {b}w" for b in info["varianter"]] + [f"{root}billeder/{esc(fil)} {info['w']}w"]
    return f'{src} srcset="{", ".join(kandidater)}" sizes="{sizes}"'


SIZES_KORT = {"lead": "(min-width: 901px) 740px, 100vw", "side": "(min-width: 901px) 380px, (min-width: 601px) 50vw, 100vw"}
SIZES_STANDARD = "(min-width: 901px) 370px, (min-width: 601px) 50vw, 100vw"
SIZES_LISTE = "(min-width: 641px) 200px, 112px"
SIZES_ARTIKEL = "(min-width: 760px) 720px, 100vw"


def is_graphic(a: Article) -> bool:
    """Grafikker/diagrammer må aldrig beskæres på forsidekort – de vises i fuld bredde."""
    if not a.illustration:
        return False
    name = a.illustration.lower()
    if name.split("?")[0].endswith(".svg"):
        return True
    credit = (a.illustration_credit or "").lower()
    alt = (a.illustration_alt or "").lower()
    caption = (a.illustration_caption or "").lower()
    return (
        any(x in name for x in ("graf", "diagram", "chart", "tidslinje"))
        or credit.startswith("grafik:")
        or any(x in alt for x in ("diagram", "graf", "tidslinje"))
        or "grafik:" in caption
    )


def card_media(a: Article, root, lazy=True, size="normal"):
    """Billede til forsidekort – eller en neutral pladsholder i sitets stil."""
    if a.illustration:
        load = 'loading="lazy"' if lazy else 'loading="eager" fetchpriority="high"'
        att = img_attrs(root, a.illustration, SIZES_KORT.get(size, SIZES_STANDARD))
        dim = _dim(a.illustration) or ' width="1280" height="720"'
        return (f'<div class="card-media"><img {att} '
                f'alt="{esc(a.illustration_alt or a.title)}"{dim} {load} decoding="async"></div>')
    return (f'<div class="card-media card-placeholder" aria-hidden="true">'
            f'<span class="ph-logo">E</span><span class="ph-sec">{esc(a.section_name)}</span></div>')


def card(a: Article, root, size="normal"):
    """Forsidekort: billede øverst, lille sektionsmærke, overskrift. Hele kortet er et link."""
    tag = "h2" if size == "lead" else "h3"
    extra = ""
    if size == "lead":
        extra = f'<p class="card-teaser">{esc(kort_tekst(a.summary))}</p>'
    elif size == "list":
        extra = f'<p class="card-teaser card-clamp">{esc(a.summary)}</p>'
    noimg = "" if a.illustration else " card-noimg"
    if is_graphic(a):
        noimg += " card-graf"
    return f"""<article class="card card-{size}{noimg}">
  <a class="card-link" href="{root}{a.url}">
    {card_media(a, root, lazy=(size != "lead"), size=size)}
    <div class="card-body">
      <p class="kicker kicker-{a.section}">{type_label(a)}{esc(a.section_name)}</p>
      <{tag} class="card-title">{esc(a.title)}</{tag}>
      {extra}
      <p class="card-meta"><time datetime="{a.date.isoformat()}">{dansk_dato(a.date)}</time></p>
    </div>
  </a>
</article>"""


TITEL_MAKS = 60
BESKRIVELSE_MAKS = 155


def seo_titel(title: str, navn: str, maks: int = TITEL_MAKS) -> str:
    """<title> på højst ca. `maks` tegn: 'Titel | Navn' hvis det er kort nok, ellers titlen alene,
    klippet ved en tankestreg eller et ordskel. H1 og og:title beholder den fulde overskrift."""
    title = " ".join(str(title).split())
    med_navn = f"{title} | {navn}"
    if len(med_navn) <= maks:
        return med_navn
    if len(title) <= maks:
        return title
    first = title.split(" – ")[0].strip()
    if 25 <= len(first) <= maks:
        return first
    cut = title[: maks - 1].rsplit(" ", 1)[0].rstrip(",;:–- ")
    return cut + "…"


_FORKORTELSER = {"ca.", "kr.", "mia.", "mio.", "nr.", "bl.a.", "f.eks.", "fx.", "dvs.", "osv.", "jf.", "pct.", "evt.", "inkl.",
                 "vs.", "hhv.", "tlf.", "kl.", "mfl.", "m.fl.", "ift.", "pga."}


def saetninger(text: str) -> list[str]:
    """Deler en tekst i sætninger, men ikke efter forkortelser som 'ca.' og 'mia.'."""
    dele = re.split(r"(?<=[.!?])\s+(?=[A-ZÆØÅ»\"0-9])", " ".join(text.split()))
    ud: list[str] = []
    for d in dele:
        if ud and ud[-1].split()[-1].lower() in _FORKORTELSER:
            ud[-1] += " " + d
        else:
            ud.append(d)
    return ud


def seo_beskrivelse(text: str, maks: int = BESKRIVELSE_MAKS) -> str:
    """Meta description: første sætning; er den kort (<90 tegn), tages næste sætning med, så længe det er højst `maks` tegn.
    Er første sætning for lang, klippes den ved et ordskel."""
    sæt = saetninger(text)
    if not sæt:
        return ""
    ud = sæt[0]
    if len(ud) > maks:
        return ud[:maks].rsplit(" ", 1)[0].rstrip(",;:–- ") + "…"
    for nxt in sæt[1:]:
        if len(ud) >= 90 or len(ud) + 1 + len(nxt) > maks:
            break
        ud += " " + nxt
    return ud


def forside_lead(arts, now=None):
    """Forsidens tophistorie.

    En featured artikel (long read) er kun lead på sin udgivelsesdato: kalenderdagen
    i Europe/Copenhagen, sammenlignet med byggetidspunktet. Samme dag kan den derfor
    ligge over nyere artikler. Fra næste dag er lead den nyeste artikel, og long read'en
    står i den almindelige rækkefølge. `arts` er sorteret nyeste først.
    """
    nu = dt.datetime.now(TZ) if now is None else now
    if nu.tzinfo is None:
        nu = nu.replace(tzinfo=TZ)
    else:
        nu = nu.astimezone(TZ)
    i_dag = nu.date()
    for a in arts:
        if a.featured and a.date.astimezone(TZ).date() == i_dag:
            return a
    return arts[0]


def render_index(site, sections, arts, now=None):
    root = ""
    if not uden_klar_tale(arts):
        content = "<p>Der er endnu ingen artikler.</p>"
        return layout(site, sections, root, site["navn"], content, active="forside", canonical_path="")
    # Featured (long read) er kun tophistorie på udgivelsesdagen (Europe/Copenhagen).
    # Ellers er forsidens lead den nyeste artikel (arts er sorteret nyeste først).
    arts = uden_klar_tale(arts)
    lead = forside_lead(arts, now)
    rest = [a for a in arts if a is not lead]
    side, grid_arts = rest[:2], rest[2:14]
    side_html = "".join(card(a, root, "side") for a in side)
    grid = "".join(card(a, root) for a in grid_arts)
    more = ""
    if grid_arts:
        more = f'<section class="front-more"><h2 class="rubric">Flere nyheder</h2><div class="cards">{grid}</div></section>'
    content = f"""
<h1 class="visually-hidden">{esc(site['navn'])} – {esc(site['seo_undertitel'])}</h1>
<div class="front-top">
  {card(lead, root, "lead")}
  <div class="front-side-cards">{side_html}</div>
</div>
{ad_slot(site, "forside-banner")}
{more}
<p class="front-archive">Få <a href="{root}ugen-i-eu/">Ugen i EU</a> hver søndag · <a href="{root}eu-grafer/">Se alle EU-grafer</a>.</p>
<p class="front-archive"><a href="{root}arkiv/">Se alle artikler i arkivet →</a></p>
{ad_slot(site, "forside-sidebar")}
"""
    import json as _json
    ld = {"@context": "https://schema.org", "@graph": [org_ld(site), {
        "@type": "WebSite", "@id": site["base_url"] + "/#website", "url": site["base_url"] + "/",
        "name": site["navn"], "alternateName": "Europaposten.dk", "description": site["beskrivelse"], "inLanguage": "da",
        "publisher": {"@id": site["base_url"] + "/#org"}}] + ([person_ld(site)] if site.get("redaktoer") else [])}
    forside_titel = f"{site['navn']} – {site['seo_undertitel']}"
    head = (f'<link rel="canonical" href="{esc(site["base_url"])}/">\n<meta property="og:url" content="{esc(site["base_url"])}/">\n'
            + social_default_head(site, forside_titel, site["seo_beskrivelse"]) + "\n"
            + '<script type="application/ld+json">' + _json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>")
    return layout(site, sections, root, site["navn"], content, description=site["seo_beskrivelse"], active="forside",
                  extra_head=head, seo_title=forside_titel)


def illustration_html(a: Article, root: str) -> str:
    """Lead-illustration under overskriften, hvis front matter har 'illustration'."""
    if not a.illustration:
        return ""
    att = img_attrs(root, a.illustration, SIZES_ARTIKEL)
    dim = _dim(a.illustration)
    alt = esc(a.illustration_alt or a.title)
    credit_md = a.illustration_credit
    if not credit_md and a.illustration_photographer:
        # Byg krediteringen af de strukturerede felter: Foto: Navn / Kilde, licens
        lic = a.illustration_license
        if a.illustration_license_url:
            lic = f"[{lic}]({a.illustration_license_url})"
        credit_md = f"Foto: {a.illustration_photographer} / [kilde]({a.illustration_source}), {lic}"
    parts = []
    if a.illustration_caption:
        parts.append(f'<span class="illustration-caption">{inline_md(a.illustration_caption)}</span>')
    if credit_md:
        parts.append(f'<span class="illustration-credit-line">{inline_md(credit_md)}</span>')
    caption = f'<figcaption class="illustration-credit">{" ".join(parts)}</figcaption>' if parts else ""
    return (
        f'<figure class="story-illustration">\n'
        f'  <img {att} alt="{alt}"{dim} loading="eager" fetchpriority="high" decoding="async">\n'
        f'  {caption}\n'
        f'</figure>'
    )


def breadcrumb_ld(site, a: Article, abs_url: str):
    base = site["base_url"]
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": site["navn"], "item": base + "/"},
        ({"@type": "ListItem", "position": 2, "name": "Arkiv", "item": f"{base}/arkiv/"} if er_klar_tale(a) else
         {"@type": "ListItem", "position": 2, "name": a.section_name, "item": f"{base}/sektion/{a.section}/"}),
        {"@type": "ListItem", "position": 3, "name": a.title, "item": abs_url}]}


def kronik_skribent_html(a: Article, root: str) -> str:
    """Skribentboks under bylinen på kronikker: portræt, navn, titel og kort bio."""
    if not er_kronik(a):
        return ""
    ekst = ekstern_forfatter_for(a)
    if not ekst:
        return ""
    slug, info = ekst
    img = ""
    if info.get("billede") and (IMAGES / info["billede"]).exists():
        img = (f'<img class="kronik-portraet" src="{root}billeder/{esc(info["billede"])}" '
               f'alt="{esc(info.get("billede_alt") or "Portræt af " + info["navn"])}" width="96" height="120" loading="eager" decoding="async">')
    return (f'<aside class="kronik-skribent" aria-label="Om skribenten">{img}<div>'
            f'<p class="kronik-skribent-navn"><a href="{root}forfatter/{slug}/">{esc(info["navn"])}</a></p>'
            f'<p class="kronik-skribent-titel">{esc(info.get("titel", "Gæsteskribent"))}</p>'
            + (f'<p class="kronik-skribent-bio">{esc(info["bio"])}</p>' if info.get("bio") else "")
            + '</div></aside>')


def kronik_note_html(site, a: Article, root: str) -> str:
    return (f'<p class="kronik-note">{esc(KRONIK_NOTE)}</p>'
            f'<p class="ai-note">Kronikken er skrevet af en ekstern skribent og er kun rettet sprogligt af redaktionen. '
            f'Ansvarshavende redaktør {esc(site.get("redaktoer", ""))} har det redaktionelle og juridiske ansvar for indholdet på Europaposten. '
            f'Har du fundet en fejl? <a href="mailto:{esc(site["kontakt_email"])}">Skriv til os</a> · '
            f'<a href="{root}rettelser-og-klager/">Rettelser og klager</a> · <a href="{root}kronik/">Alle kronikker</a>.</p>')


def render_kronik_liste(site, sections, arts):
    """Oversigt over kronikker på /kronik/."""
    ka = [a for a in arts if er_kronik(a)]
    intro = ("Kronikker på Europaposten er gæsteindlæg fra eksterne skribenter om Europa og EU. "
             + KRONIK_NOTE + " Vil du skrive en kronik, så send den til " + site["kontakt_email"] + ".")
    html = render_list(site, sections, "../", "Kronikker", intro, ka, active="kronik",
                       canonical_path=KRONIK_STI, seo_title=seo_titel("Kronikker: gæsteindlæg om Europa", site["navn"]),
                       description="Kronikker på Europaposten: gæsteindlæg fra eksterne skribenter om Europa og EU. Kronikker udtrykker skribentens egen holdning.",
                       extra_head=collection_page_ld(site, "Kronikker", intro, KRONIK_STI))
    return html


def render_ekstern_forfatter(site, sections, slug, info, arts):
    """Forfatterside for en ekstern skribent/gæstekronikør."""
    root = "../../"
    abs_url = f"{site['base_url']}/forfatter/{slug}/"
    import json as _json
    profile = {"@context": "https://schema.org", "@type": "ProfilePage", "@id": abs_url + "#profile",
               "url": abs_url, "name": info["navn"], "mainEntity": ekstern_person_ld(site, slug, info)}
    head = (f'<link rel="canonical" href="{esc(abs_url)}">\n<meta property="og:url" content="{esc(abs_url)}">\n'
            + '<script type="application/ld+json">' + _json.dumps(profile, ensure_ascii=False).replace("</", "<\\/") + "</script>")
    egne = [a for a in arts if (ekstern_forfatter_for(a) or (None,))[0] == slug]
    img = ""
    if info.get("billede") and (IMAGES / info["billede"]).exists():
        img = (f'<figure class="story-illustration inline-illustration kronik-forfatter-portraet"><img src="{root}billeder/{esc(info["billede"])}" '
               f'alt="{esc(info.get("billede_alt") or "Portræt af " + info["navn"])}" width="240" height="300" loading="lazy" decoding="async"></figure>')
    liste = "".join(card(a, root, "list") for a in egne) or "<p>Der er endnu ingen udgivne artikler.</p>"
    desc = info.get("bio") or info.get("titel", "")
    content = f"""
<article class="story about">
  <header class="story-head"><p class="kicker">Gæsteskribent</p><h1>{esc(info["navn"])}</h1></header>
  <div class="story-body">
    {img}
    <p><strong>{esc(info.get("titel", "Gæsteskribent"))}</strong></p>
    {f'<p>{esc(info["bio"])}</p>' if info.get("bio") else ''}
    <p>{esc(KRONIK_NOTE)} Se alle <a href="{root}kronik/">kronikker</a>.</p>
  </div>
</article>
<section class="related"><h2 class="rubric">Artikler af {esc(info["navn"])}</h2><div class="cards">{liste}</div></section>
"""
    return layout(site, sections, root, f"{info['navn']} – gæsteskribent", content, description=desc, extra_head=head)


def render_article(site, sections, a: Article, arts):
    root = "../../"
    # Læs også: først samme emne (kicker), så samme sektion, så de nyeste
    others = [x for x in arts if x is not a and er_klar_tale(x) == er_klar_tale(a)]
    related = [x for x in others if set(a.sager) & set(x.sager)][:3]
    related += [x for x in others if a.kicker and x.kicker == a.kicker and x not in related][: 3 - len(related)]
    related += [x for x in others if x.section == a.section and x not in related][: 3 - len(related)]
    if len(related) < 3:
        related += [x for x in others if x not in related][: 3 - len(related)]
    rel_html = "".join(card(x, root) for x in related)
    more_arts = [x for x in others if x not in related][:12]
    more_html = "".join(card(x, root) for x in more_arts)
    kort_html = ""
    if a.kort_fortalt:
        kort_html = ('<aside class="kort-fortalt" aria-label="Kort fortalt"><h2>Kort fortalt</h2><ul>' + "".join(
            f"<li>{inline_md(t)}</li>" for t in a.kort_fortalt) + "</ul></aside>")
    faq_html = ""
    faq_ld = ""
    if a.faq:
        faq_items = a.faq[:3]
        faq_html = ('<section class="faq" aria-label="Svar på de vigtigste spørgsmål"><h2>Svar på de vigtigste spørgsmål</h2>' + "".join(
            f'<details class="faq-item"><summary>{inline_md(q)}</summary><p>{inline_md(sv)}</p></details>' for q, sv in faq_items) + "</section>")
        import json as _json_faq
        faq_ld = ('\n<script type="application/ld+json">' + _json_faq.dumps(
            {"@context": "https://schema.org", "@type": "FAQPage",
             "mainEntity": [{"@type": "Question", "name": q,
                             "acceptedAnswer": {"@type": "Answer", "text": sv}} for q, sv in faq_items]},
            ensure_ascii=False).replace("</", "<\\/") + "</script>")
    corr_html = ""
    if a.corrections:
        corr_html = ('<section class="corrections" id="rettelser"><h2>Rettelser</h2><ul>' + "".join(
            f"<li><strong>{esc(d)}:</strong> {inline_md(t)}</li>" for d, t in a.corrections) + "</ul></section>")
    # Samlet kildeliste kun i long reads; i øvrige artikler står kilderne som links i brødteksten
    sources = "" if a.type != "long-read" else "".join(
        f'<li><a href="{esc(u)}" rel="noopener" target="_blank">{esc(t)}</a></li>' for t, u in a.sources)
    rettet = ' · <a href="#rettelser">Artiklen er rettet</a>' if a.corrections else ""
    updated = (f' · Opdateret <time datetime="{a.updated.isoformat()}">{dansk_dato(a.updated, med_tid=True)}</time>'
               if a.updated else "")
    abs_url = f"{site['base_url']}/{a.url}"
    meta_desc = seo_beskrivelse(a.description or a.summary)
    import json as _json
    info = IMG_INFO.get(a.illustration) if a.illustration else None
    if a.illustration and info and info.get("og"):
        og = info["og"]
        img_abs = f"{site['base_url']}/billeder/og/{og['og']}"
        og_image = (f'\n<meta property="og:image" content="{esc(img_abs)}">'
                    '\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">'
                    '\n<meta property="og:image:type" content="image/jpeg">')
        if a.illustration_alt:
            og_image += f'\n<meta property="og:image:alt" content="{esc(a.illustration_alt)}">'
        og_image += f'\n<meta name="twitter:image" content="{esc(img_abs)}">'
        billeder = [{"@type": "ImageObject", "url": f"{site['base_url']}/billeder/og/{og[k]}",
                     "width": DELINGSFORMAT[k][0], "height": DELINGSFORMAT[k][1]}
                    for k in ("16x9", "4x3", "1x1")]
        ld_image = ',"image":' + _json.dumps(billeder, ensure_ascii=False).replace("</", "<\\/")
    elif a.illustration and a.illustration.lower().endswith(".svg"):
        # SVG kan ikke bruges som og:image af sociale medier: brug standardkortet til deling,
        # mens selve SVG-grafikken vises på artikelsiden.
        img_abs = f"{site['base_url']}/static/og-default.png"
        og_image = (f'\n<meta property="og:image" content="{esc(img_abs)}">'
                    '\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">'
                    '\n<meta property="og:image:type" content="image/png">'
                    f'\n<meta name="twitter:image" content="{esc(img_abs)}">')
        ld_image = f',"image":{json_str(img_abs)}'
    elif a.illustration:
        # Uden Pillow: brug originalen med kendte dimensioner, hvis de findes
        img_abs = f"{site['base_url']}/billeder/{a.illustration}"
        og_image = f'\n<meta property="og:image" content="{esc(img_abs)}">'
        if info:
            og_image += f'\n<meta property="og:image:width" content="{info["w"]}">\n<meta property="og:image:height" content="{info["h"]}">'
        if a.illustration_alt:
            og_image += f'\n<meta property="og:image:alt" content="{esc(a.illustration_alt)}">'
        og_image += f'\n<meta name="twitter:image" content="{esc(img_abs)}">'
        ld_image = f',"image":{json_str(img_abs)}'
    else:
        # Fallback: artikler uden illustration får sitets standardkort, så Facebook/X ikke gætter et forkert billede
        img_abs = f"{site['base_url']}/static/og-default.png"
        og_image = (f'\n<meta property="og:image" content="{esc(img_abs)}">'
                    '\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">'
                    '\n<meta property="og:image:type" content="image/png">'
                    f'\n<meta name="twitter:image" content="{esc(img_abs)}">')
        ld_image = f',"image":{json_str(img_abs)}'
    pub = org_ld(site)
    ekst = ekstern_forfatter_for(a)
    author_ld = ekstern_person_ld(site, ekst[0], ekst[1]) if ekst else person_ld(site)
    ld = {"author": author_ld,
          "publisher": pub, "mainEntityOfPage": abs_url, "articleSection": a.section_name,
          "genre": a.type_name, "isAccessibleForFree": True}
    if site.get("redaktoer"):
        ld["editor"] = {"@id": site["base_url"] + PERSON_ID}
    ld["dateModified"] = a.modified.isoformat()
    entiteter = artikel_entiteter(a)
    if entiteter:
        ld["about"] = entiteter[0]
        if len(entiteter) > 1:
            ld["mentions"] = entiteter[1:]
    ld_extra = _json.dumps(ld, ensure_ascii=False)[1:-1].replace("</", "<\\/")
    breadcrumb_json = _json.dumps(breadcrumb_ld(site, a, abs_url), ensure_ascii=False).replace("</", "<" + chr(92) + "/")
    _ld_type = "OpinionNewsArticle" if er_kronik(a) else "NewsArticle"
    news_article_json = ('{"@context":"https://schema.org","@type":"' + _ld_type + '","headline":' + json_str(a.title)
                         + ',"description":' + json_str(meta_desc) + ',"datePublished":"' + a.date.isoformat()
                         + '","inLanguage":"da",' + ld_extra + ld_image + '}')
    story_head = ""
    if getattr(a, "story", "") and getattr(a, "scope", "") == "eu":
        from euro_post.stories import story_hreflang_html
        by_cc = euro_post_articles_by_cc()
        story_head = story_hreflang_html(by_cc, a.story, esc)
    head = f"""<link rel="canonical" href="{esc(abs_url)}">
{story_head}
<meta property="og:type" content="article">
<meta property="og:title" content="{esc(a.title)}">
<meta property="og:description" content="{esc(meta_desc)}">\n<meta name="twitter:description" content="{esc(meta_desc)}">
<meta property="og:url" content="{esc(abs_url)}">
<meta property="og:locale" content="da_DK">{og_image}
<meta property="article:published_time" content="{a.date.isoformat()}">
<meta property="article:modified_time" content="{a.modified.isoformat()}">
<meta property="article:author" content="{esc(site['base_url'] + (f"/forfatter/{ekst[0]}/" if ekst else FORFATTER_STI))}">
<meta property="article:section" content="{esc(a.section_name)}">
<script src="{root}static/laes-op.js" defer></script>
<script type="application/ld+json">{breadcrumb_json}</script>
<script type="application/ld+json">{news_article_json}</script>{faq_ld}
"""
    content = f"""
<article class="story">
  <header class="story-head">
    <p class="kicker kicker-{a.section}">{type_label(a, None if er_klar_tale(a) else root)}<a href="{root}{'arkiv/' if er_klar_tale(a) else 'sektion/' + a.section + '/'}">{esc(a.section_name)}</a>{(" · " + esc(a.kicker)) if a.kicker and a.kicker not in (a.type_name, a.section_name, "Forklaret") else ""}</p>
    <h1>{esc(a.title)}</h1>
    {illustration_html(a, root)}
    <p class="standfirst">{esc(a.summary)}</p>
    <p class="meta">{byline(a, root)}{updated}{rettet} · {a.minutes} min. læsning</p>
    {kronik_skribent_html(a, root)}
    <div class="laes-op" role="group" aria-label="Oplæsning af artiklen" hidden>
      <button type="button" class="laes-op-knap" aria-label="Læs artiklen op" aria-pressed="false"><svg class="laes-op-ikon" viewBox="0 0 24 24" width="16" height="16" aria-hidden="true" focusable="false"><path d="M3 9v6h4l5 4V5L7 9H3zm13.5 3a4.5 4.5 0 0 0-2.5-4v8a4.5 4.5 0 0 0 2.5-4zM14 3.2v2.1a7 7 0 0 1 0 13.4v2.1a9 9 0 0 0 0-17.6z" fill="currentColor"/></svg><span class="laes-op-tekst">Læs op</span></button>
      <button type="button" class="laes-op-stop" aria-label="Stop oplæsningen" hidden>Stop</button>
      <span class="laes-op-status visually-hidden" aria-live="polite"></span>
    </div>
  </header>
  {kort_html}
  {('<p class="sag-link">Følg sagen: ' + " · ".join(f'<a href="{root}sag/{sg}/">{esc(SAGER[sg][0])}</a>' for sg in a.sager) + '</p>') if a.sager else ''}
  <div class="story-body">
    {a.body_html}
    {tegning_link(a, arts, root)}
    {ad_slot(site, "artikel-midt")}
  </div>
  <footer class="story-foot">
    {faq_html}
    {corr_html}
    {f'<section class="sources"><h2>Kilder</h2><ul>{sources}</ul></section>' if sources else ''}
    {kronik_note_html(site, a, root) if er_kronik(a) else f'<p class="ai-note">Ansvarshavende redaktør {esc(site.get('redaktoer', ''))} står inde for indholdet og har det redaktionelle og juridiske ansvar. Kunstig intelligens er brugt som værktøj til research og første udkast på baggrund af de nævnte kilder. Har du fundet en fejl? <a href="mailto:{esc(site['kontakt_email'])}">Skriv til os</a> · <a href="{root}rettelser-og-klager/">Rettelser og klager</a> · <a href="{root}saadan-bruger-vi-ai/">Sådan bruger vi AI</a>.</p>'}
    <p class="ai-note">Læs <a href="{root}ugen-i-eu/">Ugen i EU</a> hver søndag.</p>
  </footer>
</article>
{ad_slot(site, "artikel-bund")}
{flere_eu_tal_html(a, arts, root, exclude=related)}
<section class="related"><h2 class="rubric">Læs også</h2><div class="cards">{rel_html}</div></section>
{f'<section class="front-more"><h2 class="rubric">Flere nyheder</h2><div class="cards">{more_html}</div></section>' if more_html else ''}
<p class="front-archive"><a href="{root}arkiv/">Se alle artikler i arkivet →</a></p>
"""
    return layout(site, sections, root, a.title, content, description=meta_desc, active=a.section, extra_head=head,
                  seo_title=(getattr(a, 'seo_title', '') or None))


def json_str(s):
    import json
    return json.dumps(s, ensure_ascii=False).replace("</", "<\\/")


def collection_page_ld(site, title, description, canonical_path):
    import json as _json
    abs_url = f"{site['base_url']}/{canonical_path.lstrip('/')}"
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "@id": abs_url + "#collection",
          "url": abs_url, "name": title, "description": description, "inLanguage": "da",
          "isPartOf": {"@id": site["base_url"] + "/#website"},
          "publisher": {"@id": site["base_url"] + "/#org"}}
    return '<script type="application/ld+json">' + _json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def render_list(site, sections, root, title, intro, arts, active=None, canonical_path=None, seo_title=None, description=None, extra_head=""):
    arts = uden_klar_tale(arts)
    by_day = {}
    for a in arts:
        by_day.setdefault(a.date.date(), []).append(a)
    blocks = ""
    for day, items in by_day.items():
        d = dt.datetime.combine(day, dt.time(), TZ)
        lis = "".join(
            card(a, root, "list")
            for a in items)
        blocks += f'<section class="day"><h2 class="rubric">{dansk_dato(d, med_ugedag=True)}</h2><div class="cards">{lis}</div></section>'
    if not blocks:
        blocks = "<p>Der er endnu ingen artikler her.</p>"
    content = f'<header class="page-head"><h1>{esc(title)}</h1><p>{esc(intro)}</p></header>{blocks}'
    return layout(site, sections, root, title, content, description=description or intro, active=active,
                  canonical_path=canonical_path, seo_title=seo_title, extra_head=extra_head)


SIDER = ROOT / "content" / "sider"
PAGES = {
    "redaktion-og-metode": SIDER / "redaktion-og-metode.md",
    "om-os": SIDER / "om-os.md",
    "redaktionelle-retningslinjer": ROOT / "content" / "redaktionelle-retningslinjer.md",
    "saadan-bruger-vi-ai": SIDER / "saadan-bruger-vi-ai.md",
    "rettelser-og-klager": SIDER / "rettelser-og-klager.md",
    "ugen-i-eu": SIDER / "ugen-i-eu.md",
    "eu-grafer": SIDER / "eu-grafer.md",
    "om-eu": SIDER / "om-eu.md",
    "vilkaar": SIDER / "vilkaar.md",
    "data": SIDER / "data.md",
    "mcp": SIDER / "mcp.md",
    "klar-tale": SIDER / "klar-tale.md",
    "klar-tale-saadan-arbejder-vi": SIDER / "klar-tale-saadan-arbejder-vi.md",
    "privatlivspolitik": SIDER / "privatlivspolitik.md",
}


def _rettelse_dato_noegle(datotekst):
    """Sorteringsnøgle for danske datotekster som '9. december 2026, 20.55'.

    Rettelsernes datoer står som dansk tekst i front matter; sorteres der på
    selve teksten, ender 9. november før 9. december. Parse derfor dag,
    månedsnavn, år og evt. klokkeslæt til tal. Uigenkendelige tekster
    sorteres sidst.
    """
    m = re.match(r"\s*(\d{1,2})\.\s+(\w+)\s+(\d{4})(?:,?\s*(?:kl\.\s*)?(\d{1,2})\.(\d{2}))?",
                 str(datotekst).lower())
    if not m or m.group(2) not in MAANEDER:
        return (0, 0, 0, 0, 0)
    dag, maaned, aar, time, minut = m.groups()
    return (int(aar), MAANEDER.index(maaned) + 1, int(dag),
            int(time or 0), int(minut or 0))


def corrections_log(site, arts, root):
    """Offentlig rettelseslog: alle rettelser fra artiklernes front matter, nyeste først."""
    rows = sorted(((d, t, a) for a in arts for d, t in a.corrections),
                  key=lambda x: _rettelse_dato_noegle(x[0]), reverse=True)
    if not rows:
        return ('<p class="meta">Der er endnu ikke registreret rettelser. Når vi retter en faktuel fejl, '
                'står rettelsen både nederst i artiklen og her.</p>')
    return '<ul class="list corrections-log">' + "".join(
        f'<li><p class="meta">{esc(d)}</p><a href="{root}{a.url}"><h3>{esc(a.title)}</h3></a><p>{inline_md(t)}</p></li>'
        for d, t, a in rows) + "</ul>"


def list_item(a: Article, root):
    """Listepunkt med thumbnail (sektion, arkiv, type, forklaringer)."""
    if a.illustration:
        thumb_class = "list-thumb list-thumb-graf" if is_graphic(a) else "list-thumb"
        thumb = (f'<a class="{thumb_class}" href="{root}{a.url}" tabindex="-1" aria-hidden="true"><img {img_attrs(root, a.illustration, SIZES_LISTE)} '
                 f'alt="{esc(a.illustration_alt or a.title)}" width="1280" height="720" loading="lazy" decoding="async"></a>')
    else:
        thumb = (f'<a class="list-thumb card-placeholder" href="{root}{a.url}" tabindex="-1" aria-hidden="true">'
                 f'<span class="ph-logo">E</span></a>')
    return (f'<li class="list-item">{thumb}<div class="list-body"><p class="kicker kicker-{a.section}">{type_label(a)}{esc(a.section_name)}</p>'
            f'<a href="{root}{a.url}"><h3>{esc(a.title)}</h3></a><p>{esc(a.summary)}</p></div></li>')


def klar_tale_list(arts, root):
    kt = [a for a in arts if er_klar_tale(a)]
    if not kt:
        return "<p>Der er ingen nyheder endnu.</p>"
    return '<ul class="list">' + "".join(
        f'<li><p class="meta">{a.date.strftime("%d-%m-%Y")}</p><a href="{root}{a.url}"><h3>{esc(a.title)}</h3></a><p>{esc(a.summary)}</p></li>'
        for a in kt) + "</ul>"


def er_ugen_i_eu(a: Article) -> bool:
    return (not er_klar_tale(a)) and (
        a.type == "ugen-i-eu" or a.slug.startswith("ugen-i-eu") or a.title.lower().startswith("ugen i eu"))


def ugen_i_eu_list(arts, root):
    items = [a for a in arts if er_ugen_i_eu(a)]
    if not items:
        return "<p>Der er endnu ingen udgaver af Ugen i EU.</p>"
    return '<ul class="list">' + "".join(
        f'<li><p class="meta">{dansk_dato(a.date)}</p><a href="{root}{a.url}"><h3>{esc(a.title)}</h3></a><p>{esc(a.summary)}</p></li>'
        for a in items) + "</ul>"


def er_eu_graf(a: Article) -> bool:
    return (not er_klar_tale(a)) and (
        a.slug.startswith("eu-graf") or a.title.lower().startswith("eu-graf")
        or "eu-graf" in (a.kicker or "").lower())


def er_eu_tal(a: Article) -> bool:
    """EU-graf-serien: graf-artikler plus 'EU i tal'-artikler (fx madaffald)."""
    return er_eu_graf(a) or (a.kicker or "").strip().lower() == "eu i tal"


def flere_eu_tal_html(a, arts, root, exclude=()):
    """Synlig serie-boks 'Flere EU-tal' på EU-graf-artikler: intern linking mellem
    graf-artiklerne, som står for ca. en tredjedel af Google-klikkene. Viser de
    nyeste andre EU-tal-artikler, der ikke allerede står i 'Læs også'."""
    if not er_eu_tal(a):
        return ""
    udeluk = {x.slug for x in exclude} | {a.slug}
    items = [x for x in arts if x.slug not in udeluk and er_eu_tal(x)][:5]
    if not items:
        return ""
    lis = "".join(
        f'<li><a href="{root}{x.url}">{esc(x.title)}</a> '
        f'<time datetime="{x.date.isoformat()}">{dansk_dato(x.date)}</time></li>'
        for x in items)
    return ('<aside class="eu-tal-boks" aria-label="Flere EU-tal">'
            '<h2 class="rubric">Flere EU-tal</h2>'
            f'<ul>{lis}</ul>'
            f'<p><a href="{root}eu-grafer/">Se alle EU-grafer →</a></p></aside>')


def eu_grafer_list(arts, root):
    items = [a for a in arts if er_eu_graf(a)]
    if not items:
        return "<p>Der er endnu ingen EU-grafer.</p>"
    return '<ul class="list">' + "".join(list_item(a, root) for a in items) + "</ul>"


def explainer_list(arts, root):
    ex = [a for a in uden_klar_tale(arts)  if a.type in ("forklaring", "long-read", "faktatjek", "analyse")]
    if not ex:
        return "<p>Der er endnu ingen forklaringer.</p>"
    return '<div class="cards">' + "".join(card(a, root, "list") for a in ex) + "</div>"


def render_sag(site, sections, slug, arts):
    root = "../../"
    name, intro = SAGER[slug]
    sa = [a for a in uden_klar_tale(arts)  if slug in a.sager]
    grid = "".join(card(a, root) for a in sa) or "<p>Der er endnu ingen artikler i sagen.</p>"
    content = (f'<header class="page-head"><p class="kicker">Sag</p><h1>{esc(name)}</h1><p>{esc(intro)}</p>'
               f'<p class="meta">{len(sa)} artikler · senest opdateret {dansk_dato(sa[0].date, med_tid=True) if sa else ""}</p></header>'
               f'<div class="grid grid-3">{grid}</div>')
    return layout(site, sections, root, name, content, description=intro, canonical_path=f"sag/{slug}/")


def render_topics(site, sections, arts):
    root = "../"
    arts = uden_klar_tale(arts)
    sag = "".join(
        f'<li><a href="{root}sag/{k}/"><h3>{esc(n)}</h3></a><p>{esc(d)} ({sum(1 for a in arts if k in a.sager)} artikler)</p></li>'
        for k, (n, d) in SAGER.items())
    sec = "".join(
        f'<li><a href="{root}sektion/{s}/"><h3>{esc(n)}</h3></a><p>{sum(1 for a in arts if a.section == s)} artikler</p></li>'
        for s, n in sections.items() if s != "klar-tale")
    typ = "".join(
        f'<li><a href="{root}{type_sti(t)}"><h3>{esc(n)}</h3></a><p>{esc(TYPE_BESKRIVELSE[t])} ({sum(1 for a in arts if a.type == t)} artikler)</p></li>'
        for t, n in ARTIKELTYPER.items() if t != "klar-tale")
    content = (f'<header class="page-head"><h1>Emner og artikeltyper</h1><p>Find artikler efter emne eller efter type. '
               f'Alle artikler ligger også i <a href="{root}arkiv/">arkivet</a>.</p></header>'
               f'<section><h2 class="rubric">Sager vi følger</h2><ul class="list">{sag}</ul></section>'
               f'<div class="topics-grid"><section><h2 class="rubric">Emner</h2><ul class="list">{sec}</ul></section>'
               f'<section><h2 class="rubric">Artikeltyper</h2><ul class="list">{typ}</ul></section></div>')
    return layout(site, sections, root, "Emner og artikeltyper", content, canonical_path="emner/",
                  description=("Find artikler på Europaposten efter emne, sektion og artikeltype: sager vi følger, "
                               "nyheder, ministersvar, forklaringer, faktatjek, analyser og EU-grafer."))


def dataset_creator_ld(site):
    """Skaber/udgiver af et datasæt som fuldt Organization-objekt.
    Google Search Console kan ikke slå en ren @id-reference op og melder
    "Ugyldig objekttype for feltet creator", så typen og navnet står direkte her."""
    return {"@type": "Organization", "@id": site["base_url"] + "/#org", "name": site["navn"],
            "url": site["base_url"] + "/", "sameAs": SAME_AS}


def render_page(site, sections, path: Path, arts=(), slug=None):
    """Simpel side (fx redaktionelle retningslinjer) fra Markdown med front matter.
    Pladsholdere i teksten: {{rettelseslog}}, {{forklaringer}}, {{redaktoer}}, {{email}}, {{antal_artikler}}."""
    root = "../"
    meta, body = parse_front_matter(path.read_text(encoding="utf-8"), path)
    blocks = {"{{rettelseslog}}": corrections_log(site, arts, root), "{{forklaringer}}": explainer_list(arts, root),
              "{{data_tabeller_inflation_ledighed}}": data_tabel_charts(), "{{data_tabel_el}}": data_tabel_el(),
              "{{data_tabel_ted}}": data_tabel_ted(), "{{data_tabel_lobby}}": data_tabel_lobby(),
              "{{data_tabel_sanktioner}}": data_tabel_sanktioner(),
              "{{data_tabel_mff}}": data_tabel_csv("europaposten-mff-afstemning-dk-2026-04-28.csv",
                                                   ["navn", "parti", "gruppe_europa_parlamentet", "stemme"],
                                                   ["Medlem", "Parti", "Gruppe i Europa-Parlamentet", "Stemme"]),
              "{{data_tabel_fisk}}": data_tabel_csv("europaposten-fiskekvoter-nordsoeen-2027.csv",
                                                   ["art", "omraade", "totalkvote_2027_ton", "aendring_fra_2026_procent"],
                                                   ["Art", "Område", "Totalkvote 2027 (ton)", "Ændring fra 2026 (pct.)"]),
              "{{klar_tale}}": klar_tale_list(arts, root), "{{ugen_i_eu_arkiv}}": ugen_i_eu_list(arts, root),
              "{{eu_grafer_arkiv}}": eu_grafer_list(arts, root)}
    body = (body.replace("{{redaktoer}}", site.get("redaktoer", "")).replace("{{email}}", site["kontakt_email"])
            .replace("{{antal_artikler}}", str(len(arts)))
            .replace("{{udgivelsestakt}}", udgivelsestakt(arts)))
    title = meta.get("title", path.stem)
    body_html = markdown(body)
    for k, v in blocks.items():
        body_html = body_html.replace(f"<p>{k}</p>", v)
    upd = f'<p class="meta">Senest opdateret: {esc(meta["updated"])}</p>' if meta.get("updated") else ""
    content = f"""
<article class="story about">
  <header class="story-head"><h1>{esc(title)}</h1>
  <p class="standfirst">{esc(meta.get("summary", ""))}</p>{upd}</header>
  <div class="story-body">
{body_html}
  </div>
</article>"""
    extra = ""
    import json as _json
    if slug in ("om-os", "redaktion-og-metode") and site.get("redaktoer"):
        ld = {"@context": "https://schema.org", "@graph": [org_ld(site), person_ld(site)]}
        extra = '<script type="application/ld+json">' + _json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>"
    elif slug in ("ugen-i-eu", "om-eu"):
        extra = collection_page_ld(site, title, meta.get("summary", ""), f"{slug}/")
    elif slug == "data":
        abs_url = f"{site['base_url']}/data/"
        filer = data_filer()
        ld = {"@context": "https://schema.org", "@graph": [
            {"@type": "CollectionPage", "@id": abs_url + "#collection", "url": abs_url,
             "name": title, "description": meta.get("summary", ""), "inLanguage": "da",
             "isPartOf": {"@id": site["base_url"] + "/#website"},
             "publisher": {"@id": site["base_url"] + "/#org"},
             "mainEntity": {"@id": abs_url + "#dataset"}},
            {"@type": "Dataset", "@id": abs_url + "#dataset", "name": "Europapostens åbne EU-data",
             "description": meta.get("summary", ""), "url": abs_url, "inLanguage": "da",
             "license": "https://creativecommons.org/licenses/by/4.0/",
             "creator": dataset_creator_ld(site),
             "publisher": dataset_creator_ld(site),
             "isAccessibleForFree": True,
             "spatialCoverage": {"@type": "Place", "name": "Den Europæiske Union"},
             "distribution": [{"@type": "DataDownload", "contentUrl": site["base_url"] + "/" + f,
                               "encodingFormat": "text/csv" if f.endswith(".csv") else "application/json"} for f in filer]}
        ]}
        if meta.get("updated"):
            ld["@graph"][1]["dateModified"] = str(meta["updated"])
        extra = '<script type="application/ld+json">' + _json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>"
    elif slug == "eu-grafer":
        abs_url = f"{site['base_url']}/eu-grafer/"
        ld = {"@context": "https://schema.org", "@graph": [
            {"@type": "CollectionPage", "@id": abs_url + "#collection", "url": abs_url,
             "name": title, "description": meta.get("summary", ""), "inLanguage": "da",
             "publisher": {"@id": site["base_url"] + "/#org"}},
            {"@type": "Dataset", "@id": abs_url + "#dataset", "name": "Europapostens EU-grafer og åbne EU-datasæt",
             "description": "Verificerede sammenligninger mellem Danmark og EU baseret på Eurostat, ECB, OECD, ENTSO-E og andre officielle primærkilder.",
             "url": abs_url, "license": "https://creativecommons.org/licenses/by/4.0/", "inLanguage": "da",
             "creator": dataset_creator_ld(site),
             "publisher": dataset_creator_ld(site),
             "isAccessibleForFree": True,
             "spatialCoverage": {"@type": "Place", "name": "Den Europæiske Union"},
             "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json",
                               "contentUrl": "https://api.europaposten.dk/v1/datapackage.json"}]}
        ]}
        if meta.get("updated"):
            ld["@graph"][1]["dateModified"] = str(meta["updated"])
        extra = '<script type="application/ld+json">' + _json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>"
    return layout(site, sections, root, title, content, description=meta.get("summary"),
                  canonical_path=f"{slug}/" if slug else None, extra_head=extra)


def render_forfatter_oversigt(site, sections, arts):
    """Oversigtsside på /forfatter/ med redaktion, skribenter og gæsteindlæg."""
    root = "../"
    navn = site.get("redaktoer", "")
    ekst_html = "".join(
        f'<li><a href="{root}forfatter/{slug}/"><h3>{esc(info["navn"])}</h3></a>'
        f'<p>{esc(info.get("titel", "Gæsteskribent"))} – {esc(info.get("bio", ""))}</p></li>'
        for slug, info in EKSTERNE_FORFATTERE.items()
    )
    ekst_sektion = (f'<h2>Skribenter og samarbejdspartnere</h2><ul class="list">{ekst_html}</ul>'
                    if ekst_html else
                    '<h2>Gæsteindlæg og journalistiske samarbejder</h2>'
                    '<p>Europaposten bringer løbende gæsteindlæg fra fagpersoner, forskere og samarbejdende journalister. '
                    'Hver navngiven skribent får egen byline og forfatterside. Vil du bidrage med et gæsteindlæg eller et '
                    f'tværnationalt samarbejde, så skriv til <a href="mailto:{esc(site["kontakt_email"])}">{esc(site["kontakt_email"])}</a>.</p>')
    content = f"""
<article class="story about">
  <header class="story-head"><h1>Redaktion og skribenter</h1>
  <p class="standfirst">Hvem der redigerer og skriver på Europaposten.</p></header>
  <div class="story-body">
    <h2>Ansvarshavende redaktion</h2>
    <ul class="list">
      <li><a href="{root}forfatter/silas-grasoe/"><h3>{esc(navn)}</h3></a>
      <p>{esc(site.get("redaktoer_titel", "Chefredaktør og ansvarshavende redaktør"))} siden oktober 2026. Har det redaktionelle og juridiske ansvar for indholdet på europaposten.dk.</p></li>
    </ul>
    {ekst_sektion}
    <p>Læs mere om arbejdsgange, primærkilder, AI-brug og tilmeldingen til Pressenævnet (registreret 3. december 2026, sag nr. 2026-11672) på <a href="{root}redaktion-og-metode/">Redaktion og metode</a>.</p>
  </div>
</article>"""
    extra = collection_page_ld(site, "Redaktion og skribenter", "Oversigt over ansvarshavende redaktør og skribenter på Europaposten.", "forfatter/")
    return layout(site, sections, root, "Redaktion og skribenter", content,
                  description="Oversigt over redaktion, ansvarshavende redaktør og skribenter på Europaposten.",
                  canonical_path="forfatter/", extra_head=extra)


def render_forfatter(site, sections, arts):
    """Forfatterside for den ansvarshavende redaktør: ProfilePage + seneste artikler."""
    root = "../../"
    navn = site.get("redaktoer", "")
    abs_url = site["base_url"] + FORFATTER_STI
    import json as _json
    profile = {"@context": "https://schema.org", "@type": "ProfilePage", "@id": abs_url + "#profile",
               "url": abs_url, "name": f"{navn} – ansvarshavende redaktør",
               "mainEntity": person_ld(site)}
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": site["navn"], "item": site["base_url"] + "/"},
        {"@type": "ListItem", "position": 2, "name": "Forfatter", "item": site["base_url"] + "/forfatter/"},
        {"@type": "ListItem", "position": 3, "name": navn, "item": abs_url}]}
    head = (f'<link rel="canonical" href="{esc(abs_url)}">\n<meta property="og:url" content="{esc(abs_url)}">\n'
            + social_default_head(site, f"{navn} – ansvarshavende redaktør | {site['navn']}",
                                  f"{navn} er ansvarshavende redaktør på Europaposten og redigerer mediets artikler om EU-politik med dansk vinkel.")
            + "\n" + '<script type="application/ld+json">' + _json.dumps(profile, ensure_ascii=False).replace("</", "<\\/") + "</script>"
            + "\n" + '<script type="application/ld+json">' + _json.dumps(crumbs, ensure_ascii=False).replace("</", "<\\/") + "</script>")
    seneste = "".join(card(a, root, "list") for a in uden_klar_tale(arts)[:12])
    content = f"""
<article class="story about">
  <header class="story-head"><p class="kicker">Forfatter</p><h1>{esc(navn)} – ansvarshavende redaktør</h1></header>
  <div class="story-body">
    <figure class="story-illustration inline-illustration"><img src="{root}billeder/silas-grasoe.jpg" alt="Silas Grasø, chefredaktør på Europaposten" width="400" height="400" loading="lazy" decoding="async"><figcaption class="illustration-credit"><span class="illustration-caption">{esc(navn)}, chefredaktør og ansvarshavende redaktør på Europaposten.</span> <span class="illustration-credit-line">Foto: Privat</span></figcaption></figure>
    <p>{esc(navn)} er chefredaktør og ansvarshavende redaktør på Europaposten siden oktober 2026. Han dækker EU-politik med dansk vinkel – fra de danske MEP'ers afstemninger og ministrenes svar til Folketinget til EU-grafer og forklaringer af beslutninger i Kommissionen, Rådet og Europa-Parlamentet – og har det redaktionelle og juridiske ansvar for mediets indhold.</p>
    <p>Har du en rettelse eller et tip, så skriv til redaktionen på <a href="mailto:{esc(site['kontakt_email'])}">{esc(site['kontakt_email'])}</a>. Læs også <a href="{root}om-os/">om Europaposten og redaktionen</a> og <a href="{root}saadan-bruger-vi-ai/">sådan bruger vi AI</a>.</p>
  </div>
</article>
<section class="related"><h2 class="rubric">Seneste artikler redigeret af {esc(navn)}</h2><div class="cards">{seneste}</div></section>
"""
    return layout(site, sections, root, f"{navn} – ansvarshavende redaktør", content,
                  description=f"{navn} er ansvarshavende redaktør på Europaposten og redigerer mediets artikler om EU-politik med dansk vinkel.",
                  extra_head=head)


def render_forfatter_index(site, sections, arts):
    """Oversigt over forfattere (bruges som breadcrumb-niveau over forfattersiderne)."""
    root = "../"
    navn = site.get("redaktoer", "")
    content = (f'<header class="page-head"><h1>Forfattere</h1><p>Europapostens ansvarshavende redaktør har det redaktionelle og juridiske ansvar for mediets artikler.</p></header>'
               f'<ul class="list"><li class="list-item"><div class="list-body"><a href="{root}forfatter/silas-grasoe/"><h3>{esc(navn)}</h3></a>'
               f'<p>Ansvarshavende redaktør · {len(arts)} artikler</p></div></li></ul>')
    return layout(site, sections, root, "Forfattere", content, canonical_path="forfatter/",
                  description="Europapostens forfattere og redaktør: hvem der har ansvaret for mediets EU-artikler med dansk vinkel.")


def render_search_index(site, sections, arts):
    """Søgeindeks som JSON: titel, manchet, emne, sektion, type og sag for hver artikel."""
    import json as _json
    items = []
    for a in uden_klar_tale(arts):
        items.append({
            "t": a.title, "u": a.url, "s": a.summary, "k": a.kicker or "",
            "n": a.section_name, "y": a.type_name, "d": dansk_dato(a.date),
            "g": [SAGER[sg][0] for sg in a.sager if sg in SAGER],
        })
    return _json.dumps({"artikler": items}, ensure_ascii=False, separators=(",", ":"))


def render_search(site, sections, arts):
    root = "../"
    content = (f'<header class="page-head"><h1>Søg</h1>'
               f'<p>Søg i alle {len(arts)} artikler på {esc(site["navn"])}. Skriv et eller flere ord.</p></header>'
               f'<form id="soeg-form" class="soeg-form" role="search" action="{root}soeg/" method="get" data-index="{root}soeg-data.json">'
               f'<label class="soeg-label" for="soeg-q">Søgeord</label>'
               f'<div class="soeg-raekke"><input id="soeg-q" name="q" type="search" autocomplete="off" spellcheck="false" placeholder="Fx torsk, AI eller klimakvote">'
               f'<button type="submit">Søg</button></div></form>'
               f'<p id="soeg-status" class="soeg-status" aria-live="polite"></p>'
               f'<ul id="soeg-resultater" class="list soeg-liste"></ul>'
               f'<noscript><p>Søgningen kræver JavaScript. Alle artikler ligger i <a href="{root}arkiv/">arkivet</a>.</p></noscript>'
               f'<script src="{root}static/soeg.js" defer></script>')
    return layout(site, sections, root, "Søg", content, canonical_path="soeg/", robots="noindex, follow",
                  description=f"Søg i alle artikler på {site['navn']} om EU-politik, økonomi, migration, klima og forsvar.")


def render_manifest(site):
    """Web-app-manifest, så sitet kan lægges på hjemskærmen på mobilen."""
    import json as _json
    return _json.dumps({
        "name": site["navn"], "short_name": site["navn"], "description": site["beskrivelse"],
        "lang": site.get("sprog", "da"), "start_url": "/", "scope": "/", "display": "standalone",
        "background_color": "#ffffff", "theme_color": "#ffffff",
        "icons": [{"src": "/static/logo-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"}],
    }, ensure_ascii=False, indent=2) + "\n"


def render_rss(site, arts):
    arts = uden_klar_tale(arts)
    items = ""
    for a in arts[:30]:
        link = f"{site['base_url']}/{a.url}"
        items += f"""<item><title>{esc(a.title)}</title><link>{esc(link)}</link><guid isPermaLink="true">{esc(link)}</guid><pubDate>{format_datetime(a.date)}</pubDate><category>{esc(a.section_name)}</category><description>{esc(a.summary+(chr(32)+'Kort'+chr(32)+'fortalt:'+chr(32)+chr(32).join(a.kort_fortalt)if(a.kort_fortalt)else'')+(chr(32)+chr(32).join(a.body_md.replace('#','').split())[:400]if(len(a.summary)+sum(map(len,a.kort_fortalt))<320)else''))}</description><dc:creator>{esc((ekstern_forfatter_for(a) or (None, {"navn": "Europaposten-redaktionen"}))[1]["navn"])}</dc:creator>{rss_image(site, a)}</item>\n"""
    last = format_datetime(arts[0].date if arts else dt.datetime.now(TZ))
    return f"""<?xml version="1.0" encoding="utf-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:media="http://search.yahoo.com/mrss/" xmlns:dc="http://purl.org/dc/elements/1.1/">
<channel>
<title>{esc(site['navn'])}</title>
<link>{esc(site['base_url'])}/</link>
<description>{esc(site['beskrivelse'])}</description>
<language>da</language>
<lastBuildDate>{last}</lastBuildDate>
<atom:link href="{esc(site['base_url'])}/rss.xml" rel="self" type="application/rss+xml"/>
{items}</channel>
</rss>
"""


def rss_image(site, a):
    if not a.illustration:
        return ""
    return f'<media:content url="{esc(site["base_url"])}/billeder/{esc(a.illustration)}" medium="image"/>'


def render_news_sitemap(site, arts, now=None):
    """Google News-sitemap: kun artikler fra de seneste 48 timer (Googles krav)."""
    now = now or dt.datetime.now(TZ)
    recent = [a for a in uden_klar_tale(arts) if now - a.date <= dt.timedelta(hours=48) and a.date <= now]
    body = "".join(
        f"<url><loc>{esc(site['base_url'])}/{a.url}</loc><news:news><news:publication><news:name>{esc(site['navn'])}</news:name>"
        f"<news:language>da</news:language></news:publication><news:publication_date>{a.date.isoformat()}</news:publication_date>"
        f"<news:title>{esc(a.title)}</news:title></news:news></url>" for a in recent)
    return ('<?xml version="1.0" encoding="utf-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            f'xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">{body}</urlset>\n')


# ---------------------------------------------------------------- åbne data som tekst (GEO 29.12.2026)
EU_PLATFORM = STATIC / "data" / "eu-platform"


def data_filer() -> list[str]:
    """Relative stier til de CSV/JSON-datafiler, der udgives (til sitemap og Dataset-schema)."""
    ud = []
    if EU_PLATFORM.exists():
        for p in sorted(EU_PLATFORM.rglob("*")):
            if p.is_file() and p.suffix in (".json", ".csv"):
                ud.append("data/eu-platform/" + p.relative_to(EU_PLATFORM).as_posix())
    for p in sorted((STATIC / "data").glob("*.csv")):
        ud.append("static/data/" + p.name)
    return ud


def _json_fil(rel):
    p = EU_PLATFORM / rel
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def dk_tal(v, dec=1):
    """Tal med dansk tusindtals- og decimaltegn."""
    if v is None or v == "":
        return "–"
    try:
        x = float(v)
    except (TypeError, ValueError):
        return esc(str(v))
    if dec == 0 or x == int(x) and dec == 0:
        t = f"{x:,.0f}"
    else:
        t = f"{x:,.{dec}f}"
    return t.replace(",", "X").replace(".", ",").replace("X", ".")


def _heltal(v):
    return dk_tal(v, 0)


def _maaned(p):
    try:
        y, m = str(p).split("-")[:2]
        return f"{MAANEDER[int(m) - 1][:3]}. {y}"
    except (ValueError, IndexError):
        return esc(str(p))


def _tid_dk(iso):
    try:
        d = dt.datetime.fromisoformat(str(iso).replace("Z", "+00:00")).astimezone(TZ)
        return f"{d.day}. {MAANEDER[d.month - 1][:3]} {d.year} kl. {d:%H.%M}"
    except ValueError:
        return esc(str(iso))


def _dato_dk(iso):
    try:
        d = dt.date.fromisoformat(str(iso)[:10])
        return f"{d.day}. {MAANEDER[d.month - 1][:3]} {d.year}"
    except ValueError:
        return esc(str(iso or ""))


def _tabel(head, rows, caption):
    if not rows:
        return ""
    h = "".join(f'<th scope="col">{esc(c)}</th>' for c in head)
    b = "".join("<tr>" + "".join((f'<th scope="row">{c}</th>' if i == 0 else f"<td>{c}</td>") for i, c in enumerate(r)) + "</tr>" for r in rows)
    return (f'<div class="table-wrap data-tabel"><table><caption>{esc(caption)}</caption>'
            f"<thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>")


def data_tabel_charts(maaneder=12):
    ud = []
    for rel in ("charts/dk_hicp_vs_eu.json", "charts/dk_unemployment_vs_eu.json"):
        d = _json_fil(rel)
        if not d:
            continue
        dk = {r["period"]: r.get("value") for r in d.get("series", {}).get("DK", [])}
        eu = {r["period"]: r.get("value") for r in d.get("series", {}).get("EU27_2020", [])}
        perioder = sorted(set(dk) | set(eu))[-maaneder:]
        rows = [[_maaned(p), dk_tal(dk.get(p)), dk_tal(eu.get(p))] for p in reversed(perioder)]
        enhed = d.get("unit", "")
        seneste = perioder[-1] if perioder else ""
        tekst = ""
        if seneste:
            tekst = (f'<p>{esc(d.get("title", ""))}: I {_maaned(seneste)} var tallet {dk_tal(dk.get(seneste))} {esc(enhed)} '
                     f'i Danmark og {dk_tal(eu.get(seneste))} {esc(enhed)} i EU.</p>')
        ud.append(tekst + _tabel(["Måned", f"Danmark ({enhed})", f"EU ({enhed})"], rows,
                                 f'{d.get("title", "")}, de seneste {len(perioder)} måneder. Kilde: {d.get("source_line", "")}'))
    return "\n".join(x for x in ud if x)


def data_tabel_el():
    d = _json_fil("packs/energy.json")
    if not d:
        return ""
    grupper = {}
    for r in d.get("latest", []):
        g = grupper.setdefault(r["direction_id"], {"label": r.get("label", r["direction_id"]), "period": r["period"], "mw": 0.0})
        g["mw"] += float(r.get("obs_value") or 0)
    # Retninger, der mangler i 'latest': brug den seneste måling i serien (sum ved samme tidspunkt).
    for dirn in d.get("directions", []):
        k = dirn["id"]
        serie = d.get("series", {}).get(k) or []
        if k in grupper or not serie:
            continue
        sidst = max(str(r.get("period", "")) for r in serie)
        mw = sum(float(r.get("obs_value", r.get("value", 0)) or 0) for r in serie if str(r.get("period", "")) == sidst)
        grupper[k] = {"label": dirn.get("label", k), "period": sidst, "mw": mw}
    orden = [x["id"] for x in d.get("directions", [])] or list(grupper)
    rows = [[esc(grupper[k]["label"]), dk_tal(grupper[k]["mw"], 0), _tid_dk(grupper[k]["period"])] for k in orden if k in grupper]
    k = d.get("kpis", {})
    tekst = ""
    if k:
        tekst = (f'<p>Udsnittet har {_heltal(k.get("observation_count"))} målinger fordelt på {_heltal(k.get("direction_count"))} retninger. '
                 f'Den største enkelte måling var {dk_tal(k.get("peak_observation_mw"), 0)} MW ({esc(k.get("peak_observation_label", ""))}, '
                 f'{_tid_dk(k.get("peak_observation_period", ""))}).</p>')
    return tekst + _tabel(["Retning", "MW", "Seneste måling"], rows,
                          "Seneste elstrøm over Danmarks grænser pr. retning (MW). Kilde: " + d.get("source_line", ""))


def data_tabel_ted(antal=15):
    d = _json_fil("packs/ted.json")
    if not d:
        return ""
    k = d.get("kpis", {})
    tekst = ""
    if k:
        tekst = (f'<p>Udsnittet har {_heltal(k.get("notice_count"))} bekendtgørelser, heraf {_heltal(k.get("danish_notice_count"))} '
                 f'med dansk ordregiver. Den seneste er offentliggjort {_dato_dk(k.get("latest_publication_date"))}.</p>')
    dk = [n for n in d.get("notices", []) if n.get("is_danish")]
    dk.sort(key=lambda n: n.get("publication_date", ""), reverse=True)
    rows = []
    for n in dk[:antal]:
        vaerdi = "–" if n.get("estimated_value") in (None, "") else f'{_heltal(n["estimated_value"])} {esc(n.get("currency") or "")}'.strip()
        rows.append([_dato_dk(n.get("publication_date")), esc(n.get("buyer_name") or ""), esc(n.get("title") or ""),
                     esc(n.get("cpv_label") or ""), vaerdi])
    return tekst + _tabel(["Dato", "Ordregiver", "Titel", "Sektor", "Anslået værdi"], rows,
                          f"De {len(rows)} seneste EU-udbud med dansk ordregiver. Kilde: " + d.get("source_line", ""))


def data_tabel_lobby(antal=15):
    d = _json_fil("packs/lobby.json")
    if not d:
        return ""
    k = d.get("kpis", {})
    tekst = ""
    if k:
        tekst = (f'<p>EU\'s lobbyregister har {_heltal(k.get("organisation_count"))} organisationer, heraf '
                 f'{_heltal(k.get("danish_organisation_count"))} danske. De danske organisationer har tilsammen indberettet '
                 f'lobbyudgifter for {_heltal(k.get("danish_spend_eur"))} euro og har {_heltal(k.get("danish_ep_accredited"))} '
                 f'akkrediterede personer til Europa-Parlamentet.</p>')
    dk = sorted(d.get("danish", []), key=lambda o: float(o.get("lobby_spend_eur") or 0), reverse=True)
    rows = [[esc(o.get("name") or ""), esc(o.get("city") or ""), _heltal(o.get("lobby_spend_eur")),
             dk_tal(o.get("members_fte")), _heltal(o.get("ep_accredited_persons"))] for o in dk[:antal]]
    return tekst + _tabel(["Organisation", "By", "Lobbyudgifter (euro)", "Fuldtidsansatte", "EP-adgang (personer)"], rows,
                          f"De {len(rows)} danske organisationer med de højeste indberettede lobbyudgifter. Kilde: " + d.get("source_line", ""))


def data_tabel_sanktioner():
    d = _json_fil("packs/sanctions.json")
    if not d:
        return ""
    k = d.get("kpis", {})
    tekst = ""
    if k:
        tekst = (f'<p>EU\'s sanktionsliste har {_heltal(k.get("listing_count"))} opførelser fordelt på {_heltal(k.get("regime_count"))} regimer. '
                 f'{_heltal(k.get("recent_additions_90d"))} er kommet til de seneste 90 dage. Den seneste opførelse er fra '
                 f'{_dato_dk(k.get("latest_listed_on"))}.</p>')
    reg = sorted(d.get("regimes", []), key=lambda r: int(r.get("listing_count") or 0), reverse=True)
    rows = [[esc(r.get("programme") or ""), _heltal(r.get("listing_count")), _heltal(r.get("recent_additions_90d")),
             _dato_dk(r.get("latest_listed_on"))] for r in reg]
    return tekst + _tabel(["Regime", "Opførelser", "Nye seneste 90 dage", "Seneste opførelse"], rows,
                          "EU-sanktioner pr. regime. Kilde: " + d.get("source_line", ""))


def data_tabel_csv(navn, felter, overskrifter):
    p = STATIC / "data" / navn
    if not p.exists():
        return ""
    with p.open(encoding="utf-8", newline="") as f:
        raekker = list(csv.DictReader(f))
    rows = []
    for r in raekker:
        ud = []
        for felt in felter:
            v = (r.get(felt) or "").strip()
            if felt in ("totalkvote_2027_ton",):
                ud.append(_heltal(v) if v else "–")
            elif felt == "aendring_fra_2026_procent":
                ud.append(dk_tal(v) if v else "–")
            else:
                ud.append(esc(v))
        rows.append(ud)
    return _tabel(overskrifter, rows, navn)


def udgivelsestakt(arts) -> str:
    """Gennemsnitligt antal udgivelser pr. dag siden den første artikel, inkl. tegninger og grafer."""
    if not arts:
        return ""
    foerste = min(a.date.date() for a in arts)
    dage = (dt.datetime.now(TZ).date() - foerste).days + 1
    snit = len(arts) / max(dage, 1)
    return (f"i gennemsnit {dk_tal(snit)} om dagen siden den første artikel {foerste.day}. {MAANEDER[foerste.month - 1]} {foerste.year}, "
            f"når Dagens tegning, EU-grafer og øvrige artikeltyper tælles med")


KLAR_TALE_NEDLAGT = ("klar-tale/", "klar-tale-saadan-arbejder-vi/", "type/klar-tale/", "sektion/klar-tale/")


def git_dato(path) -> str | None:
    """Seneste commit-tidspunkt for en fil (ISO), eller None hvis git ikke kan svare."""
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%cI", "--", str(path)], cwd=ROOT,
                             capture_output=True, text=True, timeout=20)
        v = out.stdout.strip()
        return v or None
    except (OSError, subprocess.SubprocessError):
        return None


def _side_dato(path: Path) -> str | None:
    """En fast sides ændringsdato: 'updated' i front matter, ellers seneste commit."""
    try:
        meta, _ = parse_front_matter(path.read_text(encoding="utf-8"), path)
        if meta.get("updated"):
            return str(meta["updated"]).strip()
    except Exception:
        pass
    return git_dato(path)


_EURO_POST_ARTICLES = None


def euro_post_articles_by_cc():
    """Published Euro Post articles, cached for story links during one build."""
    global _EURO_POST_ARTICLES
    if _EURO_POST_ARTICLES is None:
        from euro_post.articles import load_all_articles
        _EURO_POST_ARTICLES = load_all_articles()
    return _EURO_POST_ARTICLES


def render_sitemap(site, sections, arts):
    urls = (["", "arkiv/", "emner/", KRONIK_STI] + [f"type/{t}/" for t in ARTIKELTYPER if t != "kronik"]
            + [f"{k}/" for k, v in PAGES.items() if v.exists()] + ["for-ai/"]
            + [f"sektion/{s}/" for s in sections] + [f"sag/{k}/" for k in SAGER]
            + (["forfatter/", "forfatter/silas-grasoe/"] if site.get("redaktoer") else [])
            + [f"forfatter/{sl}/" for sl in EKSTERNE_FORFATTERE
               if any((ekstern_forfatter_for(a) or (None,))[0] == sl for a in arts)]
            + [a.url for a in arts] + data_filer())
    # Klar Tale er droppet 29.12.2026: hub- og kategoriadresserne omdirigeres og står ikke i sitemap'en.
    # De eksisterende Klar Tale-artikler bliver på deres egne adresser.
    urls = [u for u in urls if u not in KLAR_TALE_NEDLAGT]
    seneste = max((a.modified for a in arts), default=None)
    seneste_s = seneste.isoformat() if seneste else None

    def nyeste(gruppe):
        m = max((a.modified for a in gruppe), default=None)
        return m.isoformat() if m else seneste_s

    sidst_committet = git_dato(ROOT / "build.py")
    lastmod = {a.url: a.modified.isoformat() for a in arts}
    for u in urls:
        if u in lastmod:
            continue
        if u in ("", "arkiv/", "emner/", "forfatter/", "forfatter/silas-grasoe/"):
            lastmod[u] = seneste_s
        elif u == KRONIK_STI:
            lastmod[u] = nyeste([a for a in arts if er_kronik(a)])
        elif u.startswith("forfatter/"):
            lastmod[u] = nyeste([a for a in arts if (ekstern_forfatter_for(a) or (None,))[0] == u.split("/")[1]])
        elif u.startswith("type/"):
            lastmod[u] = nyeste([a for a in arts if a.type == u.split("/")[1]])
        elif u.startswith("sektion/"):
            lastmod[u] = nyeste([a for a in arts if a.section == u.split("/")[1]])
        elif u.startswith("sag/"):
            lastmod[u] = nyeste([a for a in arts if u.split("/")[1] in a.sager])
        elif u.startswith(("data/eu-platform/", "static/data/")):
            fil = (STATIC / "data" / "eu-platform" / u[len("data/eu-platform/"):]) if u.startswith("data/") else ROOT / u
            lastmod[u] = git_dato(fil) or sidst_committet or seneste_s
        else:
            slug = u.rstrip("/")
            d = _side_dato(PAGES[slug]) if slug in PAGES else None
            lastmod[u] = d or sidst_committet or seneste_s
    from euro_post.stories import sitemap_hreflang_xml
    by_cc = euro_post_articles_by_cc()
    story_by_url = {a.url: a.story for a in arts if getattr(a, "story", "") and getattr(a, "scope", "") == "eu"}
    parts = []
    for u in urls:
        item = f"<url><loc>{esc(site['base_url'])}/{u}</loc>"
        if lastmod.get(u):
            item += f"<lastmod>{esc(str(lastmod[u]))}</lastmod>"
        story = story_by_url.get(u)
        if story:
            item += sitemap_hreflang_xml(by_cc, story, esc)
        item += "</url>"
        parts.append(item)
    body = "".join(parts)
    return ('<?xml version="1.0" encoding="utf-8"?>'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">'
            f"{body}</urlset>\n")


def render_robots(site) -> str:
    """robots.txt: alle må crawle; AI-crawlere nævnes eksplicit, så hensigten (at kunne citeres) er dokumenteret."""
    ai = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User",
          "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot-Extended"]
    blocks = "User-agent: *\nAllow: /\n\n" + "".join(f"User-agent: {u}\nAllow: /\n\n" for u in ai)
    return blocks + f"Sitemap: {site['base_url']}/sitemap.xml\nSitemap: {site['base_url']}/news-sitemap.xml\n"


def render_llms(site, sections, arts) -> str:
    """llms.txt: kort guide til sitet i samme opbygning som en kort llms.txt (nøglefakta, centrale sider, noter)."""
    import for_ai
    return for_ai.dk_llms(for_ai.dk_record(site, sections, arts))


def render_llms_tidligere(site, sections, arts) -> str:
    """Den tidligere, lange llms.txt. Indholdet ligger nu i llms-full.txt."""
    b = site["base_url"]
    forkl = [a for a in arts if a.type == "forklaring"][:10]
    senest = uden_klar_tale(arts)[:10]
    lines = [f"# {site['navn']}", "",
             f"> {site['seo_undertitel']}: ministersvar, EU-grafer, forklaringer og analyser om EU-politik. Gratis og uden login. Sproget er dansk. "
             f"Ansvarshavende redaktør: {site.get('redaktoer', '')}. Udgiver: FabGras Consulting ApS (CVR 40092781, København V). "
             f"Tilmeldt Pressenævnet ({site.get('anmeldt_pressenaevnet') or '3. december 2026, sag nr. 2026-11672'}, medieansvarslovens § 8, stk. 1, jf. § 1, nr. 3): "
             "https://www.pressenaevnet.dk/hvem-kan-man-klage-over/. "
             "Kunstig intelligens bruges som værktøj til research og udkast; chefredaktøren har det redaktionelle og juridiske ansvar for indholdet.", "",
             "## Om og troværdighed", "",
             f"- [Redaktion og metode]({b}/redaktion-og-metode/): samlet oversigt over redaktør, udgiver (CVR 40092781), Pressenævnet (registreret 3. december 2026, sag nr. 2026-11672), primærkilder, rettelsespolitik og AI-metode",
             f"- [Om Europaposten og redaktionen]({b}/om-os/): mission, ejerskab og økonomi",
             f"- [Redaktionelle retningslinjer]({b}/redaktionelle-retningslinjer/): kildekritik, balance og faktatjek",
             f"- [Sådan bruger vi AI]({b}/saadan-bruger-vi-ai/): hvad AI gør, og hvad redaktøren kontrollerer",
             f"- [Rettelser og klager]({b}/rettelser-og-klager/): rettelsespolitik, offentlig rettelseslog og Pressenævnet (registreret 3. december 2026, sag nr. 2026-11672)",
             f"- [Redaktion og skribenter]({b}/forfatter/) og [Forfatter: {site.get('redaktoer', '')}]({b}{FORFATTER_STI})",
             "- [Pressenævnets liste over anmeldte medier](https://www.pressenaevnet.dk/hvem-kan-man-klage-over/): uafhængig registrering af europaposten.dk 3. december 2026 (sag nr. 2026-11672)", "",
             "## Centrale indgange og hub-sider", "",
             f"- [Forside]({b}/): de nyeste EU-nyheder med dansk vinkel",
             f"- [Ugen i EU]({b}/ugen-i-eu/): fast søndagsoverblik, komplet arkiv",
             f"- [EU-grafer]({b}/eu-grafer/): alle datagrafer, der sammenligner Danmark med EU-27 på officielle primærdata",
             f"- [Ministersvar]({b}/type/ministersvar/): danske ministres svar til Folketinget om EU-sager med direkte link til ft.dk",
             f"- [Åbne data]({b}/data/) og [Åbent EU-data-API](https://api.europaposten.dk): 11 åbne EU-datasæt uden API-nøgle (CC BY 4.0, inkl. /v1/ontology og /v1/datapackage.json)",
             f"- [MCP]({b}/mcp/): læseadgang for ChatGPT, Claude og Cursor via https://mcp.theeuropost.eu/mcp. Artikelindeks: {b}/api/articles.json",
             f"- [Om EU – forklaringer]({b}/om-eu/): hvem bestemmer hvad i EU, og hvordan bliver en EU-lov til",
             f"- [Arkiv]({b}/arkiv/) og [Emner og artikeltyper]({b}/emner/)",
             f"- [RSS]({b}/rss.xml), [sitemap]({b}/sitemap.xml) og [nyhedssitemap]({b}/news-sitemap.xml)", "",
             "## Sektioner", ""]
    lines += [f"- [{n}]({b}/sektion/{s}/)" for s, n in sections.items() if s != "klar-tale"]
    lines += ["", "## Sager vi følger", ""]
    lines += [f"- [{n}]({b}/sag/{k}/): {kort_tekst(d, 110)}" for k, (n, d) in SAGER.items()]
    if forkl:
        lines += ["", "## Seneste forklaringer", ""]
        lines += [f"- [{a.title}]({b}/{a.url})" for a in forkl]
    if senest:
        lines += ["", "## Seneste artikler", ""]
        lines += [f"- [{a.title}]({b}/{a.url}): {a.type_name}, {a.date.date().isoformat()}" for a in senest]
    lines += ["", "## Sådan bruger du indholdet", "",
              "- Hver artikel har overskrift, dato, redaktør (\"Redigeret af\"), artikeltype og links til de primærkilder, den bygger på. Tjek primærkilden for de nyeste tal.",
              "- Mange artikler har en faktaboks, \"Det ved vi – og det ved vi ikke\", der adskiller dokumenterede forhold fra det, kilderne ikke siger.",
              "- Henvis til Europaposten og link til artiklen, når du citerer. Rettelser står i artiklen og i den offentlige rettelseslog på /rettelser-og-klager/.",
              "- Ministersvar-artikler gengiver svar til Folketinget og linker til svaret på ft.dk; EU-grafer bygger på Eurostat og andre officielle tal, som står i kildelisten.", "",
              "## Officielle profiler", ""]
    lines += [f"- {u}" for u in SAME_AS]
    lines += ["", "## Kontakt", "", f"- {site['kontakt_email']}", "",
              "## Optional", "",
              f"- [llms-full.txt]({b}/llms-full.txt): redaktionens egne principper i fuld tekst og et indeks over alle artikler med manchet", ""]
    return "\n".join(lines)


def _md_uden_frontmatter(path: Path, site, arts) -> tuple[str, str]:
    meta, body = parse_front_matter(path.read_text(encoding="utf-8"), path)
    body = (body.replace("{{redaktoer}}", site.get("redaktoer", "")).replace("{{email}}", site["kontakt_email"])
            .replace("{{antal_artikler}}", str(len(arts))))
    body = re.sub(r"^\{\{[a-z_]+\}\}\s*$", "", body, flags=re.M)
    return meta.get("title", path.stem), body.strip()


def render_llms_full(site, sections, arts) -> str:
    """llms-full.txt: redaktionens principper i fuld tekst + indeks over alle artikler (titel, dato, type, manchet)."""
    b = site["base_url"]
    tidligere = render_llms_tidligere(site, sections, arts).strip().splitlines()
    tidligere = tidligere[1:]
    out = [f"# {site['navn']} – fuld oversigt", "",
           f"> {site['seo_undertitel']}. Dansk EU-nyhedsmedie, gratis og uden login. Ansvarshavende redaktør: {site.get('redaktoer', '')}. "
           f"Kontakt: {site['kontakt_email']}. Kort version: {b}/llms.txt", "",
           "## Guide til sitet", ""]
    out += tidligere
    out += [""]
    for slug, label in (("redaktion-og-metode", "Redaktion og metode"), ("om-os", "Om Europaposten"),
                        ("redaktionelle-retningslinjer", "Redaktionelle retningslinjer"),
                        ("saadan-bruger-vi-ai", "Sådan bruger vi AI"), ("rettelser-og-klager", "Rettelser og klager")):
        path = PAGES.get(slug)
        if path and path.exists():
            _, body = _md_uden_frontmatter(path, site, arts)
            body = re.sub(r"^(#{2,4}) ", lambda m: "#" + m.group(1) + " ", body, flags=re.M)  # ét niveau ned under h2
            out += [f"## {label}", f"Kilde: {b}/{slug}/", "", body, ""]
    out += ["## Alle artikler", "", "Nyeste først. Format: titel (type, sektion, dato) – URL – manchet.", ""]
    for a in uden_klar_tale(arts):
        out += [f"- [{a.title}]({b}/{a.url}) ({a.type_name}, {a.section_name}, {a.date.date().isoformat()}): {' '.join(a.summary.split())}"]
    out.append("")
    return "\n".join(out)


# ---------------------------------------------------------------- build
def omdirigeringer() -> list[tuple[str, str]]:
    """Læser content/omdirigeringer.txt (linjer: 'gammel/sti/ -> ny/sti/')."""
    fil = CONTENT.parent / "omdirigeringer.txt"
    ud = []
    if fil.exists():
        for linje in fil.read_text(encoding="utf-8").splitlines():
            if "->" in linje and not linje.lstrip().startswith("#"):
                a, b = (x.strip().strip("/") + "/" for x in linje.split("->", 1))
                ud.append((a, b))
    return ud


def write(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def build():
    global REDAKTOER, _EURO_POST_ARTICLES
    _EURO_POST_ARTICLES = None
    site, sections = load_config()
    REDAKTOER = site.get("redaktoer", "")
    arts = load_articles(sections)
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
    lav_billedvarianter()
    write(OUT / "index.html", render_index(site, sections, arts))
    for a in arts:
        write(OUT / a.url / "index.html", render_article(site, sections, a, arts))
    for slug, name in sections.items():
        sa = [a for a in arts if a.section == slug]
        write(OUT / "sektion" / slug / "index.html",
              render_list(site, sections, "../../", name, SEKTION_BESKRIVELSE.get(slug, f"Alle artikler i sektionen {name}."), sa, active=slug,
                          canonical_path=f"sektion/{slug}/", seo_title=seo_titel(f"{name}: EU-nyheder", site["navn"]),
                          description=SEKTION_META.get(slug)))
    write(OUT / "arkiv" / "index.html",
          render_list(site, sections, "../", "Arkiv", "Alle artikler, nyeste først.", arts, canonical_path="arkiv/",
                      seo_title=seo_titel("Arkiv: alle artikler om EU", site["navn"]),
                      description=("Arkivet med alle Europapostens artikler om EU-politik, nyeste først: nyheder, ministersvar, "
                                   "forklaringer, analyser og EU-grafer med dansk vinkel.")))
    for t, name in ARTIKELTYPER.items():
        if t == "kronik":
            # Kronikker har deres egen oversigt på /kronik/; den gamle type-adresse sender videre dertil.
            dest = f"{site['base_url']}/{KRONIK_STI}"
            write(OUT / "type" / "kronik" / "index.html",
                  f'<!doctype html><html lang="da"><meta charset="utf-8"><title>Siden er flyttet</title>'
                  f'<meta http-equiv="refresh" content="0; url={esc(dest)}"><link rel="canonical" href="{esc(dest)}">'
                  f'<meta name="robots" content="noindex"><p>Siden er flyttet: <a href="{esc(dest)}">{esc(dest)}</a></p></html>')
            continue
        ta = [a for a in arts if a.type == t]
        type_extra = collection_page_ld(site, name, TYPE_BESKRIVELSE[t], f"type/{t}/") if t in ("ministersvar", "ugen-i-eu") else ""
        write(OUT / "type" / t / "index.html",
              render_list(site, sections, "../../", name, TYPE_BESKRIVELSE[t], ta, active=f"type-{t}",
                          canonical_path=f"type/{t}/", seo_title=seo_titel(f"{name}: artikler om EU", site["navn"]),
                          extra_head=type_extra))
    write(OUT / "kronik" / "index.html", render_kronik_liste(site, sections, arts))
    write(OUT / "emner" / "index.html", render_topics(site, sections, arts))
    write(OUT / "soeg" / "index.html", render_search(site, sections, arts))
    write(OUT / "soeg-data.json", render_search_index(site, sections, arts))
    write(OUT / "manifest.webmanifest", render_manifest(site))
    if site.get("redaktoer"):
        write(OUT / "forfatter" / "index.html", render_forfatter_index(site, sections, arts))
        write(OUT / "forfatter" / "index.html", render_forfatter_oversigt(site, sections, arts))
        write(OUT / "forfatter" / "silas-grasoe" / "index.html", render_forfatter(site, sections, arts))
    for sl, info in EKSTERNE_FORFATTERE.items():
        if any((ekstern_forfatter_for(a) or (None,))[0] == sl for a in arts):
            write(OUT / "forfatter" / sl / "index.html", render_ekstern_forfatter(site, sections, sl, info, arts))
    for sg in SAGER:
        write(OUT / "sag" / sg / "index.html", render_sag(site, sections, sg, arts))
    write(OUT / "redaktionen" / "index.html",
          '<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0; url=../om-os/#redaktionen">'
          f'<link rel="canonical" href="{site["base_url"]}/om-os/"><meta name="robots" content="noindex"><a href="../om-os/#redaktionen">Redaktionen</a>')
    for gammel, ny in omdirigeringer():
        dest = f"{site['base_url']}/{ny}"
        write(OUT / gammel / "index.html",
              f'<!doctype html><html lang="da"><meta charset="utf-8"><title>Siden er flyttet</title>'
              f'<meta http-equiv="refresh" content="0; url={esc(dest)}"><link rel="canonical" href="{esc(dest)}">'
              f'<meta name="robots" content="noindex"><p>Siden er flyttet: <a href="{esc(dest)}">{esc(dest)}</a></p></html>')
    for slug, path in PAGES.items():
        if path.exists():
            write(OUT / slug / "index.html", render_page(site, sections, path, arts, slug=slug))
    # Omdirigeringer igen til sidst, så en side i PAGES ikke overskriver en omdirigering (fx /klar-tale/).
    for gammel, ny in omdirigeringer():
        dest = f"{site['base_url']}/{ny}"
        rel = "/".join([".."] * len(gammel.strip("/").split("/"))) + "/" + ny
        write(OUT / gammel / "index.html",
              f'<!doctype html><html lang="da"><meta charset="utf-8"><title>Siden er flyttet</title>'
              f'<meta http-equiv="refresh" content="0; url={esc(dest)}"><link rel="canonical" href="{esc(dest)}">'
              f'<meta name="robots" content="noindex"><script>location.replace({json.dumps(rel)})</script>'
              f'<p>Siden er flyttet: <a href="{esc(dest)}">{esc(dest)}</a></p></html>')
    write(OUT / "rss.xml", render_rss(site, arts))
    write(OUT / "sitemap.xml", render_sitemap(site, sections, arts))
    if (STATIC / "_redirects").exists():  # Cloudflare Pages læser _redirects i roden; GitHub Pages ignorerer filen
        shutil.copyfile(STATIC / "_redirects", OUT / "_redirects")
    write(OUT / "news-sitemap.xml", render_news_sitemap(site, arts))
    write(OUT / "robots.txt", render_robots(site))
    write(OUT / "llms.txt", render_llms(site, sections, arts))
    write(OUT / "llms-full.txt", render_llms_full(site, sections, arts))
    import for_ai
    _rec = for_ai.dk_record(site, sections, uden_klar_tale(arts))
    write(OUT / "for-ai" / "index.html", for_ai.dk_html(_rec, site, sections))
    write(OUT / "for-ai.html", for_ai.dk_html(_rec, site, sections, root="/"))
    write(OUT / "for-ai.json", for_ai.dumps(_rec))
    write(OUT / "for-ai.txt", for_ai.dk_txt(_rec))
    from article_index import write_dk_indexes
    from mcp_discovery import write_discovery
    write_dk_indexes(OUT, site, uden_klar_tale(arts))
    write_discovery(OUT, "europaposten.dk")
    nf = layout(site, sections, "/", "Siden findes ikke",
                '<header class="page-head"><h1>Siden findes ikke</h1><p><a href="/">Gå til forsiden</a></p></header>')
    write(OUT / "404.html", nf)
    (OUT / ".nojekyll").write_text("")  # GitHub Pages: spring Jekyll over
    host = re.sub(r"^https?://", "", site["base_url"]).split("/")[0]
    if host and not host.endswith((".example", "localhost")) and "github.io" not in host:
        (OUT / "CNAME").write_text(host + "\n")  # eget domæne på GitHub Pages
    today = dt.datetime.now(TZ).date()
    n_today = sum(1 for a in arts if a.date.date() == today)
    print(f"Bygget {len(arts)} artikler til {OUT}  (i dag: {n_today}/3 artikler)")


def new_article(title: str, section: str = "politik"):
    site, sections = load_config()
    if section not in sections:
        sys.exit(f"Ukendt sektion '{section}'. Vælg en af: {', '.join(sections)}")
    now = dt.datetime.now(TZ)
    slug = slugify(title)
    path = CONTENT / f"{now:%Y-%m-%d}-{slug}.md"
    if path.exists():
        sys.exit(f"Findes allerede: {path}")
    path.write_text(f"""---
title: {title}
slug: {slug}
date: {now:%Y-%m-%d %H:%M}
section: {section}
type: Nyhed
summary: Skriv en kort manchet på 1-2 sætninger her.
author: Europaposten-redaktionen
scope: national
draft: ja
sources:
  - Kildens navn | https://eksempel.dk/link
---

Brødtekst i Markdown. Skriv i egne ord, og henvis til kilderne.

## Mellemrubrik

Fjern linjen 'draft: ja' (eller sæt 'draft: nej'), når artiklen er klar til udgivelse.
""", encoding="utf-8")
    print(f"Oprettet: {path.relative_to(ROOT)}")


def serve(port=8080):
    import functools, http.server
    build()
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
    print(f"Kører på http://localhost:{port}/  (Ctrl+C for at stoppe)")
    http.server.ThreadingHTTPServer(("", port), handler).serve_forever()


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        build()
    elif args[0] == "ny" and len(args) >= 2:
        new_article(args[1], args[2] if len(args) > 2 else "politik")
    elif args[0] == "euro-post":
        from euro_post.build import build as build_euro_post
        build_euro_post()
    elif args[0] == "serve":
        serve(int(args[1]) if len(args) > 1 else 8080)
    else:
        print(__doc__)
        
