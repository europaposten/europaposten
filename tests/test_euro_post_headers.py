"""Fingerprinted CSS/JS and header helpers for The Euro Post."""
import re
import unittest

from euro_post.build import OUT, build
from euro_post.headers import ASSET_CACHE, CSP, HTML_CACHE, cache_control_for


class HeaderBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build()
        cls.out = OUT

    def test_css_og_js_er_fingerprintet(self):
        html = (self.out / "index.html").read_text(encoding="utf-8")
        self.assertNotIn('href="/static/style.css"', html)
        self.assertRegex(html, r'href="/static/style\.[0-9a-f]{8}\.css"')
        self.assertRegex(html, r'src="/static/euro-post-analytics\.[0-9a-f]{8}\.js"')
        hashed = list((self.out / "static").glob("style.*.css"))
        self.assertTrue(hashed)

    def test_cache_og_csp_hjaelpere(self):
        self.assertEqual(cache_control_for("/static/style.abcd1234.css"), ASSET_CACHE)
        self.assertEqual(cache_control_for("/de/", "text/html"), HTML_CACHE)
        self.assertIn("frame-ancestors 'self'", CSP)
        self.assertIn("googletagmanager.com", CSP)
        self.assertIn("google-analytics.com", CSP)
        self.assertIn("static.cloudflareinsights.com", CSP)
        self.assertIn("cloudflareinsights.com", CSP)


if __name__ == "__main__":
    unittest.main()
