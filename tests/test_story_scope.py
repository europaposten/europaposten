"""Story-id, scope, generator, hreflang og brand."""
import json
import re
import tempfile
import unittest
from pathlib import Path

import build
from euro_post.articles import load_all_articles
from euro_post.build import OUT, build as build_euro_post
from euro_post.editions import EDITIONS
from euro_post.stories import parse_scope, parse_story, story_versions
import importlib.util

ROOT = Path(__file__).resolve().parent.parent
FOOD = "food-waste-2024"
_spec = importlib.util.spec_from_file_location("generate_story", ROOT / "scripts" / "generate_story.py")
generate_story = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(generate_story)
generate = generate_story.generate
load_spec = generate_story.load_spec


class ScopeParseTests(unittest.TestCase):
    def test_ugyldig_scope_fejler(self):
        with self.assertRaises(ValueError):
            parse_scope({"scope": "europe"}, Path("x.md"), build.parse_dato("2026-12-09"), "")

    def test_gammel_artikel_uden_scope_bliver_national(self):
        self.assertEqual(parse_scope({}, Path("x.md"), build.parse_dato("2026-12-09"), ""), "national")

    def test_gammel_artikel_med_story_bliver_eu(self):
        self.assertEqual(parse_scope({}, Path("x.md"), build.parse_dato("2026-12-09"), "food-waste-2024"), "eu")

    def test_ny_artikel_kraever_scope(self):
        with self.assertRaises(ValueError):
            parse_scope({}, Path("x.md"), build.parse_dato("2026-12-31"), "")

    def test_story_skal_vaere_slug(self):
        with self.assertRaises(ValueError):
            parse_story({"story": "Food Waste"}, Path("x.md"))

    def test_article_afviser_ny_uden_scope(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "ny.md"
            p.write_text(
                "---\ntitle: Ny\ndate: 2026-12-31 08:00\nsection: politik\n"
                "summary: Manchet.\n---\n\nTekst.\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                build.Article(p, {"politik": "Politik"})


class GeneratorTests(unittest.TestCase):
    def test_spec_har_27_lande(self):
        spec = load_spec(ROOT / "tests" / "fixtures" / "story-numbers.json")
        self.assertEqual(spec["story"], "test-eu-tal")
        self.assertEqual(len([k for k in spec["numbers"] if k != "EU27_2020"]), 27)

    def test_dry_run_skriver_ikke(self):
        spec = load_spec(ROOT / "tests" / "fixtures" / "story-numbers.json")
        before = list((ROOT / "content" / "euro-post" / "de" / "artikler").glob("*test-eu-tal*"))
        generate(spec, spec["numbers"], day="2026-12-31", dry_run=True, force=False)
        after = list((ROOT / "content" / "euro-post" / "de" / "artikler").glob("*test-eu-tal*"))
        self.assertEqual(before, after)
        self.assertFalse((ROOT / "content" / "artikler" / "2026-12-31-dk-test-eu-tal.md").exists())


class StoryBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build.build()
        build_euro_post()
        cls.by_cc = load_all_articles()

    def test_madspild_er_en_story_i_27_udgaver(self):
        versions = story_versions(self.by_cc, FOOD)
        self.assertEqual(len(versions), 27)
        self.assertEqual({ed["cc"] for ed, _ in versions}, {e["cc"] for e in EDITIONS})

    def test_tysk_artikel_har_hreflang_uden_synlige_krydslinks(self):
        html = (OUT / "de" / "artikler" / "deutschland-lebensmittelverschwendung-131-kg" / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("In anderen Ländern lesen", html)
        self.assertNotIn('class="other-countries"', html)
        self.assertIn("Europaposten", html)
        self.assertIn('hreflang="de-DE"', html)
        self.assertIn('hreflang="da-DK"', html)
        self.assertIn("https://europaposten.dk/artikler/danmark-madspild-261-kilo-naestmest-eu/", html)
        self.assertIn('hreflang="fr-FR"', html)
        self.assertNotIn("https://theeuropost.eu/dk/artikler/danmark-madspild-261-kilo-naestmest-eu/", html)

    def test_dansk_artikel_paa_europaposten_har_hreflang_uden_synlige_krydslinks(self):
        html = (ROOT / "public" / "artikler" / "danmark-madspild-261-kilo-naestmest-eu" / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("Læs i andre lande", html)
        self.assertNotIn('class="other-countries"', html)
        self.assertIn("https://theeuropost.eu/de/artikler/deutschland-lebensmittelverschwendung-131-kg/", html)
        self.assertIn('hreflang="de-DE"', html)
        self.assertIn('rel="canonical" href="https://europaposten.dk/artikler/danmark-madspild-261-kilo-naestmest-eu/"', html)
        self.assertIn("Del af The Euro Post", html)
        self.assertIn('"parentOrganization"', html)
        self.assertIn("The Euro Post", html)

    def test_national_dansk_artikel_har_ikke_andre_lande(self):
        arts = [a for a in self.by_cc["dk"] if a.scope == "national" and a.type != "kronik"]
        self.assertTrue(arts)
        sample = arts[0]
        html = (ROOT / "public" / sample.url / "index.html").read_text(encoding="utf-8")
        self.assertTrue(html)
        self.assertNotIn("Læs i andre lande", html)

    def test_ingen_udgave_viser_synlige_krydslinks(self):
        for edition, article in story_versions(self.by_cc, FOOD):
            cc = edition["cc"]
            path = OUT / cc / article.url / "index.html"
            html = path.read_text(encoding="utf-8")
            self.assertNotIn('class="other-countries"', html, cc)
            links = re.findall(r'<link [^>]*hreflang="[^"]+"[^>]*>', html)
            self.assertTrue(links, cc)
            self.assertIn('rel="canonical"', html, cc)

    def test_sitemap_har_hreflang_for_story(self):
        sm = (OUT / "de" / "sitemap.xml").read_text(encoding="utf-8")
        self.assertIn('xmlns:xhtml="http://www.w3.org/1999/xhtml"', sm)
        self.assertIn('hreflang="de-DE"', sm)
        self.assertIn("https://europaposten.dk/artikler/danmark-madspild-261-kilo-naestmest-eu/", sm)
        dk_sm = (ROOT / "public" / "sitemap.xml").read_text(encoding="utf-8")
        self.assertIn('xmlns:xhtml="http://www.w3.org/1999/xhtml"', dk_sm)
        self.assertIn('hreflang="de-DE"', dk_sm)

    def test_alle_dk_html_sider_har_canonical_til_europaposten(self):
        pages = list((OUT / "dk").rglob("index.html"))
        self.assertGreater(len(pages), 10)
        for path in pages:
            html = path.read_text(encoding="utf-8")
            canon = re.search(r'<link rel="canonical" href="([^"]+)"', html)
            self.assertIsNotNone(canon, str(path))
            self.assertTrue(canon.group(1).startswith("https://europaposten.dk/"), str(path))

    def test_org_ld_paa_europaposten_har_parent(self):
        site, _ = build.load_config()
        ld = build.org_ld(site)
        self.assertEqual(ld["parentOrganization"]["name"], "The Euro Post")
        self.assertEqual(ld["parentOrganization"]["url"], "https://theeuropost.eu/")


if __name__ == "__main__":
    unittest.main()
