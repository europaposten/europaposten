"""Fælles historiefil + overlay pr. udgave i The Euro Post.

Dækker fletning/arv, hreflang på tværs af udgaver, SVG-skabelon med tekster pr. sprog,
kravet om national vinkel i hvert overlay, kladdescriptet og at det gamle format med
én selvstændig artikel stadig bygger.
"""
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from euro_post import story_files  # noqa: E402
from euro_post.articles import load_all_articles  # noqa: E402
from euro_post.build import OUT, build  # noqa: E402

EURO = ROOT / "content" / "euro-post"
SID = "test-faelles-historie"
STORY_DIR = EURO / "stories" / SID
PHOTO = "fyrvaerkeri-stockfoto.jpg"

LOCAL = {
    "de": ("Berlin", "Deutschland", "Bundesländer", "Innenministerium"),
    "fr": ("Paris", "France", "préfectures", "communes"),
    "pl": ("Warszawa", "Polska", "województwa", "policja"),
}


def local_body(cc: str) -> str:
    city, country, a, b = LOCAL[cc]
    return (
        f"**{city}.** In {country} gelten eigene Regeln für dieses Thema, und die Behörden vor Ort "
        f"entscheiden über viele Einzelheiten. Die {a} und die {b} haben im vergangenen Jahr neue "
        f"Vorgaben beschlossen, die sich deutlich vom EU-Rahmen unterscheiden und für Bürgerinnen "
        f"und Bürger konkrete Folgen haben. Die Debatte im Parlament dreht sich um Kosten, Sicherheit "
        f"und die Frage, wer die Einhaltung kontrolliert. Fachleute aus {country} fordern klarere "
        f"Zuständigkeiten zwischen {a} und {b}, damit die Regeln im Alltag verständlich bleiben.\n\n"
        f"**Quellen:** [EU](https://commission.europa.eu/) · [Lokal](https://example.org/{cc})\n"
    )


def overlay(cc: str, body: str | None = None, sources: bool = True, draft: str = "nej", extra: str = "") -> str:
    src = f"sources:\n  - Lokal kilde {cc} | https://example.org/{cc}\n" if sources else ""
    return (
        "---\n"
        f"story: {SID}\n"
        f"title: \"Lokal rubrik {cc}\"\n"
        f"summary: \"Lokal indledning for {cc} med national vinkel.\"\n"
        f"slug: {SID}-{cc}\n"
        f"draft: {draft}\n"
        f"{extra}"
        f"{src}"
        "---\n\n"
        + (local_body(cc) if body is None else body)
    )


STORY = f"""---
story: {SID}
date: 2026-12-30
section: politik
type: Nyhed
scope: eu
draft: nej
illustration: {PHOTO}
illustration_credit: "Foto: Test"
illustration_caption.de: "Bildunterschrift auf Deutsch"
illustration_caption.fr: "Légende en français"
editions: de, fr, pl
sources.de:
  - EU-Quelle | https://commission.europa.eu/
sources.fr:
  - Source UE | https://commission.europa.eu/
---
"""


