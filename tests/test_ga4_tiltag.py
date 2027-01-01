"""GA4-tiltag 1.1.2027: billige, reversible tiltag på kun 3 dages data (37 brugere).

- 'Flere EU-tal'-serie-boks med intern linking mellem EU-graf-artikler.
- EU-data CSS/JS indlæses kun på sider med EU-data-elementer.
- GA4-ID'er: europaposten.dk og theeuropost.eu (alle 27 udgaver) hver sit ID.
"""
import unittest

import build
from euro_post import analytics, render as euro_render
from euro_post import build as euro_build
from euro_post.editions import EDITIONS


class Ga4TiltagTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site, cls.sections = build.load_config()
        cls.arts = build.load_articles(cls.sections)

    def _artikel(self, slug):
        return next(a for a in self.arts if a.slug == slug)

    def test_eu_tal_boks_paa_graf_og_madaffald(self):
        for slug in ("eu-graf-prisniveau-danmark-2025",
                     "danmark-madspild-261-kilo-naestmest-eu"):
            a = self._artikel(slug)
            self.assertTrue(build.er_eu_tal(a), slug)
            html = build.render_article(self.site, self.sections, a, self.arts)
            self.assertIn('class="eu-tal-boks"', html, slug)
            self.assertIn("Flere EU-tal", html, slug)
            self.assertIn('href="../../eu-grafer/"', html, slug)
            # Boksen linker til andre EU-tal-artikler, ikke til sig selv
            boks = html.split('class="eu-tal-boks"', 1)[1].split("</aside>", 1)[0]
            self.assertNotIn(f'href="../../{a.url}"', boks, slug)
            self.assertGreaterEqual(boks.count("<li>"), 3, slug)

    def test_ingen_eu_tal_boks_paa_almindelig_artikel(self):
        a = next(x for x in self.arts if not build.er_eu_tal(x)
                 and x.type == "nyhed")
        html = build.render_article(self.site, self.sections, a, self.arts)
        self.assertNotIn('class="eu-tal-boks"', html)

    def test_eu_data_assets_kun_paa_datasider(self):
        forside = build.layout(self.site, self.sections, "", "Test", "<p>x</p>")
        self.assertNotIn("eu-data-charts.css", forside)
        self.assertNotIn("eu-data-packs.js", forside)
        data = build.layout(self.site, self.sections, "", "Test",
                            '<div class="eu-data-board" data-eu-data-board></div>')
        self.assertIn("eu-data-charts.css", data)
        self.assertIn("eu-data-packs.js", data)

    def test_ga4_id_er_adskilte_og_sat(self):
        self.assertEqual(self.site.get("ga4_measurement_id"), "G-W2JNBDCNEM")
        self.assertEqual(analytics.MEASUREMENT_ID, "G-ZVME6JPMLM")
        html = build.layout(self.site, self.sections, "", "Test", "<p>x</p>")
        self.assertIn('data-maale-id="G-W2JNBDCNEM"', html)
        self.assertNotIn("G-ZVME6JPMLM", html)

    def test_soegetrafik_artikler_har_meta_og_konklusion_foerst(self):
        mad = self._artikel("danmark-madspild-261-kilo-naestmest-eu")
        self.assertIn("261 kilo madaffald", mad.description)
        self.assertTrue(mad.body_html.lstrip().startswith(
            "<p>Danmark havde 261 kilo madaffald"), mad.body_html[:120])
        dyr = self._artikel("eu-graf-prisniveau-danmark-2025")
        self.assertIn("dyreste land", dyr.seo_title)
        self.assertIn("indeks 140", dyr.description)



class Ga4EuroPostBoksTests(unittest.TestCase):
    def test_boks_i_udgave_med_faa_graf_artikler(self):
        by_cc = euro_build.load_all_articles()
        de = next(e for e in EDITIONS if e["cc"] == "de")
        arts = by_cc["de"]
        graf = [a for a in arts if euro_render._er_eu_tal(a)]
        self.assertTrue(graf)
        for a in graf:
            html = euro_render.render_article(de, a, arts, by_cc)
            self.assertIn('class="eu-tal-boks"', html, a.slug)
            self.assertIn("Mehr EU-Zahlen", html, a.slug)


if __name__ == "__main__":
    unittest.main()
