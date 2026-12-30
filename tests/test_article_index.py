"""Maskinlæsbare artikelindeks til MCP-serveren."""
import json
import unittest

import build
from euro_post.build import OUT as EURO_OUT
from euro_post.build import build as build_euro
from euro_post.editions import EDITIONS


class ArticleIndexTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build.build()
        build_euro()
        cls.dk = build.OUT
        cls.euro = EURO_OUT

    def test_euro_combined_and_edition_indexes(self):
        combined = json.loads((self.euro / "api" / "articles.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(combined["count"], 1)
        self.assertEqual(combined["count"], len(combined["articles"]))
        needed = {"title", "summary", "lang", "country", "edition", "date", "section", "scope", "story", "canonical", "sources"}
        for article in combined["articles"][:20]:
            self.assertTrue(needed.issubset(article), article.get("slug"))
            self.assertTrue(article["canonical"].startswith("https://"))
        editions = json.loads((self.euro / "api" / "editions.json").read_text(encoding="utf-8"))
        self.assertEqual(len(editions["editions"]), 27)
        for ed in EDITIONS:
            path = self.euro / ed["cc"] / "articles.json"
            data = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(data["cc"], ed["cc"])
            self.assertEqual(data["edition"], ed["name"])

    def test_full_article_json_has_body_and_canonical(self):
        de = json.loads((self.euro / "de" / "articles.json").read_text(encoding="utf-8"))
        self.assertTrue(de["articles"])
        slug = de["articles"][0]["slug"]
        full = json.loads((self.euro / "api" / "article" / "de" / f"{slug}.json").read_text(encoding="utf-8"))
        self.assertTrue(full["body"])
        self.assertTrue(full["canonical"].startswith("https://theeuropost.eu/de/artikler/"))
        self.assertTrue(full["sources"])

    def test_dk_index_uses_europaposten_canonical(self):
        data = json.loads((self.dk / "api" / "articles.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(data["count"], 1)
        first = data["articles"][0]
        self.assertTrue(first["canonical"].startswith("https://europaposten.dk/"))
        slug = first["slug"]
        full = json.loads((self.dk / "api" / "article" / f"{slug}.json").read_text(encoding="utf-8"))
        self.assertEqual(full["canonical"], first["canonical"])
        self.assertTrue(full["body"])

    def test_mcp_pages_and_llms(self):
        hub = (self.euro / "mcp" / "index.html").read_text(encoding="utf-8")
        self.assertIn("https://mcp.theeuropost.eu/mcp", hub)
        self.assertIn("ChatGPT", hub)
        dk = (self.dk / "mcp" / "index.html").read_text(encoding="utf-8")
        self.assertIn("https://mcp.theeuropost.eu/mcp", dk)
        self.assertIn("mcp.theeuropost.eu/mcp", (self.euro / "llms.txt").read_text(encoding="utf-8"))
        self.assertIn("mcp.theeuropost.eu/mcp", (self.dk / "llms.txt").read_text(encoding="utf-8"))
        self.assertIn("/mcp/", (self.euro / "sitemap-hub.xml").read_text(encoding="utf-8"))