class StoryFileTests(unittest.TestCase):
    def setUp(self):
        self.created: list[Path] = []
        STORY_DIR.mkdir(parents=True, exist_ok=True)
        self.write(STORY_DIR / "story.md", STORY)
        for cc in LOCAL:
            self.write(EURO / cc / "artikler" / f"2099-01-01-{SID}-{cc}.md", overlay(cc))

    def tearDown(self):
        for p in self.created:
            if p.exists():
                p.unlink()
        if STORY_DIR.exists():
            shutil.rmtree(STORY_DIR)
        story_files.load_stories(refresh=True)

    def write(self, path: Path, text: str):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        self.created.append(path)

    def articles(self):
        by_cc = load_all_articles()
        return {cc: a for cc, arts in by_cc.items() for a in arts if a.story == SID}

    def test_overlay_arver_fra_historiefilen(self):
        arts = self.articles()
        self.assertEqual(set(arts), {"de", "fr", "pl"})
        de = arts["de"]
        self.assertEqual(de.illustration, PHOTO)
        self.assertEqual(de.illustration_credit, "Foto: Test")
        self.assertEqual(de.illustration_caption, "Bildunterschrift auf Deutsch")
        self.assertEqual(arts["fr"].illustration_caption, "Légende en français")
        self.assertEqual(de.section, "politik")
        self.assertEqual(de.scope, "eu")
        self.assertEqual(de.date.date().isoformat(), "2026-12-30")
        self.assertEqual(de.lang, "de")
        self.assertEqual(de.country, "DE")
        self.assertEqual([u for _t, u in de.sources], ["https://commission.europa.eu/", "https://example.org/de"])
        self.assertEqual(de.sources[0][0], "EU-Quelle")
        self.assertEqual(arts["fr"].sources[0][0], "Source UE")
        # pl har ingen oversat kildeliste og ingen fælles sources: kun den lokale kilde.
        self.assertEqual([u for _t, u in arts["pl"].sources], ["https://example.org/pl"])
        self.assertEqual(de.title, "Lokal rubrik de")

    def test_overlay_kan_overskrive_arvede_felter(self):
        self.write(EURO / "de" / "artikler" / f"2099-01-01-{SID}-de.md",
                   overlay("de", extra="illustration_caption: \"Egen billedtekst\"\nsection: oekonomi\n"))
        de = self.articles()["de"]
        self.assertEqual(de.illustration_caption, "Egen billedtekst")
        self.assertEqual(de.section, "oekonomi")

    def test_hreflang_paa_tvaers_af_udgaver(self):
        build()
        html = (OUT / "de" / "artikler" / f"{SID}-de" / "index.html").read_text(encoding="utf-8")
        for h in ('hreflang="de-DE"', 'hreflang="fr-FR"', 'hreflang="pl-PL"'):
            self.assertIn(h, html)
        self.assertIn(f"https://theeuropost.eu/fr/artikler/{SID}-fr/", html)
        self.assertIn(PHOTO, html)
        index = (OUT / "fr" / "articles.json").read_text(encoding="utf-8")
        self.assertIn(f"{SID}-fr", index)
        self.assertIn(SID, index)

    def test_svg_skabelon_lokaliseres_pr_sprog(self):
        (STORY_DIR / "graf.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg"><text>{{label.title}}</text><text>{{note}}</text></svg>\n',
            encoding="utf-8")
        story = (STORY_DIR / "story.md").read_text(encoding="utf-8").replace(
            "editions: de, fr, pl\n",
            "editions: de, fr, pl\nillustration_template: graf.svg\n"
            "svg.en.label.title: \"English title\"\nsvg.en.note: \"A & B\"\n"
            "svg.de.label.title: \"Deutscher Titel\"\n"
            "svg.fr.label.title: \"Titre français\"\n",
        )
        self.write(STORY_DIR / "story.md", story)
        build()
        de = (OUT / "billeder" / "stories" / SID / "de.svg").read_text(encoding="utf-8")
        fr = (OUT / "billeder" / "stories" / SID / "fr.svg").read_text(encoding="utf-8")
        pl = (OUT / "billeder" / "stories" / SID / "pl.svg").read_text(encoding="utf-8")
        self.assertIn("Deutscher Titel", de)
        self.assertIn("Titre français", fr)
        self.assertIn("English title", pl)  # fallback til engelsk
        self.assertIn("A &amp; B", de)
        html = (OUT / "de" / "artikler" / f"{SID}-de" / "index.html").read_text(encoding="utf-8")
        self.assertIn(f"/billeder/stories/{SID}/de.svg", html)

    def test_svg_skabelon_mangler_tekst_fejler(self):
        (STORY_DIR / "graf.svg").write_text("<svg><text>{{ukendt}}</text></svg>\n", encoding="utf-8")
        story = (STORY_DIR / "story.md").read_text(encoding="utf-8").replace(
            "editions: de, fr, pl\n", "editions: de, fr, pl\nillustration_template: graf.svg\n")
        self.write(STORY_DIR / "story.md", story)
        with self.assertRaisesRegex(ValueError, "mangler tekst"):
            load_all_articles()

    def test_tomt_overlay_falder_ikke_tilbage_paa_faelles_tekst(self):
        self.write(STORY_DIR / "story.md", STORY + "\nShared English body about the EU rules.\n")
        self.write(EURO / "de" / "artikler" / f"2099-01-01-{SID}-de.md", overlay("de", body=""))
        with self.assertRaisesRegex(ValueError, "ingen egen tekst"):
            load_all_articles()

    def test_overlay_uden_lokal_kilde_fejler(self):
        self.write(EURO / "fr" / "artikler" / f"2099-01-01-{SID}-fr.md", overlay("fr", sources=False))
        with self.assertRaisesRegex(ValueError, "ingen lokal kilde"):
            load_all_articles()

    def test_overlay_med_for_kort_lokal_vinkel_fejler(self):
        self.write(EURO / "fr" / "artikler" / f"2099-01-01-{SID}-fr.md", overlay("fr", body="**Paris.** Court.\n"))
        with self.assertRaisesRegex(ValueError, "for kort"):
            load_all_articles()

    def test_faelles_tekst_med_nye_tal_afvises(self):
        shared = ("The EU imported 407 million euros of goods in 2024, and 60 products were reported. "
                  "Member states may adopt stricter national rules under the directive, and the Commission "
                  "published an evaluation in 2025 that compares enforcement across the Union and finds "
                  "large differences between countries in checks, penalties and market surveillance. ") * 2
        self.write(STORY_DIR / "story.md", STORY + "\n" + shared + "\n")
        copied = shared.replace("407", "512").replace("60", "71").replace("2024", "2025")
        self.write(EURO / "pl" / "artikler" / f"2099-01-01-{SID}-pl.md", overlay("pl", body=copied))
        with self.assertRaisesRegex(ValueError, "ligner den fælles tekst"):
            load_all_articles()

    def test_kladde_maa_mangle_lokal_vinkel(self):
        self.write(EURO / "pl" / "artikler" / f"2099-01-01-{SID}-pl.md",
                   overlay("pl", body="TODO\n", sources=False, draft="ja"))
        arts = self.articles()
        self.assertNotIn("pl", arts)  # kladder udgives ikke

    def test_overlay_i_udgave_uden_for_editions_fejler(self):
        story = (STORY_DIR / "story.md").read_text(encoding="utf-8").replace("editions: de, fr, pl", "editions: de, fr")
        self.write(STORY_DIR / "story.md", story)
        with self.assertRaisesRegex(ValueError, "gælder ikke for udgaven pl"):
            load_all_articles()

    def test_gammelt_format_bygger_stadig(self):
        # En selvstændig artikel uden historiefil, også med story:, læses som hidtil.
        path = EURO / "nl" / "artikler" / "2099-01-01-test-enkelt-artikel.md"
        self.write(path,
                   "---\n"
                   "title: \"Enkele testartikel\"\n"
                   "slug: test-enkelt-artikel\n"
                   "date: 2026-12-30\n"
                   "section: politik\n"
                   "summary: \"Een testartikel voor Nederland.\"\n"
                   "lang: nl\ncountry: NL\nedition: euro-post\n"
                   "scope: national\ndraft: nej\n"
                   "sources:\n  - Bron | https://example.org/nl\n"
                   "---\n\nTekst.\n")
        build()
        html = OUT / "nl" / "artikler" / "test-enkelt-artikel" / "index.html"
        self.assertTrue(html.is_file())

    def test_kladdescript_laver_historiefil_og_overlays(self):
        sid = "test-kladde-script"
        try:
            subprocess.run([sys.executable, str(ROOT / "scripts" / "ny_historie.py"), sid,
                            "--editions", "all", "--date", "2099-01-01"], check=True, capture_output=True)
            story = EURO / "stories" / sid / "story.md"
            self.assertTrue(story.is_file())
            overlays = list(EURO.glob(f"*/artikler/2099-01-01-{sid}-*.md"))
            self.assertEqual(len(overlays), 26)  # Danmark skrives i content/artikler/
            self.assertTrue((EURO / "stories" / sid / "dk.md").is_file())
            text = overlays[0].read_text(encoding="utf-8")
            self.assertIn("## Lokal vinkel", text)
            self.assertIn("draft: ja", text)
            self.assertIn(f"story: {sid}", text)
            load_all_articles()  # kladder vælter ikke bygningen
        finally:
            for p in EURO.glob(f"*/artikler/2099-01-01-{sid}-*.md"):
                p.unlink()
            shutil.rmtree(EURO / "stories" / sid, ignore_errors=True)
            story_files.load_stories(refresh=True)


if __name__ == "__main__":
    unittest.main()
