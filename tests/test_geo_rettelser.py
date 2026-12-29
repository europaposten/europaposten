"""GEO-rettelser 29.12.2026: /data som tekst, lastmod i sitemap, Klar Tale droppet, Pressenævnets dato, egne beskrivelser."""
import re
import unittest

import build


class TestGeoRettelser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site, cls.sections = build.load_config()
        cls.arts = build.load_articles(cls.sections)

    def test_sitemap_har_lastmod_paa_alle_og_datafiler(self):
        sm = build.render_sitemap(self.site, self.sections, self.arts)
        urls = re.findall(r"<url>(.*?)</url>", sm, re.S)
        self.assertTrue(urls)
        self.assertEqual([u for u in urls if "<lastmod>" not in u], [])
        self.assertIn("/data/eu-platform/packs/energy.json", sm)
        self.assertIn("/static/data/europaposten-mff-afstemning-dk-2026-04-28.csv", sm)
        for hub in ("/klar-tale/", "/type/klar-tale/", "/sektion/klar-tale/", "/klar-tale-saadan-arbejder-vi/"):
            self.assertNotIn(f"{self.site['base_url']}{hub}<", sm)

    def test_data_tabeller_er_html(self):
        for html in (build.data_tabel_charts(), build.data_tabel_el(), build.data_tabel_ted(),
                     build.data_tabel_lobby(), build.data_tabel_sanktioner(),
                     build.data_tabel_csv("europaposten-fiskekvoter-nordsoeen-2027.csv",
                                          ["art", "totalkvote_2027_ton"], ["Art", "Ton"])):
            self.assertIn("<table>", html)

    def test_klar_tale_er_ude_af_navigation_footer_og_llms(self):
        html = build.layout(self.site, self.sections, "", "Test", "<p>Hej</p>")
        self.assertNotIn("klar-tale/", html)
        self.assertNotIn("Klar Tale", html)
        txt = build.render_llms(self.site, self.sections, self.arts)
        self.assertNotIn("klar-tale", txt)
        self.assertEqual(dict(build.omdirigeringer()).get("klar-tale/"), "arkiv/")

    def test_klar_tale_artikler_findes_stadig(self):
        kt = [a for a in self.arts if build.er_klar_tale(a)]
        self.assertTrue(kt)
        sm = build.render_sitemap(self.site, self.sections, self.arts)
        for a in kt:
            self.assertIn(a.url, sm)

    def test_meta_beskrivelser_er_unikke(self):
        set_ = {}
        for a in self.arts:
            d = build.seo_beskrivelse(a.description or a.summary)
            set_.setdefault(d, []).append(a.slug)
        self.assertEqual([v for v in set_.values() if len(v) > 1], [])

    def test_om_os_udgivelsestakt_og_pressenaevnets_dato(self):
        takt = build.udgivelsestakt(self.arts)
        self.assertIn("om dagen", takt)
        self.assertNotIn("to-tre", (build.SIDER / "om-os.md").read_text(encoding="utf-8"))
        for navn in ("rettelser-og-klager.md", "vilkaar.md", "redaktion-og-metode.md", "om-os.md"):
            self.assertIn("3. december 2026", (build.SIDER / navn).read_text(encoding="utf-8"), navn)

    def test_schema_paa_om_eu_nyhedsbrev_og_data(self):
        for slug, typ in (("om-eu", "CollectionPage"), ("nyhedsbrev", "SubscribeAction"), ("data", "Dataset")):
            html = build.render_page(self.site, self.sections, build.PAGES[slug], self.arts, slug=slug)
            self.assertIn(typ, html, slug)


if __name__ == "__main__":
    unittest.main()
