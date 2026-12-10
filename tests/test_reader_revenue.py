"""Tests for Reader Revenue: åbent indhold, bidrag og politik-sider."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import build


def _site():
    return build.load_config()[0]


def _sections():
    return build.load_config()[1]


class ReaderRevenueTests(unittest.TestCase):
    def test_article_uses_openaccess_snippet_only(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "test-artikel.md"
            p.write_text(
                "---\n"
                "title: Testartikel om EU\n"
                "date: 2026-12-10 10:00\n"
                "section: politik\n"
                "summary: En testartikel om EU-beslutninger og Danmark.\n"
                "---\n\nBrødtekst med fakta.\n",
                encoding="utf-8",
            )
            a = build.Article(p, _sections())
            html = build.render_article(_site(), _sections(), a, [a])
            self.assertIn("CAow3MfiCw:openaccess", html)
            self.assertIn("swg-basic.js", html)
            self.assertNotIn("CAow3MfiCw:premium", html)
            self.assertNotIn("paywall", html.lower())

    def test_policy_pages_registered_and_render(self):
        self.assertIn("vilkaar", build.PAGES)
        self.assertIn("privatlivspolitik", build.PAGES)
        for slug in ("vilkaar", "privatlivspolitik"):
            path = build.PAGES[slug]
            self.assertTrue(path.exists(), slug)
            html = build.render_page(_site(), _sections(), path, (), slug=slug)
            self.assertIn(f'https://europaposten.dk/{slug}/', html)
        terms = build.render_page(_site(), _sections(), build.PAGES["vilkaar"], (), slug="vilkaar")
        self.assertIn("Alle artikler på Europaposten er gratis", terms)
        self.assertIn("Bidrag giver ikke adgang", terms)


if __name__ == "__main__":
    unittest.main()
