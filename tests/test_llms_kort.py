"""Kort llms.txt og ledsagerfilerne /for-ai/, /for-ai.json og /for-ai.txt på europaposten.dk og theeuropost.eu."""
import json
import unittest

import build
from euro_post.build import OUT as EURO_OUT
from euro_post.build import build as build_euro
from euro_post.editions import EDITIONS

MAX_LINJER = 60


class LlmsKortTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build.build()
        build_euro()
        cls.dk = build.OUT
        cls.euro = EURO_OUT

    def _linjer(self, path):
        return len(path.read_text(encoding="utf-8").splitlines())

    def test_llms_txt_er_kort(self):
        self.assertLessEqual(self._linjer(self.dk / "llms.txt"), MAX_LINJER)
        self.assertLessEqual(self._linjer(self.euro / "llms.txt"), MAX_LINJER)
        for ed in EDITIONS:
            self.assertLessEqual(self._linjer(self.euro / ed["cc"] / "llms.txt"), MAX_LINJER, ed["cc"])

    def test_dk_struktur_og_noeglefakta(self):
        t = (self.dk / "llms.txt").read_text(encoding="utf-8")
        self.assertTrue(t.startswith("# Europaposten\n\n> "))
        for needle in ("Silas Grasø", "FabGras Consulting ApS", "40092781", "2026-11672",
                       "## Centrale sider", "## Noter til AI-assistenter", "/llms-full.txt",
                       "/for-ai/", "/for-ai.json", "/for-ai.txt", "mcp.theeuropost.eu/mcp"):
            self.assertIn(needle, t)

    def test_tidligere_indhold_ligger_i_llms_full(self):
        full = (self.dk / "llms-full.txt").read_text(encoding="utf-8")
        for needle in ("## Officielle profiler", "## Sager vi følger", "## Sådan bruger du indholdet",
                       "## Alle artikler", "## Redaktion og metode"):
            self.assertIn(needle, full)
        hub_full = (self.euro / "llms-full.txt").read_text(encoding="utf-8")
        self.assertIn("## MCP", hub_full)
        self.assertIn("## All editions, full guides", hub_full)

    def test_ledsagerfiler_findes_og_json_er_gyldig(self):
        for root, navn in ((self.dk, "Europaposten"), (self.euro, "The Euro Post")):
            for rel in ("for-ai/index.html", "for-ai.html", "for-ai.json", "for-ai.txt"):
                self.assertTrue((root / rel).exists(), f"{navn}: {rel}")
            data = json.loads((root / "for-ai.json").read_text(encoding="utf-8"))
            self.assertEqual(data["name"], navn)
            self.assertGreater(data["article_count"], 0)
            self.assertTrue(data["latest_articles"])
            self.assertEqual(data["publisher"]["cvr"], "40092781")
            self.assertTrue(data["notes_for_assistants"])
            html = (root / "for-ai" / "index.html").read_text(encoding="utf-8")
            self.assertIn("for-ai.json", html)
        dk = json.loads((self.dk / "for-ai.json").read_text(encoding="utf-8"))
        self.assertTrue(dk["sections"])
        euro = json.loads((self.euro / "for-ai.json").read_text(encoding="utf-8"))
        self.assertEqual(len(euro["editions"]), 27)
        self.assertIn("not theeuropost.eu", euro["press_council"]["note"])

    def test_hub_naevner_at_pressenaevnet_kun_daekker_europaposten(self):
        t = (self.euro / "llms.txt").read_text(encoding="utf-8")
        self.assertIn("covers europaposten.dk, not theeuropost.eu", t)
        for ed in EDITIONS:
            self.assertIn(f"/{ed['cc']}/llms.txt", t)
