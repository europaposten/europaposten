#!/usr/bin/env python3
"""Klar Tale (løsning 1): kun /klar-tale/ og egne URL'er.

Klar Tale-artikler må ikke dukke op på forsiden, i arkivet, på
kategori-lister eller i hoved-RSS'en. Markeringen er type/sektion
'klar-tale' eller slug 'klar-tale-*'. Kør: python3 -m unittest discover -s tests
"""
import datetime
import os
import sys
import unittest
from types import SimpleNamespace

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import build  # noqa: E402


def _a(slug="almindelig-artikel", type="nyhed", section="politik"):
    return SimpleNamespace(slug=slug, type=type, section=section,
                           title=slug, url="artikel/" + slug + "/",
                           summary="Resumé.",
                           date=datetime.datetime(2026, 12, 19, 8, 0))


class TestErKlarTale(unittest.TestCase):
    def test_type(self):
        self.assertTrue(build.er_klar_tale(_a(type="klar-tale")))

    def test_sektion(self):
        self.assertTrue(build.er_klar_tale(_a(section="klar-tale")))

    def test_slug(self):
        self.assertTrue(build.er_klar_tale(_a(slug="klar-tale-ugen-i-eu")))

    def test_almindelig(self):
        self.assertFalse(build.er_klar_tale(_a()))
        self.assertFalse(build.er_klar_tale(_a(slug="klar-tale")))

    def test_uden_klar_tale(self):
        arts = [_a(slug="a"), _a(type="klar-tale"), _a(slug="b"),
                _a(section="klar-tale"), _a(slug="klar-tale-c")]
        self.assertEqual([a.slug for a in build.uden_klar_tale(arts)],
                         ["a", "b"])

    def test_klar_tale_liste_bevares(self):
        arts = [_a(slug="almindelig"), _a(slug="klar-tale-x")]
        html = build.klar_tale_list(arts, "../")
        self.assertIn("klar-tale-x", html)
        self.assertNotIn("almindelig", html)


if __name__ == "__main__":
    unittest.main()
