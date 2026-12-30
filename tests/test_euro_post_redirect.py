"""Redirect logic for theeuropost.eu/: only the root URL, cookie over geo, crawlers stay."""
import unittest

from euro_post.redirect import alias_target, choose_edition, is_crawler


class RedirectTests(unittest.TestCase):
    def test_kun_roden_omdirigerer(self):
        r = choose_edition(path="/de/", country="DE", user_agent="Mozilla/5.0")
        self.assertEqual(r["action"], "pass")
        r = choose_edition(path="/fr/artikler/foo/", country="FR")
        self.assertEqual(r["action"], "pass")

    def test_geo_tyskland(self):
        r = choose_edition(path="/", country="DE", user_agent="Mozilla/5.0")
        self.assertEqual(r["action"], "redirect")
        self.assertEqual(r["location"], "/de/")
        self.assertEqual(r["reason"], "geo")

    def test_geo_ostrig_ikke_tyskland(self):
        r = choose_edition(path="/", country="AT", accept_language="de", user_agent="Mozilla/5.0")
        self.assertEqual(r["location"], "/at/")

    def test_cookie_slaar_geo(self):
        r = choose_edition(path="/", cookie_header="euro_post_edition=es", country="DE", user_agent="Mozilla/5.0")
        self.assertEqual(r["location"], "/es/")
        self.assertEqual(r["reason"], "cookie")

    def test_sprog_naar_landet_er_uden_for_eu(self):
        r = choose_edition(path="/", country="US", accept_language="pl-PL,pl;q=0.9,en;q=0.8", user_agent="Mozilla/5.0")
        self.assertEqual(r["location"], "/pl/")
        self.assertEqual(r["reason"], "language")

    def test_engelsk_fallback_er_hub(self):
        r = choose_edition(path="/", country="US", accept_language="en-US,en;q=0.9", user_agent="Mozilla/5.0")
        self.assertEqual(r["action"], "hub")
        self.assertEqual(r["reason"], "fallback")

    def test_crawler_sendes_ikke_videre(self):
        r = choose_edition(path="/", country="DE", user_agent="Mozilla/5.0 (compatible; Googlebot/2.1)")
        self.assertEqual(r["action"], "hub")
        self.assertEqual(r["reason"], "crawler")
        self.assertTrue(is_crawler("GPTBot/1.0"))
        self.assertTrue(is_crawler("ClaudeBot"))

    def test_switcher_saetter_cookie(self):
        r = choose_edition(path="/", query="edition=cy", country="DE", user_agent="Mozilla/5.0")
        self.assertEqual(r["location"], "/cy/")
        self.assertEqual(r["set_cookie"], "cy")

    def test_graekenland_og_cypern(self):
        self.assertEqual(choose_edition(path="/", country="GR")["location"], "/gr/")
        self.assertEqual(choose_edition(path="/", country="CY")["location"], "/cy/")

    def test_om_alias_er_301_maal(self):
        self.assertEqual(alias_target("/fr/om/"), "/fr/om-os/")
        self.assertEqual(alias_target("/at/about/"), "/at/om-os/")
        self.assertIsNone(alias_target("/de/"))
        self.assertEqual(choose_edition(path="/de/om/", country="DE")["action"], "pass")


if __name__ == "__main__":
    unittest.main()
