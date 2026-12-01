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
        s = "Første sætning er her. Anden sætning skal ikke med."
        self.assertEqual(build.seo_beskrivelse(s), "Første sætning er her.")
        self.assertLessEqual(len(build.seo_beskrivelse("Ord " * 100)), 156)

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
        self.assertIn("(https://europaposten.dk/om-os/)", t)


if __name__ == "__main__":
    unittest.main()
