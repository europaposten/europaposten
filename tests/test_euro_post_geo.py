"""GEO actions for all 27 Euro Post editions on theeuropost.eu."""
import json
import re
import unittest
from pathlib import Path

import build as dk
from euro_post.articles import load_all_articles
from euro_post.build import OUT, build
from euro_post.editions import EDITIONS
from euro_post.redirect import alias_target

ROOT = Path(__file__).resolve().parent.parent
PRESS_URL = "https://www.pressenaevnet.dk/hvem-kan-man-klage-over/"
FOOD_DE = OUT / "de" / "artikler" / "deutschland-lebensmittelverschwendung-131-kg" / "index.html"


def _desc(html: str) -> str:
    m = re.search(r'name="description" content="([^"]*)"', html)
    return m.group(1) if m else ""


def _canon(html: str) -> str:
    m = re.search(r'<link rel="canonical" href="([^"]+)"', html)
    return m.group(1) if m else ""


class EuroPostGeoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build()
        cls.out = OUT
        cls.arts = load_all_articles()

    def test_about_pages_have_editor_publisher_press_rate_and_schema(self):
        for ed in EDITIONS:
            html = (self.out / ed["cc"] / "om-os" / "index.html").read_text(encoding="utf-8")
            self.assertIn("Silas Grasø", html, ed["cc"])
            self.assertIn("FabGras Consulting ApS", html, ed["cc"])
            self.assertIn("40092781", html, ed["cc"])
            self.assertIn("europaposten.dk", html, ed["cc"])
            self.assertIn("3. december 2026" if ed["lang"] == "da" else "2026-11672", html, ed["cc"])
            self.assertIn("2026-11672", html, ed["cc"])
            self.assertIn(PRESS_URL, html, ed["cc"])
            self.assertIn("theeuropost.eu", html, ed["cc"])
            self.assertNotRegex(html, r"theeuropost\.eu.{0,40}(registreret hos Pressenævnet|registered with the Danish Press Council)")
            n = len(self.arts[ed["cc"]])
            self.assertIn(str(n), html, ed["cc"])
            self.assertIn("AboutPage", html, ed["cc"])
            self.assertIn("NewsMediaOrganization", html, ed["cc"])
            self.assertIn('href="../om-os/"', html, ed["cc"])
            llms = (self.out / ed["cc"] / "llms.txt").read_text(encoding="utf-8")
            self.assertIn("/om-os/", llms, ed["cc"])
            self.assertIn("2026-11672", llms, ed["cc"])
            self.assertIn(PRESS_URL, llms, ed["cc"])

    def test_about_rate_matches_archive_count(self):
        for ed in EDITIONS:
            about = (self.out / ed["cc"] / "om-os" / "index.html").read_text(encoding="utf-8")
            archive = (self.out / ed["cc"] / "arkiv" / "index.html").read_text(encoding="utf-8")
            n = archive.count('class="teaser ')
            self.assertEqual(n, len(self.arts[ed["cc"]]), ed["cc"])
            self.assertIn(str(n), about, ed["cc"])

    def test_alias_om_is_redirect_and_out_of_sitemap(self):
        self.assertEqual(alias_target("/de/om/"), "/de/om-os/")
        self.assertEqual(alias_target("/de/about"), "/de/om-os/")
        self.assertEqual(alias_target("/om/"), "/")
        self.assertEqual(alias_target("/dk/om/"), "https://europaposten.dk/om-os/")
        html = (self.out / "de" / "om" / "index.html").read_text(encoding="utf-8")
        self.assertEqual(_canon(html), "https://theeuropost.eu/de/om-os/")
        self.assertIn("noindex", html)
        self.assertIn("location.replace", html)
        sm = (self.out / "de" / "sitemap.xml").read_text(encoding="utf-8")
        self.assertNotIn("https://theeuropost.eu/de/om/", sm)
        self.assertNotIn("https://theeuropost.eu/de/about/", sm)
        dk_html = (self.out / "dk" / "om" / "index.html").read_text(encoding="utf-8")
        self.assertEqual(_canon(dk_html), "https://europaposten.dk/om-os/")

    def test_hub_data_page_and_files_in_sitemap(self):
        html = (self.out / "data" / "index.html").read_text(encoding="utf-8")
        self.assertIn("CollectionPage", html)
        self.assertIn("Dataset", html)
        for ed in EDITIONS:
            self.assertIn(f'/{ed["cc"]}/data/', html)
            edition_data = (self.out / ed["cc"] / "data" / "index.html").read_text(encoding="utf-8")
            self.assertIn("<table>", edition_data, ed["cc"])
            self.assertIn("Dataset", edition_data, ed["cc"])
        hub_sm = (self.out / "sitemap-hub.xml").read_text(encoding="utf-8")
        self.assertIn("https://theeuropost.eu/data/", hub_sm)
        self.assertIn("/data/eu-platform/", hub_sm)
        self.assertIn("/static/data/", hub_sm)
        self.assertEqual(
            [u for u in re.findall(r"<url>(.*?)</url>", hub_sm, re.S) if "<lastmod>" not in u],
            [],
        )

    def test_index_pages_have_collection_or_dataset_schema(self):
        hub = (self.out / "index.html").read_text(encoding="utf-8")
        self.assertIn("CollectionPage", hub)
        for ed in EDITIONS:
            front = (self.out / ed["cc"] / "index.html").read_text(encoding="utf-8")
            self.assertIn("CollectionPage", front, ed["cc"])
            archive = (self.out / ed["cc"] / "arkiv" / "index.html").read_text(encoding="utf-8")
            self.assertIn("CollectionPage", archive, ed["cc"])
            section = (self.out / ed["cc"] / "sektion" / "klima-miljoe" / "index.html").read_text(encoding="utf-8")
            self.assertIn("CollectionPage", section, ed["cc"])
            data = (self.out / ed["cc"] / "data" / "index.html").read_text(encoding="utf-8")
            self.assertIn("Dataset", data, ed["cc"])
            blocks = re.findall(r'application/ld\+json">(.*?)</script>', data, re.S)
            found = False
            for b in blocks:
                payload = json.loads(b)
                for node in payload.get("@graph", [payload]):
                    if node.get("@type") == "Dataset":
                        found = True
                        self.assertEqual(node["creator"]["@type"], "Organization")
            self.assertTrue(found, ed["cc"])

    def test_sitemaps_use_content_dates_not_build_clock(self):
        index = (self.out / "sitemap.xml").read_text(encoding="utf-8")
        self.assertEqual(
            [u for u in re.findall(r"<sitemap>(.*?)</sitemap>", index, re.S) if "<lastmod>" not in u],
            [],
        )
        build()
        first = (self.out / "sitemap.xml").read_text(encoding="utf-8")
        build()
        second = (self.out / "sitemap.xml").read_text(encoding="utf-8")
        self.assertEqual(first, second)
        for ed in EDITIONS:
            sm = (self.out / ed["cc"] / "sitemap.xml").read_text(encoding="utf-8")
            urls = re.findall(r"<url>(.*?)</url>", sm, re.S)
            self.assertTrue(urls, ed["cc"])
            self.assertEqual([u for u in urls if "<lastmod>" not in u], [], ed["cc"])
            for lm in re.findall(r"<lastmod>([^<]+)</lastmod>", sm):
                self.assertRegex(lm, r"^20\d\d-\d\d-\d\d")
        hub = (self.out / "sitemap-hub.xml").read_text(encoding="utf-8")
        data_file = ROOT / "static" / "data" / "eu-platform" / "charts" / "dk_hicp_vs_eu.json"
        git_lm = dk.git_dato(data_file)
        if git_lm:
            self.assertIn(f"<lastmod>{git_lm}</lastmod>", hub)

    def test_unique_descriptions_within_each_edition(self):
        for ed in EDITIONS:
            seen = {}
            root = self.out / ed["cc"]
            for path in root.rglob("index.html"):
                if path.parent.name in ("om", "about", "soeg"):
                    continue
                html = path.read_text(encoding="utf-8")
                desc = _desc(html)
                self.assertTrue(desc, str(path))
                seen.setdefault(desc, []).append(str(path.relative_to(root)))
            dups = {k: v for k, v in seen.items() if len(v) > 1}
            self.assertEqual(dups, {}, ed["cc"])

    def test_food_waste_hreflang_covers_all_editions(self):
        html = FOOD_DE.read_text(encoding="utf-8")
        self.assertNotIn("In anderen Ländern lesen", html)
        for ed in EDITIONS:
            self.assertIn(f'hreflang="{ed["hreflang"]}"', html, ed["cc"])
        self.assertIn('hreflang="x-default"', html)
        self.assertIn("https://europaposten.dk/artikler/danmark-madspild-261-kilo-naestmest-eu/", html)

    def test_corrections_pages_state_pressenaevnet_scope(self):
        for ed in EDITIONS:
            html = (self.out / ed["cc"] / "rettelser-og-klager" / "index.html").read_text(encoding="utf-8")
            self.assertIn("2026-11672", html, ed["cc"])
            self.assertIn(PRESS_URL, html, ed["cc"])
            self.assertIn("europaposten.dk", html, ed["cc"])


if __name__ == "__main__":
    unittest.main()
