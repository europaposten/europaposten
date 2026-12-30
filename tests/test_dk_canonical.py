"""DK-udgaven på theeuropost.eu er en spejling af europaposten.dk.

Den danske tekst findes derfor på to domæner. Canonical på hver /dk/-side skal
pege på europaposten.dk (den primære adresse), og hreflang="da" skal pege samme
sted, så de to kopier ikke konkurrerer i søgning. Andre udgaver peger stadig på
deres egen adresse på theeuropost.eu.
"""
import re
import unittest

from euro_post.build import OUT, build
from euro_post.seo import DK_PRIMARY, dk_primary_url


def canonical(html):
    m = re.search(r'<link rel="canonical" href="([^"]+)"', html)
    return m.group(1) if m else None


class DkCanonicalTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build()
        cls.out = OUT

    def test_dk_forside_peger_paa_europaposten(self):
        html = (self.out / "dk" / "index.html").read_text(encoding="utf-8")
        self.assertEqual(canonical(html), DK_PRIMARY + "/")
        self.assertIn('hreflang="da" href="https://europaposten.dk/"', html)

    def test_dk_artikler_peger_paa_europaposten(self):
        arts = sorted((self.out / "dk" / "artikler").glob("*/index.html"))
        self.assertTrue(arts, "DK-udgaven skal have spejlede artikler")
        for path in arts[:40]:
            html = path.read_text(encoding="utf-8")
            slug = path.parent.name
            self.assertEqual(canonical(html), f"{DK_PRIMARY}/artikler/{slug}/", slug)
            self.assertIn(f'hreflang="da" href="{DK_PRIMARY}/artikler/{slug}/"', html, slug)

    def test_alle_dk_sider_peger_paa_europaposten(self):
        pages = sorted((self.out / "dk").rglob("index.html"))
        self.assertTrue(pages)
        for path in pages:
            html = path.read_text(encoding="utf-8")
            canon = canonical(html)
            self.assertIsNotNone(canon, str(path))
            self.assertTrue(canon.startswith(DK_PRIMARY), f"{path}: {canon}")

    def test_dk_sektionssider_peger_paa_europaposten(self):
        sider = sorted((self.out / "dk" / "sektion").glob("*/index.html"))
        self.assertTrue(sider, "DK-udgaven skal have sektionssider")
        for path in sider:
            html = path.read_text(encoding="utf-8")
            self.assertEqual(canonical(html),
                             f"{DK_PRIMARY}/sektion/{path.parent.name}/", path.parent.name)

    def test_andre_udgaver_peger_paa_sig_selv(self):
        html = (self.out / "de" / "index.html").read_text(encoding="utf-8")
        self.assertEqual(canonical(html), "https://theeuropost.eu/de/")
        self.assertNotIn(DK_PRIMARY, html)

    def test_kronik_faar_kronik_sti(self):
        self.assertEqual(dk_primary_url("artikler/en-kronik/", article_type="kronik"),
                         f"{DK_PRIMARY}/kronik/en-kronik/")


if __name__ == "__main__":
    unittest.main()
