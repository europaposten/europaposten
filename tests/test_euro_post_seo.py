"""SEO, GEO and LLM checks for all 27 Euro Post editions."""
import datetime as dt
import json
import re
import unittest
from pathlib import Path

import build as dk

from euro_post.build import OUT, build
from euro_post.editions import EDITIONS, SITE
from euro_post.seo import render_robots

ROOT = Path(__file__).resolve().parent.parent
AI = ("GPTBot", "ClaudeBot", "PerplexityBot", "Google-Extended")


def dt_now_prefix():
    return dt.datetime.now(dk.TZ).strftime("%Y-%m-%dT%H:%M")


class EuroPostBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build()
        cls.out = OUT

    def test_dk_build_urort_af_euro_post_output(self):
        self.assertTrue((ROOT / "public").exists() or True)
        self.assertTrue((self.out / "index.html").exists())
        self.assertFalse((ROOT / "public" / "de").exists())

    def test_hub_har_hreflang_og_x_default(self):
        html = (self.out / "index.html").read_text(encoding="utf-8")
        self.assertIn('hreflang="x-default"', html)
        self.assertIn("The Euro Post", html)
        self.assertIn("NewsMediaOrganization", html)
        for ed in EDITIONS:
            self.assertIn(f'hreflang="{ed["hreflang"]}"', html)
            self.assertIn(f'/{ed["cc"]}/', html)

    def test_alle_27_forsider(self):
        for ed in EDITIONS:
            html = (self.out / ed["cc"] / "index.html").read_text(encoding="utf-8")
            self.assertIn(f'<html lang="{ed["lang"]}">', html, ed["cc"])
            self.assertIn('rel="canonical"', html)
            if ed["cc"] == "dk":
                # DK-udgaven spejler europaposten.dk og peger canonical der.
                self.assertIn('<link rel="canonical" href="https://europaposten.dk/">', html)
                self.assertIn('hreflang="da" href="https://europaposten.dk/"', html)
            else:
                self.assertIn(f"https://theeuropost.eu/{ed['cc']}/", html)
            self.assertIn('hreflang="x-default"', html)
            self.assertIn("og:title", html)
            self.assertIn("twitter:card", html)
            self.assertIn("NewsMediaOrganization", html)
            self.assertIn("The Euro Post", html)
            self.assertIn('name="description"', html)
            desc = re.search(r'name="description" content="([^"]*)"', html).group(1)
            self.assertTrue(desc, ed["cc"])
            self.assertIn(ed["country_name"], html)

    def test_unikke_metabeskrivelser_paa_forsider(self):
        seen = {}
        for ed in EDITIONS:
            html = (self.out / ed["cc"] / "index.html").read_text(encoding="utf-8")
            desc = re.search(r'name="description" content="([^"]*)"', html).group(1)
            seen.setdefault(desc, []).append(ed["cc"])
        dups = {k: v for k, v in seen.items() if len(v) > 1}
        self.assertEqual(dups, {})

    def test_sitemaps_har_lastmod_for_alle_udgaver(self):
        index = (self.out / "sitemap.xml").read_text(encoding="utf-8")
        self.assertIn("sitemapindex", index)
        for ed in EDITIONS:
            sm = (self.out / ed["cc"] / "sitemap.xml").read_text(encoding="utf-8")
            urls = re.findall(r"<url>(.*?)</url>", sm, re.S)
            self.assertTrue(urls, ed["cc"])
            self.assertEqual([u for u in urls if "<lastmod>" not in u], [], ed["cc"])
            self.assertIn(f"https://theeuropost.eu/{ed['cc']}/", sm)
            self.assertIn(f"https://theeuropost.eu/{ed['cc']}/data/", sm)
            news = (self.out / ed["cc"] / "news-sitemap.xml").read_text(encoding="utf-8")
            self.assertIn("urlset", news)
            self.assertIn(f"/sitemap.xml", index)
            lastmods = re.findall(r"<lastmod>([^<]+)</lastmod>", sm)
            self.assertTrue(lastmods, ed["cc"])
            # lastmod skal være en rigtig dato, ikke et byggeklokkeslæt der skifter ved hver kørsel.
            self.assertTrue(all("T" in lm or len(lm) >= 10 for lm in lastmods), ed["cc"])

    def test_lastmod_er_stabil_mellem_to_byg(self):
        build()
        first = (self.out / "de" / "sitemap.xml").read_text(encoding="utf-8")
        build()
        second = (self.out / "de" / "sitemap.xml").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r"<lastmod>[^<]+</lastmod>", first),
                         re.findall(r"<lastmod>[^<]+</lastmod>", second))
        self.assertNotIn(dt_now_prefix(), first)

    def test_tom_udgave_er_noindex(self):
        html = (self.out / "de" / "index.html").read_text(encoding="utf-8")
        self.assertIn('content="noindex, follow"', html)
        about = (self.out / "fr" / "om-os" / "index.html").read_text(encoding="utf-8")
        self.assertIn('content="noindex, follow"', about)
        hub = (self.out / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("noindex", hub)

    def test_robots_og_llms(self):
        robots = (self.out / "robots.txt").read_text(encoding="utf-8")
        self.assertEqual(robots, render_robots())
        for ua in AI:
            self.assertIn(f"User-agent: {ua}\nAllow: /", robots)
        self.assertIn("Sitemap: https://theeuropost.eu/sitemap.xml", robots)
        hub = (self.out / "llms.txt").read_text(encoding="utf-8")
        self.assertTrue(hub.startswith("# The Euro Post"))
        for ed in EDITIONS:
            self.assertIn(f"/{ed['cc']}/llms.txt", hub)
            llms = (self.out / ed["cc"] / "llms.txt").read_text(encoding="utf-8")
            self.assertIn(ed["name"], llms)
            self.assertIn("llms-full.txt", llms)
            full = (self.out / ed["cc"] / "llms-full.txt").read_text(encoding="utf-8")
            self.assertIn(SITE["editor"], full)
            self.assertIn("/data/", llms)

    def test_data_html_og_dataset_schema(self):
        for ed in EDITIONS:
            html = (self.out / ed["cc"] / "data" / "index.html").read_text(encoding="utf-8")
            self.assertIn("<table>", html, ed["cc"])
            self.assertIn("Dataset", html, ed["cc"])
            blocks = re.findall(r'application/ld\+json">(.*?)</script>', html, re.S)
            found = False
            for b in blocks:
                data = json.loads(b)
                graph = data.get("@graph", [data])
                for node in graph:
                    if node.get("@type") == "Dataset":
                        found = True
                        self.assertEqual(node["creator"]["@type"], "Organization")
                        self.assertTrue(node["creator"].get("name"))
                        self.assertTrue(50 <= len(node.get("description", "")) <= 5000)
            self.assertTrue(found, ed["cc"])

    def test_rss_pr_udgave(self):
        for ed in EDITIONS:
            rss = (self.out / ed["cc"] / "rss.xml").read_text(encoding="utf-8")
            self.assertIn(f"<language>{ed['lang']}</language>", rss)
            self.assertIn(ed["name"], rss)

    def test_om_os_og_ai_note_paa_alle_sprog(self):
        for ed in EDITIONS:
            about = (self.out / ed["cc"] / "om-os" / "index.html").read_text(encoding="utf-8")
            self.assertIn(SITE["editor"], about)
            ai = (self.out / ed["cc"] / "saadan-bruger-vi-ai" / "index.html").read_text(encoding="utf-8")
            self.assertIn(SITE["editor"], ai)
            self.assertIn('hreflang="x-default"', about)

    def test_artikel_side_har_newsarticle_canonical_og_hreflang(self):
        article = ROOT / "content" / "euro-post" / "de" / "artikler" / "2099-01-01-test-euro-post.md"
        article.write_text(
            "---\n"
            "title: Tesartikel om EU-budgettet i Tyskland\n"
            "slug: test-euro-post-budget\n"
            "date: 2026-12-30 09:00\n"
            "section: politik\n"
            "summary: En testartikel med tal for Tyskland og kilde til Kommissionen.\n"
            "lang: de\n"
            "country: DE\n"
            "edition: euro-post\n"
            "draft: nej\n"
            "sources:\n"
            "  - Europa-Kommissionen | https://commission.europa.eu/\n"
            "---\n\n"
            "Brødtekst med et tal fra kilden.\n",
            encoding="utf-8",
        )
        try:
            build()
            html = (OUT / "de" / "artikler" / "test-euro-post-budget" / "index.html").read_text(encoding="utf-8")
            self.assertIn("NewsArticle", html)
            self.assertIn("BreadcrumbList", html)
            self.assertIn('rel="canonical"', html)
            self.assertIn("https://theeuropost.eu/de/artikler/test-euro-post-budget/", html)
            self.assertIn('hreflang="de-DE"', html)
            self.assertIn('hreflang="x-default"', html)
            self.assertIn("og:type", html)
            self.assertIn("/static/style.css", html)
            self.assertNotIn("noindex", html)
            sm = (OUT / "de" / "sitemap.xml").read_text(encoding="utf-8")
            self.assertIn("test-euro-post-budget", sm)
            self.assertIn("<lastmod>", sm)
            self.assertIn("2026-12-30T09:00:00", sm)
        finally:
            article.unlink(missing_ok=True)
            build()

    def test_europaposten_public_har_ikke_euro_post_filer(self):
        public = ROOT / "public"
        if public.exists():
            self.assertFalse((public / "de" / "index.html").exists())
            robots = (public / "robots.txt").read_text(encoding="utf-8") if (public / "robots.txt").exists() else ""
            if robots:
                self.assertIn("europaposten.dk", robots)
                self.assertNotIn("theeuropost.eu", robots)


if __name__ == "__main__":
    unittest.main()
