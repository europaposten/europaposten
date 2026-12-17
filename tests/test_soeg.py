"""Søgeside, søgeindeks og web-app-manifest."""
import datetime as dt
import json
import unittest
from types import SimpleNamespace

import build

SITE = {"navn": "Europaposten", "undertitel": "Europa set fra Danmark", "base_url": "https://europaposten.dk", "beskrivelse": "Test.",
        "seo_undertitel": "EU-nyheder med dansk vinkel", "redaktoer": "Silas Grasø",
        "kontakt_email": "redaktion@europaposten.dk", "sprog": "da"}
SEKTIONER = {"politik": "Politik"}


def _artikel(titel, slug, sager=()):
    return SimpleNamespace(title=titel, url=f"artikler/{slug}/", summary="Manchet om sagen.",
                           kicker="Europa-Parlamentet", section_name="Politik", type_name="Nyhed",
                           date=dt.datetime(2026, 12, 17, 8, 0), sager=list(sager))


class SoegTests(unittest.TestCase):
    def test_soegeindeks_er_gyldig_json(self):
        arts = [_artikel("Ti MEP'er stemte for aftalen", "mep-aftale", ["forsvar-droner"])]
        data = json.loads(build.render_search_index(SITE, SEKTIONER, arts))
        self.assertEqual(len(data["artikler"]), 1)
        a = data["artikler"][0]
        self.assertEqual(a["t"], "Ti MEP'er stemte for aftalen")
        self.assertEqual(a["u"], "artikler/mep-aftale/")
        self.assertIn("Forsvar og droner", a["g"])
        self.assertEqual(a["d"], "17. december 2026")

    def test_soegeside_har_formular_og_noindex(self):
        html = build.render_search(SITE, SEKTIONER, [_artikel("En artikel", "en-artikel")])
        self.assertIn('id="soeg-form"', html)
        self.assertIn('data-index="../soeg-data.json"', html)
        self.assertIn('<meta name="robots" content="noindex, follow">', html)
        self.assertIn('src="../static/soeg.js"', html)
        self.assertIn('href="../soeg/"', html)  # Søg i topbaren

    def test_alle_sider_linker_til_manifest(self):
        html = build.layout(SITE, SEKTIONER, "../", "Test", "<p>Hej</p>")
        self.assertIn('<link rel="manifest" href="../manifest.webmanifest">', html)
        self.assertIn('<meta name="theme-color" content="#ffffff">', html)

    def test_manifest(self):
        m = json.loads(build.render_manifest(SITE))
        self.assertEqual(m["name"], "Europaposten")
        self.assertEqual(m["start_url"], "/")
        self.assertEqual(m["scope"], "/")
        self.assertEqual(m["icons"][0]["src"], "/static/logo-512.png")


if __name__ == "__main__":
    unittest.main()
