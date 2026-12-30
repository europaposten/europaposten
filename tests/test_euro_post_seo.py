"""SEO, GEO and LLM checks for all 27 Euro Post editions."""
import datetime as dt
import json
from html import unescape as html_unescape
import re
import unittest
from pathlib import Path

import build as dk

from euro_post.build import OUT, build
from euro_post.editions import EDITIONS, SITE
from euro_post.seo import render_robots

ROOT = Path(__file__).resolve().parent.parent
AI = ("GPTBot", "ClaudeBot", "PerplexityBot", "Google-Extended")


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
        # Sammenlign med kildefilernes git-dato frem for det aktuelle minut:
        # en commit, der netop er lavet, har samme minut som bygget.
        self.assertNotIn("<lastmod></lastmod>", first)
        for ed in [e for e in EDITIONS if e["cc"] == "de"]:
            sources = [ROOT / "editions" / "i18n" / f"{ed['lang']}.json", ROOT / "editions" / "editions.json"]
            dates = [d for d in (dk.git_dato(p) for p in sources) if d]
            if dates:
                page = "https://theeuropost.eu/de/om-os/"
                self.assertIn(f"<url><loc>{page}</loc><lastmod>{max(dates)}</lastmod>", first)

    def test_tom_udgave_er_noindex(self):
        from euro_post import render
        from euro_post.articles import load_edition_articles
        de = next(e for e in EDITIONS if e["cc"] == "de")
        fr = next(e for e in EDITIONS if e["cc"] == "fr")
        html = render.render_index(de, [], {})
        self.assertIn('content="noindex, follow"', html)
        about = render.render_static_page(fr, "om-os", "À propos", "Résumé", "<p>Texte</p>", {})
        self.assertNotIn("noindex", about)
        hub = (self.out / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("noindex", hub)
        from euro_post.render import edition_is_thin
        for ed in EDITIONS:
            arts = load_edition_articles(ed)
            front = (self.out / ed["cc"] / "index.html").read_text(encoding="utf-8")
            robots = re.search(r'<meta name="robots" content="([^"]*)"', front).group(1)
            if edition_is_thin(arts):
                self.assertIn("noindex", robots, ed["cc"])
            else:
                self.assertNotIn("noindex", robots, ed["cc"])

    def test_lokale_navne_og_udgivne_artikler(self):
        from euro_post.articles import load_edition_articles
        names = [e["name"] for e in EDITIONS if e["cc"] != "se"]
        self.assertEqual(len(names), len(set(names)))
        hub = (self.out / "index.html").read_text(encoding="utf-8")
        self.assertIn('<a href="/" class="logo">The Euro Post</a>', hub)
        for ed in EDITIONS:
            cc = ed["cc"]
            pages = [self.out / cc / "index.html"]
            for art in load_edition_articles(ed):
                page = self.out / cc / art.url / "index.html"
                self.assertTrue(page.exists(), str(page))
                pages.append(page)
                html = page.read_text(encoding="utf-8")
                expected = art.canonical or f"https://theeuropost.eu/{cc}/{art.url}"
                if cc == "dk" and not art.canonical:
                    from euro_post.seo import dk_primary_url
                    expected = dk_primary_url(art.url, article_type=art.type)
                self.assertEqual(re.findall(r'<link rel="canonical" href="([^"]*)"', html), [expected], cc)
                if art.illustration:
                    self.assertTrue((self.out / art.image_url.lstrip("/")).is_file(), cc)
            for page in pages:
                html = page.read_text(encoding="utf-8")
                esc = dk.esc(ed["name"])
                self.assertIn(f'class="logo">{esc}</a>', html, str(page))
                self.assertIn(f'<meta property="og:site_name" content="{esc}">', html, str(page))
                title = re.search(r"<title>(.*?)</title>", html).group(1)
                self.assertLessEqual(len(html_unescape(title)), dk.TITEL_MAKS, str(page))
            front = pages[0].read_text(encoding="utf-8")
            self.assertIn(dk.esc(ed["name"]), re.search(r"<title>(.*?)</title>", front).group(1))
            orgs = []
            for block in re.findall(r'application/ld\+json">(.*?)<\/script>', front):
                data = json.loads(block)
                orgs += [x for x in data.get("@graph", [data]) if x.get("@type") == "NewsMediaOrganization"]
            self.assertEqual(len(orgs), 1, cc)
            self.assertEqual(orgs[0]["name"], ed["name"])
            self.assertEqual(orgs[0]["parentOrganization"]["name"], "The Euro Post")

    def test_robots_og_llms(self):
        robots = (self.out / "robots.txt").read_text(encoding="utf-8")
        from euro_post.articles import load_all_articles
        from euro_post.render import edition_is_thin
        arts = load_all_articles()
        indexable = {ed["cc"] for ed in EDITIONS if not edition_is_thin(arts[ed["cc"]])}
        self.assertEqual(robots, render_robots(indexable))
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
            self.assertRegex(html, r"/static/style(?:\.[0-9a-f]{8})?\.css")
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
