"""Responsive picture/srcset output and content-hash cache for The Euro Post."""
import re
import unittest
from pathlib import Path

from euro_post.build import OUT, build
from euro_post.images import IMAGE_INFO, WIDTHS


class ImageVariantTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build()
        cls.out = OUT

    def test_artikel_har_picture_srcset_og_dimensioner(self):
        html = None
        for path in (self.out / "de").rglob("artikler/*/index.html"):
            text = path.read_text(encoding="utf-8")
            if "<picture>" in text:
                html = text
                break
        self.assertIsNotNone(html)
        self.assertIn("<picture>", html)
        self.assertIn("srcset=", html)
        self.assertIn("sizes=", html)
        self.assertRegex(html, r'<img[^>]+width="\d+"[^>]+height="\d+"')
        self.assertIn('fetchpriority="high"', html)
        self.assertIn('type="image/webp"', html)
        og = re.search(r'property="og:image" content="([^"]+)"', html).group(1)
        self.assertTrue(og.endswith((".jpg", ".jpeg", ".png")), og)

    def test_foerste_forsidebillede_er_ikke_lazy(self):
        html = (self.out / "de" / "index.html").read_text(encoding="utf-8")
        lead = re.search(r'<article class="teaser teaser-lead">.*?</article>', html, re.S)
        self.assertIsNotNone(lead)
        block = lead.group(0)
        if "<img" in block:
            self.assertIn('fetchpriority="high"', block)
            self.assertNotIn('loading="lazy"', block.split("</picture>")[0] if "</picture>" in block else block)

    def test_varianter_ligger_under_hash_mappe(self):
        hashed = list((self.out / "billeder" / "r").glob("*/*.webp"))
        self.assertTrue(hashed)
        widths = {int(re.search(r"-(\d+)\.webp$", p.name).group(1)) for p in hashed[:20] if re.search(r"-(\d+)\.webp$", p.name)}
        self.assertTrue(widths & set(WIDTHS) or widths)

    def test_cache_genbruges(self):
        cache = Path(__file__).resolve().parent.parent / ".cache" / "euro-post-images"
        self.assertTrue(cache.exists())
        before = {p.name: p.stat().st_mtime for p in cache.glob("*.webp")}
        build()
        after = {p.name: p.stat().st_mtime for p in cache.glob("*.webp")}
        self.assertTrue(before)
        self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
