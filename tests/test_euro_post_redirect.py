"""Redirect logic for theeuropost.eu/: cookie, then language, then IP, then hub."""
import unittest

from euro_post.redirect import alias_target, choose_edition, edition_from_language, is_crawler


class RedirectTests(unittest.TestCase):
    def test_kun_roden_omdirigerer(self):
        r = choose_edition(path="/de/", country="DE", user_agent="Mozilla/5.0")
        self.assertEqual(r["action"], "pass")
        r = choose_edition(path="/fr/artikler/foo/", country="FR")
        self.assertEqual(r["action"], "pass")

    def test_geo_tyskland_uden_sprog(self):
        r = choose_edition(path="/", country="DE", user_agent="Mozilla/5.0")
        self.assertEqual(r["action"], "redirect")
        self.assertEqual(r["location"], "/de/")
        self.assertEqual(r["reason"], "geo")

    def test_tysk_accept_language_slaar_dansk_ip(self):
        r = choose_edition(path="/", country="DK", accept_language="de-DE,de;q=0.9", user_agent="Mozilla/5.0")
        self.assertEqual(r["location"], "/de/")
        self.assertEqual(r["reason"], "language")

    def test_geo_ostrig_ikke_tyskland(self):
        r = choose_edition(path="/", country="AT", accept_language="de", user_agent="Mozilla/5.0")
        self.assertEqual(r["location"], "/at/")

    def test_tysk_i_luxembourg(self):
        r = choose_edition(path="/", country="LU", accept_language="de", user_agent="Mozilla/5.0")
        self.assertEqual(r["location"], "/lu/")

    def test_cookie_slaar_sprog_og_geo(self):
        r = choose_edition(path="/", cookie_header="euro_post_edition=es", country="DK",
                           accept_language="de-DE", user_agent="Mozilla/5.0")
        self.assertEqual(r["location"], "/es/")
        self.assertEqual(r["reason"], "cookie")

    def test_sprog_naar_landet_er_uden_for_eu(self):
        r = choose_edition(path="/", country="US", accept_language="pl-PL,pl;q=0.9,en;q=0.8", user_agent="Mozilla/5.0")
        self.assertEqual(r["location"], "/pl/")
        self.assertEqual(r["reason"], "language")

    def test_engelsk_gaar_til_irland(self):
        r = choose_edition(path="/", country="US", accept_language="en-US,en;q=0.9", user_agent="Mozilla/5.0")
        self.assertEqual(r["location"], "/ie/")
        self.assertEqual(r["reason"], "language")

    def test_sv_fi_kun_naar_ip_er_fi(self):
        self.assertEqual(edition_from_language("sv-FI", "FI"), "fi")
        self.assertEqual(edition_from_language("sv-FI", "SE"), "se")
        self.assertEqual(choose_edition(path="/", country="FI", accept_language="sv-FI")["location"], "/fi/")

    def test_fransk_belgien_og_hollandsk_belgien(self):
        self.assertEqual(choose_edition(path="/", country="BE", accept_language="fr")["location"], "/be/")
        self.assertEqual(choose_edition(path="/", country="BE", accept_language="nl")["location"], "/be/")
        self.assertEqual(choose_edition(path="/", country="FR", accept_language="fr")["location"], "/fr/")

    def test_graesk_cypern(self):
        self.assertEqual(choose_edition(path="/", country="CY", accept_language="el")["location"], "/cy/")
        self.assertEqual(choose_edition(path="/", country="GR", accept_language="el")["location"], "/gr/")

    def test_ip_naar_sprog_ikke_matcher(self):
        r = choose_edition(path="/", country="DK", accept_language="ja", user_agent="Mozilla/5.0")
        self.assertEqual(r["location"], "/dk/")
        self.assertEqual(r["reason"], "geo")

    def test_hub_naar_intet_matcher(self):
        r = choose_edition(path="/", country="US", accept_language="ja", user_agent="Mozilla/5.0")
        self.assertEqual(r["action"], "hub")
        self.assertEqual(r["reason"], "fallback")

    def test_crawler_sendes_ikke_videre(self):
        r = choose_edition(path="/", country="DE", accept_language="de-DE",
                           user_agent="Mozilla/5.0 (compatible; Googlebot/2.1)")
        self.assertEqual(r["action"], "hub")
        self.assertEqual(r["reason"], "crawler")
        self.assertTrue(is_crawler("GPTBot/1.0"))
        self.assertTrue(is_crawler("ClaudeBot"))
        self.assertTrue(is_crawler("bingbot"))

    def test_switcher_saetter_cookie(self):
        r = choose_edition(path="/", query="edition=cy", country="DE", user_agent="Mozilla/5.0")
        self.assertEqual(r["location"], "/cy/")
        self.assertEqual(r["set_cookie"], "cy")

    def test_switcher_hub_rydder_cookie(self):
        r = choose_edition(path="/", query="edition=hub", cookie_header="euro_post_edition=de",
                           user_agent="Mozilla/5.0")
        self.assertEqual(r["action"], "hub")
        self.assertTrue(r["clear_cookie"])

    def test_graekenland_og_cypern_via_ip(self):
        self.assertEqual(choose_edition(path="/", country="GR")["location"], "/gr/")
        self.assertEqual(choose_edition(path="/", country="CY")["location"], "/cy/")

    def test_om_alias_er_301_maal(self):
        self.assertEqual(alias_target("/fr/om/"), "/fr/om-os/")
        self.assertEqual(alias_target("/at/about/"), "/at/om-os/")
        self.assertIsNone(alias_target("/de/"))
        self.assertEqual(choose_edition(path="/de/om/", country="DE")["action"], "pass")


if __name__ == "__main__":
    unittest.main()
