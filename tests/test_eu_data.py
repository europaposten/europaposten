"""R2-sync, fallback-grafer og indlejring af EU-datagrafer."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import build
import sync_eu_data

FIXTURES = ROOT / "tests" / "fixtures" / "eu-data"


def _fixture(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


class SyncEuDataTests(unittest.TestCase):
    def test_uden_r2_nøgler_afslutter_pænt(self):
        env = os.environ.copy()
        for name in sync_eu_data.REQUIRED:
            env.pop(name, None)
        env["EU_DATA_SKIP_PREVIEW"] = "1"
        fallback = ROOT / "static" / "data" / "eu-platform" / "charts" / "dk_hicp_vs_eu.json"
        pack = ROOT / "static" / "data" / "eu-platform" / "packs" / "ted.json"
        før = fallback.read_text(encoding="utf-8")
        pack_før = pack.read_text(encoding="utf-8")
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "sync_eu_data.py")],
            cwd=str(ROOT), env=env, capture_output=True, text=True, check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Springer R2-sync over", proc.stdout)
        self.assertIn("Springer preview-API over", proc.stdout)
        self.assertEqual(fallback.read_text(encoding="utf-8"), før)
        self.assertEqual(pack.read_text(encoding="utf-8"), pack_før)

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

    def test_bygger_energipakke_fra_gold_skema(self):
        energy = sync_eu_data.build_energy_pack(_fixture("eu_energy_flows.json"))
        self.assertEqual(energy["pack_id"], "energy")
        self.assertEqual(energy["kpis"]["latest_period"], "2026-12-20T23:45:00Z")
        self.assertIn("DE_to_DK", energy["series"])
        latest_de = [row for row in energy["latest"] if row["direction_id"] == "DE_to_DK"]
        self.assertEqual(len(latest_de), 2)
        summed = next(point for point in energy["series"]["DE_to_DK"] if point["period"] == "2026-12-20T23:45:00Z")
        self.assertEqual(summed["n"], 2)
        self.assertAlmostEqual(summed["value"], 1523.839)
        self.assertIn("CC BY 4.0", energy["source_line"])
        mixed = _fixture("eu_energy_flows.json")
        mixed["meta"] = {"attribution": "ENTSO-E Transparency Platform, load_forecast_da, CC BY 4.0, accessed 2026-12-21."}
        mixed_pack = sync_eu_data.build_energy_pack(mixed)
        self.assertIn("physical_flows", mixed_pack["source_line"])
        self.assertNotIn("load_forecast_da", mixed_pack["source_line"])

    def test_bygger_ted_lobby_og_sanktionspakker_fra_gold_skema(self):
        ted = sync_eu_data.build_ted_pack(_fixture("ted_dk_eu_tenders.json"), _fixture("ted_procurement_summary.json"))
        self.assertEqual(ted["pack_id"], "ted")
        self.assertEqual(ted["kpis"]["danish_notice_count"], 3)
        self.assertTrue(ted["notices"][0]["is_danish"])
        self.assertIn("notice_id", ted["notices"][0])
        self.assertTrue(ted["source_line"])

        lobby = sync_eu_data.build_lobby_pack(_fixture("eu_lobby_register_summary.json"))
        self.assertEqual(lobby["kpis"]["danish_organisation_count"], 3)
        self.assertEqual(lobby["danish"][0]["name"], "Dansk Industri")
        self.assertEqual(lobby["top_eu"][0]["name"], "Google")
        self.assertTrue(lobby["source_line"])

        sanctions = sync_eu_data.build_sanctions_pack(_fixture("eu_sanctions_summary.json"))
        self.assertEqual(sanctions["kpis"]["listing_count"], 8)
        ukr = next(item for item in sanctions["regimes"] if item["programme"] == "UKR")
        self.assertEqual(ukr["listing_count"], 2)
        self.assertEqual(ukr["entity_recent_90d"]["person"], 1)
        self.assertTrue(sanctions["source_line"])

    def test_news_signals_afviser_html_og_tom_fil(self):
        self.assertFalse(sync_eu_data.looks_like_signals_markdown(""))
        self.assertFalse(sync_eu_data.looks_like_signals_markdown("<html>fejl</html>"))
        self.assertTrue(sync_eu_data.looks_like_signals_markdown("# Nyhedstips til Europaposten\n\nKilde: TED.\n"))

    def test_valgfri_gold_filer_maa_mangle(self):
        hicp = (ROOT / "static" / "data" / "eu-platform" / "charts" / "dk_hicp_vs_eu.json").read_bytes()
        jobs = (ROOT / "static" / "data" / "eu-platform" / "charts" / "dk_unemployment_vs_eu.json").read_bytes()
        listed = [
            "exports/europaposten/charts/dk_hicp_vs_eu.json",
            "exports/europaposten/charts/dk_unemployment_vs_eu.json",
        ]

        def fake_list(*_args, **_kwargs):
            return listed

        def fake_get(url, *_args, **_kwargs):
            if url.endswith("charts/dk_hicp_vs_eu.json"):
                return hicp
            if url.endswith("charts/dk_unemployment_vs_eu.json"):
                return jobs
            raise RuntimeError(f"R2 GET fejlede (404) for {url}: missing")

        def fake_optional(url, *_args, **_kwargs):
            try:
                return fake_get(url)
            except RuntimeError:
                return None

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            json_dir = tmp_path / "eu-platform"
            pack_dir = json_dir / "packs"
            signals = tmp_path / "news_signals.md"
            json_dir.mkdir()
            (json_dir / "charts").mkdir()
            pack_dir.mkdir()
            (json_dir / "charts" / "dk_hicp_vs_eu.json").write_bytes(hicp)
            (json_dir / "charts" / "dk_unemployment_vs_eu.json").write_bytes(jobs)
            fallback_pack = (ROOT / "static" / "data" / "eu-platform" / "packs" / "ted.json").read_text(encoding="utf-8")
            (pack_dir / "ted.json").write_text(fallback_pack, encoding="utf-8")
            signals.write_text("# Nyhedstips\n\nKilde: committed.\n", encoding="utf-8")
            with patch.object(sync_eu_data, "JSON_DIR", json_dir), \
                    patch.object(sync_eu_data, "PACK_DIR", pack_dir), \
                    patch.object(sync_eu_data, "SIGNALS_PATH", signals), \
                    patch.object(sync_eu_data, "ROOT", tmp_path), \
                    patch.object(sync_eu_data, "list_keys", fake_list), \
                    patch.object(sync_eu_data, "signed_get", fake_get), \
                    patch.object(sync_eu_data, "signed_get_optional", fake_optional):
                kode = sync_eu_data.sync(
                    {
                        "R2_ENDPOINT": "https://example.r2.cloudflarestorage.com",
                        "R2_BUCKET": "eu-data-lake",
                        "R2_ACCESS_KEY_ID": "AKIAEXAMPLE",
                        "R2_SECRET_ACCESS_KEY": "secret",
                    },
                    "exports/europaposten/",
                )
            self.assertEqual(kode, 0)
            self.assertEqual((pack_dir / "ted.json").read_text(encoding="utf-8"), fallback_pack)
            self.assertIn("committed", signals.read_text(encoding="utf-8"))
            manifest = json.loads((json_dir / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["files"], [
                "charts/dk_hicp_vs_eu.json",
                "charts/dk_unemployment_vs_eu.json",
            ])
            self.assertIn("packs/ted.json", manifest["packs"])

    def test_henter_gold_marts_og_news_signals(self):
        hicp = (ROOT / "static" / "data" / "eu-platform" / "charts" / "dk_hicp_vs_eu.json").read_bytes()
        jobs = (ROOT / "static" / "data" / "eu-platform" / "charts" / "dk_unemployment_vs_eu.json").read_bytes()
        payloads = {
            "exports/europaposten/charts/dk_hicp_vs_eu.json": hicp,
            "exports/europaposten/charts/dk_unemployment_vs_eu.json": jobs,
            "exports/europaposten/news_signals.md": "# Nyhedstips til Europaposten\n\nOpdateret fra R2.\n\nKilde: TED.\n".encode("utf-8"),
            "gold/ted_dk_eu_tenders.json": (FIXTURES / "ted_dk_eu_tenders.json").read_bytes(),
            "gold/ted_procurement_summary.json": (FIXTURES / "ted_procurement_summary.json").read_bytes(),
            "gold/eu_lobby_register_summary.json": (FIXTURES / "eu_lobby_register_summary.json").read_bytes(),
            "gold/eu_sanctions_summary.json": (FIXTURES / "eu_sanctions_summary.json").read_bytes(),
            "gold/eu_energy_flows.json": (FIXTURES / "eu_energy_flows.json").read_bytes(),
        }

        def fake_list(*_args, **_kwargs):
            return [
                "exports/europaposten/charts/dk_hicp_vs_eu.json",
                "exports/europaposten/charts/dk_unemployment_vs_eu.json",
                "exports/europaposten/news_signals.md",
            ]

        def fake_get(url, *_args, **_kwargs):
            for key, payload in payloads.items():
                if url.endswith(key):
                    return payload
            raise RuntimeError(f"R2 GET fejlede (404) for {url}: missing")

        def fake_optional(url, *_args, **_kwargs):
            try:
                return fake_get(url)
            except RuntimeError:
                return None

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            json_dir = tmp_path / "eu-platform"
            pack_dir = json_dir / "packs"
            signals = tmp_path / "news_signals.md"
            json_dir.mkdir()
            pack_dir.mkdir()
            signals.write_text("# gammel\n", encoding="utf-8")
            with patch.object(sync_eu_data, "JSON_DIR", json_dir), \
                    patch.object(sync_eu_data, "PACK_DIR", pack_dir), \
                    patch.object(sync_eu_data, "SIGNALS_PATH", signals), \
                    patch.object(sync_eu_data, "ROOT", tmp_path), \
                    patch.object(sync_eu_data, "list_keys", fake_list), \
                    patch.object(sync_eu_data, "signed_get", fake_get), \
                    patch.object(sync_eu_data, "signed_get_optional", fake_optional):
                kode = sync_eu_data.sync(
                    {
                        "R2_ENDPOINT": "https://example.r2.cloudflarestorage.com",
                        "R2_BUCKET": "eu-data-lake",
                        "R2_ACCESS_KEY_ID": "AKIAEXAMPLE",
                        "R2_SECRET_ACCESS_KEY": "secret",
                    },
                    "exports/europaposten/",
                )
            self.assertEqual(kode, 0)
            self.assertIn("Opdateret fra R2", signals.read_text(encoding="utf-8"))
            ted = json.loads((pack_dir / "ted.json").read_text(encoding="utf-8"))
            lobby = json.loads((pack_dir / "lobby.json").read_text(encoding="utf-8"))
            sanctions = json.loads((pack_dir / "sanctions.json").read_text(encoding="utf-8"))
            self.assertEqual(ted["kpis"]["danish_notice_count"], 3)
            self.assertEqual(lobby["kpis"]["danish_organisation_count"], 3)
            self.assertEqual(sanctions["kpis"]["regime_count"], 6)
            energy = json.loads((pack_dir / "energy.json").read_text(encoding="utf-8"))
            self.assertEqual(energy["kpis"]["latest_period"], "2026-12-20T23:45:00Z")
            self.assertIn("DE_to_DK", energy["series"])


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

    def test_fallback_datapakker_har_kilde_og_nøgletal(self):
        mappe = ROOT / "static" / "data" / "eu-platform"
        manifest = json.loads((mappe / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["packs"], [
            "packs/energy.json",
            "packs/ted.json",
            "packs/lobby.json",
            "packs/sanctions.json",
        ])
        energy = json.loads((mappe / "packs" / "energy.json").read_text(encoding="utf-8"))
        ted = json.loads((mappe / "packs" / "ted.json").read_text(encoding="utf-8"))
        lobby = json.loads((mappe / "packs" / "lobby.json").read_text(encoding="utf-8"))
        sanctions = json.loads((mappe / "packs" / "sanctions.json").read_text(encoding="utf-8"))
        self.assertTrue(energy["source_line"] and energy["series"] and energy["latest"])
        self.assertTrue(ted["source_line"] and ted["notices"] and ted["kpis"]["danish_notice_count"])
        self.assertTrue(lobby["source_line"] and lobby["danish"] and lobby["top_eu"])
        self.assertTrue(sanctions["source_line"] and sanctions["regimes"])
        self.assertIn("DE_to_DK", energy["series"])
        self.assertIn("notice_id", ted["notices"][0])
        self.assertIn("organisation_id", lobby["danish"][0])
        self.assertIn("listing_count", sanctions["regimes"][0])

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

    def test_markdown_indsætter_datapakke(self):
        html = build.markdown(
            '<div class="eu-data-pack" data-eu-data-pack="ted" data-src="/data/eu-platform/packs/ted.json"></div>'
        )
        self.assertIn('data-eu-data-pack="ted"', html)
        self.assertIn("/data/eu-platform/packs/ted.json", html)
        energy_html = build.markdown(
            '<div class="eu-data-pack" data-eu-data-pack="energy" data-src="/data/eu-platform/packs/energy.json"></div>'
        )
        self.assertIn('data-eu-data-pack="energy"', energy_html)
        fremmed = build.markdown(
            '<div class="eu-data-pack" data-eu-data-pack="ted" data-src="https://evil.example/ted.json"></div>'
        )
        self.assertNotIn('data-eu-data-pack="ted"', fremmed)

    def test_dataside_og_build_kopierer_grafpakker(self):
        html = build.render_page(*build.load_config(), build.PAGES["data"], (), slug="data")
        self.assertIn("eu-data-board", html)
        self.assertIn("static/js/eu-data-charts.js", html)
        self.assertIn("static/js/eu-data-packs.js", html)
        self.assertIn("static/eu-data-charts.css", html)
        self.assertIn("/data/eu-platform/charts/dk_hicp_vs_eu.json", html)
        self.assertIn("EU-udbud i Danmark (TED)", html)
        self.assertIn("Danske organisationer i EU", html)
        self.assertIn("EU-sanktioner", html)
        self.assertIn("Elstrømme over Danmarks grænser", html)
        self.assertIn("https://api.europaposten.dk", html)
        self.assertIn('data-eu-data-pack="energy"', html)
        self.assertIn('data-eu-data-pack="ted"', html)
        self.assertIn('data-eu-data-pack="lobby"', html)
        self.assertIn('data-eu-data-pack="sanctions"', html)
        self.assertTrue((ROOT / "static" / "js" / "eu-data-charts.js").exists())
        self.assertTrue((ROOT / "static" / "js" / "eu-data-packs.js").exists())
        self.assertTrue((ROOT / "docs" / "eu-data-signals" / "news_signals.md").exists())


if __name__ == "__main__":
    unittest.main()
