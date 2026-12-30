"""Sidehovedet har ingen toplinje: søgeikon, logo og menu. Dato, arkiv, om os, RSS og udgavevalg ligger i menuen."""
import unittest

import build
from euro_post import render
from euro_post.editions import EDITIONS


class SidehovedEuroPost(unittest.TestCase):
    def test_ingen_toplinje_og_menu_paa_alle_udgaver(self):
        for ed in EDITIONS:
            html = render.layout(ed, "", ed["name"], "<p>x</p>")
            self.assertNotIn('class="topbar', html, ed["cc"])
            self.assertIn('<details class="site-menu" data-site-menu>', html, ed["cc"])
            self.assertIn('class="header-icon header-search"', html, ed["cc"])
            self.assertIn('id="edition-switcher-menu"', html, ed["cc"])
            self.assertIn('id="edition-switcher-footer"', html, ed["cc"])
            self.assertIn('href="arkiv/"', html, ed["cc"])
            self.assertIn('href="rss.xml"', html, ed["cc"])
            self.assertIn('site-menu.js', html, ed["cc"])

    def test_hub_har_menu(self):
        html = render.layout(EDITIONS[0], "/", "The Euro Post", "<p>x</p>", is_hub=True)
        self.assertNotIn('class="topbar', html)
        self.assertIn('data-site-menu', html)
        self.assertIn('id="edition-switcher-footer"', html)


class SidehovedEuropaposten(unittest.TestCase):
    def test_ingen_toplinje(self):
        site = {"navn": "Europaposten", "undertitel": "Europa set fra Danmark", "base_url": "https://europaposten.dk",
                "beskrivelse": "Test.", "kontakt_email": "redaktion@europaposten.dk", "sprog": "da"}
        html = build.layout(site, {"politik": "Politik"}, "../", "Test", "<p>Hej</p>")
        self.assertNotIn('class="topbar', html)
        self.assertIn('href="../soeg/"', html)
        self.assertIn('data-site-menu', html)
        self.assertIn('href="../arkiv/"', html)
        self.assertIn('href="../rss.xml"', html)


if __name__ == "__main__":
    unittest.main()
