"""Titel- og beskrivelsesforkortelse, robots.txt og llms.txt."""
import unittest

import build

SITE = {"navn": "Europaposten", "base_url": "https://europaposten.dk", "beskrivelse": "Test.",
        "seo_undertitel": "EU-nyheder med dansk vinkel", "redaktoer": "Silas Grasø", "kontakt_email": "redaktion@europaposten.dk"}


class SeoTests(unittest.TestCase):
    def test_kort_titel_faar_navn(self):
        self.assertEqual(build.seo_titel("Kort titel", "Europaposten"), "Kort titel | Europaposten")

    def test_lang_titel_klippes(self):
        t = "Regeringen vil kun tillade bifangst af torsk i Nordsøen næste år – fiskerne vil have 8.041 tons"
        out = build.seo_titel(t, "Europaposten")
        self.assertLessEqual(len(out), 60)
        self.assertTrue(t.startswith(out.rstrip("…")))

    def test_beskrivelse_foerste_saetning(self):
        s = "Første sætning er her og er så lang, at den allerede fylder mere end halvfems tegn i alt, så ingen flere sætninger. Anden sætning skal ikke med."
        self.assertEqual(build.seo_beskrivelse(s), s.split(". ")[0] + ".")
        self.assertLessEqual(len(build.seo_beskrivelse("Ord " * 100)), 156)

    def test_beskrivelse_deler_ikke_ved_forkortelser(self):
        s = "Estland har lovet at betale de ca. 71 mio. kr. tilbage til Danmark senest om to år, skriver ministeren i et svar til Folketinget."
        out = build.seo_beskrivelse(s)
        self.assertTrue(out.startswith("Estland har lovet at betale de ca. 71 mio. kr."))
        self.assertGreater(len(out), 60)

    def test_beskrivelse_fylder_op_med_naeste_saetning(self):
        out = build.seo_beskrivelse("Der blev født 59.443 børn i 2025. Det er det laveste tal siden 1987, viser Danmarks Statistik.")
        self.assertIn("laveste tal", out)

    def test_responsive_billeder(self):
        build.IMG_INFO["x.jpg"] = {"w": 1280, "h": 720, "varianter": [400, 800]}
        a = build.img_attrs("../", "x.jpg", "100vw")
        self.assertIn("../billeder/w400/x.jpg 400w", a)
        self.assertIn("../billeder/x.jpg 1280w", a)
        build.IMG_INFO.pop("x.jpg")
        self.assertEqual(build.img_attrs("../", "y.jpg", "100vw"), 'src="../billeder/y.jpg"')

    def test_llms_full_og_sameas(self):
        t = build.render_llms(SITE, {"politik": "Politik"}, [])
        self.assertIn("llms-full.txt", t)
        # Profilerne står nu i den fulde guide (llms-full.txt), ikke i den korte llms.txt.
        full = build.render_llms_full(SITE, {"politik": "Politik"}, [])
        self.assertIn("https://bsky.app/profile/europaposten.dk", full)

    def test_mailto_bliver_link(self):
        self.assertIn('<a href="mailto:a@b.dk">a@b.dk</a>', build.inline_md("[a@b.dk](mailto:a@b.dk)"))

    def test_robots_tillader_ai_crawlere(self):
        r = build.render_robots(SITE)
        for ua in ("GPTBot", "ClaudeBot", "PerplexityBot", "Google-Extended"):
            self.assertIn(f"User-agent: {ua}\nAllow: /", r)
        self.assertIn("Sitemap: https://europaposten.dk/sitemap.xml", r)

    def test_llms_txt(self):
        t = build.render_llms(SITE, {"politik": "Politik"}, [])
        self.assertTrue(t.startswith("# Europaposten"))
        self.assertIn("(https://europaposten.dk/redaktion-og-metode/)", t)
        self.assertIn("(https://europaposten.dk/om-os/)", build.render_llms_full(SITE, {"politik": "Politik"}, []))

    def test_website_schema_kun_en_gang_pr_side(self):
        site = dict(SITE, sprog="da", undertitel="x", annonce_blokke="nej", kontakt_email="redaktion@europaposten.dk")
        sider = build.layout(site, {"politik": "Politik"}, "", "Titel", "<p>x</p>")
        self.assertEqual(sider.count('"@type":"WebSite"') + sider.count('"@type": "WebSite"'), 1)
        forside_head = '<script type="application/ld+json">{"@type": "WebSite", "@id": "x"}</script>'
        forside = build.layout(site, {"politik": "Politik"}, "", "Titel", "<p>x</p>", extra_head=forside_head)
        self.assertEqual(forside.count('"@type":"WebSite"') + forside.count('"@type": "WebSite"'), 1)


if __name__ == "__main__":
    unittest.main()
