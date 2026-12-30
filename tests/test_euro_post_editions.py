"""Edition config and UI translations for all 27 Euro Post editions."""
import unittest

from euro_post.editions import EDITIONS, EU27, load_editions, validate_editions
from euro_post.i18n import REQUIRED_KEYS, assert_all_languages, load_strings, sections_for


class EditionConfigTests(unittest.TestCase):
    def test_27_lande(self):
        site, editions = load_editions()
        self.assertEqual(len(editions), 27)
        self.assertEqual(sorted(e["country"] for e in editions), sorted(EU27))
        self.assertEqual(site["name"], "The Euro Post")
        self.assertEqual(site["domain"], "theeuropost.eu")

    def test_tyskland_og_ostrig_er_adskilt(self):
        by_cc = {e["cc"]: e for e in EDITIONS}
        self.assertEqual(by_cc["de"]["lang"], "de")
        self.assertEqual(by_cc["at"]["lang"], "de")
        self.assertNotEqual(by_cc["de"]["prefix"], by_cc["at"]["prefix"])
        self.assertEqual(by_cc["de"]["hreflang"], "de-DE")
        self.assertEqual(by_cc["at"]["hreflang"], "de-AT")

    def test_graekenland_og_cypern_er_adskilt(self):
        by_cc = {e["cc"]: e for e in EDITIONS}
        self.assertEqual(by_cc["gr"]["lang"], "el")
        self.assertEqual(by_cc["cy"]["lang"], "el")
        self.assertNotEqual(by_cc["gr"]["prefix"], by_cc["cy"]["prefix"])

    def test_prefix_folger_landekode(self):
        for e in EDITIONS:
            self.assertEqual(e["prefix"], f"/{e['cc']}/")

    def test_ugyldig_liste_fejler(self):
        with self.assertRaises(ValueError):
            validate_editions(EDITIONS[:3])


class I18nTests(unittest.TestCase):
    def test_alle_sprog_har_alle_noegler(self):
        assert_all_languages()
        langs = sorted({e["lang"] for e in EDITIONS} | {"en"})
        self.assertGreaterEqual(len(langs), 23)
        for lang in langs:
            data = load_strings(lang)
            for key in REQUIRED_KEYS:
                self.assertIn(key, data, f"{lang} mangler {key}")

    def test_sektioner_paa_alle_udgaver(self):
        for e in EDITIONS:
            secs = sections_for(e["lang"])
            self.assertEqual(set(secs), {"politik", "oekonomi", "migration", "klima-miljoe", "forsvar", "bag-facaden"})
            self.assertTrue(all(secs.values()))


if __name__ == "__main__":
    unittest.main()
