"""Tests for troværdighedssider, Pressenævnet, hub-sider, forfatterstruktur og llms.txt."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import build


def _site_and_sections():
    return build.load_config()


class TestTrovardighed(unittest.TestCase):
    def test_footer_har_pressenaevnet_og_redaktion_og_metode(self):
        site, sections = _site_and_sections()
        html = build.layout(site, sections, "", "Test", "<p>Hej</p>")
        self.assertIn("Tilmeldt Pressenævnet", html)
        self.assertIn("2026-11672", html)
        self.assertIn("https://www.pressenaevnet.dk/hvem-kan-man-klage-over/", html)
        self.assertIn("redaktion-og-metode/", html)
        self.assertIn("Del af The Euro Post", html)
        self.assertIn("https://theeuropost.eu/", html)

    def test_org_ld_har_udgiver_og_politikker(self):
        site, _ = _site_and_sections()
        ld = build.org_ld(site)
        self.assertEqual(ld["@type"], "NewsMediaOrganization")
        self.assertEqual(ld["legalName"], "FabGras Consulting ApS")
        self.assertEqual(ld["taxID"], "DK40092781")
        self.assertIn("publishingPrinciples", ld)
        self.assertIn("ethicsPolicy", ld)
        self.assertIn("correctionsPolicy", ld)
        self.assertEqual(ld["memberOf"]["name"], "Pressenævnet")
        self.assertEqual(ld["parentOrganization"]["name"], "The Euro Post")
        self.assertEqual(ld["parentOrganization"]["@id"], "https://theeuropost.eu/#org")

    def test_hub_sider_og_schema(self):
        site, sections = _site_and_sections()
        arts = build.load_articles(sections)
        for slug, expected_type in (
            ("redaktion-og-metode", "NewsMediaOrganization"),
            ("ugen-i-eu", "CollectionPage"),
            ("eu-grafer", "Dataset"),
        ):
            html = build.render_page(site, sections, build.PAGES[slug], arts, slug=slug)
            self.assertIn(expected_type, html, f"{slug} mangler {expected_type} JSON-LD")

    def test_ministersvar_har_collection_page_schema(self):
        site, sections = _site_and_sections()
        extra = build.collection_page_ld(site, "Ministersvar", build.TYPE_BESKRIVELSE["ministersvar"], "type/ministersvar/")
        html = build.render_list(site, sections, "../../", "Ministersvar", build.TYPE_BESKRIVELSE["ministersvar"], [],
                                 canonical_path="type/ministersvar/", extra_head=extra)
        self.assertIn('"@type": "CollectionPage"', html)
        self.assertIn("ft.dk", html)

    def test_llms_txt_har_pressenaevnet_hubs_og_api(self):
        site, sections = _site_and_sections()
        arts = build.load_articles(sections)
        txt = build.render_llms(site, sections, arts)
        for needle in (
            "2026-11672",
            "https://www.pressenaevnet.dk/hvem-kan-man-klage-over/",
            "/redaktion-og-metode/",
            "/for-ai/",
            "/eu-grafer/",
            "/type/ministersvar/",
            "https://api.europaposten.dk",
            "FabGras Consulting ApS",
        ):
            self.assertIn(needle, txt)
        # Ugen i EU står i den fulde guide, som nu ligger i llms-full.txt.
        self.assertIn("/ugen-i-eu/", build.render_llms_full(site, sections, arts))

    def test_ekstern_forfatter_byline_og_person_schema(self):
        site, sections = _site_and_sections()
        prev_red = build.REDAKTOER
        build.REDAKTOER = site["redaktoer"]
        build.EKSTERNE_FORFATTERE["test-skribent"] = {
            "navn": "Anders Test",
            "titel": "Gæsteskribent",
            "bio": "EU-forsker.",
        }
        try:
            with TemporaryDirectory() as tmp:
                p = Path(tmp) / "2026-12-29-gaest.md"
                p.write_text(
                    "---\n"
                    "title: Gæsteindlæg om EU\n"
                    "date: 2026-12-29 10:00\n"
                    "section: politik\n"
                    "author: Anders Test\n"
                    "summary: Kort manchet.\n"
                    "---\n\nBrødtekst.\n",
                    encoding="utf-8",
                )
                a = build.Article(p, sections)
                html = build.render_article(site, sections, a, [a])
                self.assertIn('Af <a href="../../forfatter/test-skribent/">Anders Test</a>', html)
                self.assertIn("Redigeret af", html)
                self.assertIn('"name": "Anders Test"', html)
        finally:
            build.EKSTERNE_FORFATTERE.pop("test-skribent", None)
            build.REDAKTOER = prev_red


if __name__ == "__main__":
    unittest.main()
