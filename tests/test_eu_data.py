"""R2-sync, fallback-grafer og indlejring af EU-datagrafer."""
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import build
import sync_eu_data


class SyncEuDataTests(unittest.TestCase):
    def test_uden_r2_nøgler_afslutter_pænt(self):
        env = os.environ.copy()
        for name in sync_eu_data.REQUIRED:
            env.pop(name, None)
        fallback = ROOT / "static" / "data" / "eu-platform" / "charts" / "dk_hicp_vs_eu.json"
        før = fallback.read_text(encoding="utf-8")
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "sync_eu_data.py")],
            cwd=str(ROOT), env=env, capture_output=True, text=True, check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Springer R2-sync over", proc.stdout)
        self.assertEqual(fallback.read_text(encoding="utf-8"), før)

    def test_list_xml_læser_nøgler_og_token(self):
        xml = b"""<?xml version="1.0"?>
        <ListBucketResult xmlns="http://s3.amazonaws.com/doc/2006-03-01/">
          <IsTruncated>true</IsTruncated>
          <NextContinuationToken>abc</NextContinuationToken>
          <Contents><Key>exports/europaposten/charts/dk_hicp_vs_eu.json</Key></Contents>
          <Contents><Key>exports/europaposten/news_signals.md</Key></Contents>
        </ListBucketResult>"""
        keys, token = sync_eu_data.parse_list_xml(xml)
        self.assertEqual(token, "abc")
        self.assertIn("exports/europaposten/charts/dk_hicp_vs_eu.json", keys)

    def test_afviser_sti_uden_for_prefix(self):
        self.assertIsNone(sync_eu_data.safe_relative("exports/europaposten/", "other/file.json"))
        self.assertIsNone(sync_eu_data.safe_relative("exports/europaposten/", "exports/europaposten/../secret.json"))
        self.assertEqual(
            sync_eu_data.safe_relative("exports/europaposten/", "exports/europaposten/charts/a.json"),
            "charts/a.json",
        )

    def test_sigv4_sætter_authorization(self):
        headers = sync_eu_data.sigv4_headers(
            "GET",
            "https://example.r2.cloudflarestorage.com/eu-data-lake/exports/europaposten/news_signals.md",
            "AKIAEXAMPLE",
            "secret",
        )
        self.assertTrue(headers["Authorization"].startswith("AWS4-HMAC-SHA256 Credential=AKIAEXAMPLE/"))
        self.assertIn("SignedHeaders=host;x-amz-content-sha256;x-amz-date", headers["Authorization"])


class EuDataSiteTests(unittest.TestCase):
    def test_fallback_grafpakker_matcher_platformens_skema(self):
        mappe = ROOT / "static" / "data" / "eu-platform"
        manifest = json.loads((mappe / "manifest.json").read_text(encoding="utf-8"))
        self.assertTrue(manifest["files"])
        for rel in manifest["files"]:
            pack = json.loads((mappe / rel).read_text(encoding="utf-8"))
            self.assertTrue(pack["source_line"])
            self.assertTrue(pack["updated_at"])
            self.assertIn("DK", pack["series"])
            self.assertIn("EU27_2020", pack["series"])
            self.assertGreaterEqual(len(pack["series"]["DK"]), 12)

    def test_markdown_indsætter_graf_snippet(self):
        html = build.markdown(
            'Tekst før.\n\n<div class="eu-data-chart" data-src="/data/eu-platform/charts/dk_hicp_vs_eu.json"></div>\n\nTekst efter.'
        )
        self.assertIn('<div class="eu-data-chart" data-src="/data/eu-platform/charts/dk_hicp_vs_eu.json"></div>', html)
        self.assertNotIn("&lt;div class=", html)

    def test_markdown_afviser_fremmed_graf_sti(self):
        html = build.markdown('<div class="eu-data-chart" data-src="https://evil.example/x.json"></div>')
        self.assertNotIn('<div class="eu-data-chart"', html)
        self.assertIn("&lt;div", html)
        self.assertIn("evil.example", html)

    def test_dataside_og_build_kopierer_grafpakker(self):
        html = build.render_page(*build.load_config(), build.PAGES["data"], (), slug="data")
        self.assertIn("eu-data-board", html)
        self.assertIn("static/js/eu-data-charts.js", html)
        self.assertIn("static/eu-data-charts.css", html)
        self.assertIn("/data/eu-platform/charts/dk_hicp_vs_eu.json", html)
        self.assertTrue((ROOT / "static" / "js" / "eu-data-charts.js").exists())
        self.assertTrue((ROOT / "docs" / "eu-data-signals" / "news_signals.md").exists())


if __name__ == "__main__":
    unittest.main()
