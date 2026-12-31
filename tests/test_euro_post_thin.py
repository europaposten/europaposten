"""Thin editions: noindex on front/section pages, articles stay indexable."""
import unittest
from pathlib import Path

from euro_post.articles import load_all_articles
from euro_post.build import OUT, build
from euro_post.editions import EDITIONS, SITE
from euro_post.render import edition_is_thin, thin_min_articles


class ThinEditionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build()
        cls.arts = load_all_articles()
        cls.out = OUT

    def _restore_thin_threshold(self, old):
        if old is None:
            SITE.pop("thin_edition_min_articles", None)
        else:
            SITE["thin_edition_min_articles"] = old

    def _assert_thin_path_with_raised_threshold(self):
        """Når ingen udgave er tynd, må testen ikke fejle på dagens artikeltal.

        Thin-stien tjekkes stadig: hæv tærsklen over alle nuværende udgaver og
        kræv, at edition_is_thin/edition_robots så behandler dem som tynde.
        """
        from euro_post import render

        old = SITE.get("thin_edition_min_articles")
        try:
            max_count = max((len(self.arts[ed["cc"]]) for ed in EDITIONS), default=0)
            SITE["thin_edition_min_articles"] = max_count + 1
            self.assertGreater(thin_min_articles(), max_count)
            for ed in EDITIONS:
                arts = self.arts[ed["cc"]]
                self.assertTrue(
                    render.edition_is_thin(arts),
                    f"{ed['cc']}: skal være tynd når tærsklen er hævet over alle udgaver",
                )
                self.assertEqual(render.edition_robots(arts), "noindex, follow", ed["cc"])
            self.assertTrue(render.edition_is_thin([]))
            self.assertEqual(render.edition_robots([]), "noindex, follow")
            self.assertFalse(render.edition_is_thin([None] * (max_count + 1)))
            self.assertIsNone(render.edition_robots([None] * (max_count + 1)))
        finally:
            self._restore_thin_threshold(old)

    def test_threshold_er_konfigurerbar(self):
        self.assertEqual(thin_min_articles(), int(SITE.get("thin_edition_min_articles", 5)))
        self.assertGreaterEqual(thin_min_articles(), 1)
        from euro_post import render
        old = SITE.get("thin_edition_min_articles")
        try:
            SITE["thin_edition_min_articles"] = 400
            self.assertTrue(render.edition_is_thin([None] * 10))
            SITE["thin_edition_min_articles"] = 1
            self.assertFalse(render.edition_is_thin([None] * 2))
        finally:
            self._restore_thin_threshold(old)

    def test_tynde_udgaver_er_noindex_paa_forside_og_sektion(self):
        found_thin = False
        found_thick = False
        for ed in EDITIONS:
            arts = self.arts[ed["cc"]]
            front = (self.out / ed["cc"] / "index.html").read_text(encoding="utf-8")
            section = next((self.out / ed["cc"] / "sektion").glob("*/index.html"))
            section_html = section.read_text(encoding="utf-8")
            if edition_is_thin(arts):
                found_thin = True
                self.assertIn('content="noindex, follow"', front, ed["cc"])
                self.assertIn('content="noindex, follow"', section_html, ed["cc"])
            else:
                found_thick = True
                self.assertNotIn("noindex", front, ed["cc"])
        self.assertTrue(found_thick)
        if not found_thin:
            self._assert_thin_path_with_raised_threshold()

    def test_artikler_forbliver_indekserbare(self):
        for ed in EDITIONS:
            arts = self.arts[ed["cc"]]
            if not arts:
                continue
            html = (self.out / ed["cc"] / arts[0].url / "index.html").read_text(encoding="utf-8")
            self.assertNotIn("noindex", html, ed["cc"])

    def test_tynde_udgaver_er_ude_af_sitemap_index(self):
        index = (self.out / "sitemap.xml").read_text(encoding="utf-8")
        robots = (self.out / "robots.txt").read_text(encoding="utf-8")
        self.assertIn("https://theeuropost.eu/sitemap-hub.xml", index)
        found_thin = False
        found_thick = False
        for ed in EDITIONS:
            loc = f"https://theeuropost.eu/{ed['cc']}/sitemap.xml"
            if edition_is_thin(self.arts[ed["cc"]]):
                found_thin = True
                self.assertNotIn(loc, index, ed["cc"])
                self.assertNotIn(f"Sitemap: {loc}", robots, ed["cc"])
            else:
                found_thick = True
                self.assertIn(loc, index, ed["cc"])
                self.assertIn(f"Sitemap: {loc}", robots, ed["cc"])
            self.assertTrue((self.out / ed["cc"] / "sitemap.xml").is_file())
        self.assertTrue(found_thick)
        if not found_thin:
            self._assert_thin_path_with_raised_threshold()


if __name__ == "__main__":
    unittest.main()
