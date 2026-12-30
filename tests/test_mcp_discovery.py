"""Discovery-filer til MCP Registry, Smithery og PulseMCP."""
import json
import unittest
from pathlib import Path

import build
from euro_post.build import OUT as EURO_OUT
from euro_post.build import build as build_euro
from mcp_discovery import SERVER_NAME, official_server_card, smithery_server_card

ROOT = Path(__file__).resolve().parent.parent


class McpDiscoveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build.build()
        build_euro()
        cls.dk = build.OUT
        cls.euro = EURO_OUT

    def test_server_json_namespace(self):
        data = json.loads((ROOT / "server.json").read_text(encoding="utf-8"))
        self.assertEqual(data["name"], SERVER_NAME)
        self.assertEqual(data["remotes"][0]["url"], "https://mcp.theeuropost.eu/mcp")

    def test_well_known_on_both_sites(self):
        for root, publisher in ((self.euro, "theeuropost.eu"), (self.dk, "europaposten.dk")):
            catalog = json.loads((root / ".well-known" / "ai-catalog.json").read_text(encoding="utf-8"))
            self.assertEqual(catalog["specVersion"], "1.0")
            self.assertEqual(catalog["entries"][0]["type"], "application/mcp-server-card+json")
            self.assertIn(publisher, catalog["entries"][0]["identifier"])
            smithery = json.loads((root / ".well-known" / "mcp" / "server-card.json").read_text(encoding="utf-8"))
            self.assertEqual(smithery["serverInfo"]["name"], "The Euro Post")
            self.assertFalse(smithery["authentication"]["required"])
            self.assertEqual(len(smithery["tools"]), 6)
            card = json.loads((root / "mcp" / "server-card.json").read_text(encoding="utf-8"))
            self.assertEqual(card["name"], SERVER_NAME)
            self.assertEqual(card, official_server_card())
            self.assertEqual(smithery, smithery_server_card())

    def test_smithery_yaml_points_at_live_endpoint(self):
        text = (ROOT / "smithery.yaml").read_text(encoding="utf-8")
        self.assertIn("https://mcp.theeuropost.eu/mcp", text)
        self.assertIn("streamable-http", text)
