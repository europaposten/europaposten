"""DK-udgaven på theeuropost.eu spejler europaposten.dk.

Afvigelsestest: artikelsættet (slug, rækkefølge, titel, dato, sektion,
featured) i DK-udgaven skal være identisk med det, build.py udgiver på
europaposten.dk (uden Klar Tale, som har eget område der og derfor også
holdes ude her). Fejler testen, er de to forsider ved at drive fra
hinanden.
"""
import unittest

import build
from euro_post.articles import DK_DEFAULTS, EDITION_BY_CC, load_edition_articles


class DkSpejlingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dk = load_edition_articles(EDITION_BY_CC["dk"])
        _site, sections = build.load_config()
        cls.dansk = build.uden_klar_tale(build.load_articles(sections))

    def test_samme_artikler_i_samme_raekkefoelge(self):
        self.assertEqual([a.slug for a in self.dk], [a.slug for a in self.dansk])

    def test_samme_forsidefelter(self):
        for euro, dansk in zip(self.dk, self.dansk):
            self.assertEqual(euro.title, dansk.title, euro.slug)
            self.assertEqual(euro.date, dansk.date, euro.slug)
            self.assertEqual(euro.section, dansk.section, euro.slug)
            self.assertEqual(euro.featured, dansk.featured, euro.slug)
            self.assertEqual(euro.summary, dansk.summary, euro.slug)

    def test_laeser_content_artikler_med_dk_defaults(self):
        self.assertTrue(self.dk)
        for a in self.dk:
            self.assertEqual(a.path.parent.name, "artikler")
            self.assertEqual(a.path.parent.parent.name, "content")
            self.assertEqual(a.lang, DK_DEFAULTS["lang"])
            self.assertEqual(a.country, DK_DEFAULTS["country"])
            self.assertFalse(build.er_klar_tale(a), a.slug)

    def test_andre_udgaver_upaavirket(self):
        # En anden udgave læser stadig sin egen mappe (tom er ok).
        de = load_edition_articles(EDITION_BY_CC["de"])
        for a in de:
            self.assertIn("euro-post", a.path.parts)


    def test_forsiderne_viser_samme_kort_i_samme_raekkefoelge(self):
        # 1.1.2027 så theeuropost.eu/dk/ ud til at hænge i 31.12.-artikler,
        # mens europaposten.dk havde dagens tegning og tobak øverst. Artikelsættet
        # var ens, men ingen test sammenlignede selve forsidernes kortrækkefølge
        # (lead + 2 sidekort + grid), og lead-reglen var ikke den samme i de to
        # bygninger. Nu skal de renderede forsider være identiske i kortvalg.
        import re

        from euro_post import render as euro_render
        from euro_post.articles import EDITION_BY_CC as _ED

        site, sections = build.load_config()
        dansk_html = build.render_index(site, sections, self.dansk)
        euro_html = euro_render.render_index(_ED["dk"], self.dk, {"dk": self.dk})

        def kort(html):
            slugs = re.findall(r'href="artikler/([^/"]+)/"', html)
            return list(dict.fromkeys(slugs))

        self.assertEqual(kort(euro_html)[:15], kort(dansk_html)[:15])
        self.assertEqual(kort(euro_html)[0], kort(dansk_html)[0])

    def test_billeder_i_brodteksten_peger_pa_eksisterende_filer(self):
        import re
        from euro_post.articles import IMAGES, euro_inline_images

        for a in self.dk:
            for tag in re.findall(r'<figure class="story-illustration inline-illustration"><img [^>]*>', a.body_html):
                src = re.search(r' src="([^"]+)"', tag).group(1)
                self.assertTrue(src.startswith("/billeder/"), src)
                self.assertTrue((IMAGES / src[len("/billeder/"):]).is_file(), src)
                self.assertNotIn("srcset=", tag)

        html = ('<figure class="story-illustration inline-illustration"><img src="../../billeder/x.jpg" '
                'srcset="../../billeder/w400/x.jpg 400w" sizes="100vw" alt="x"></figure>')
        self.assertEqual(
            euro_inline_images(html),
            '<figure class="story-illustration inline-illustration"><img src="/billeder/x.jpg" alt="x"></figure>',
        )

if __name__ == "__main__":
    unittest.main()
