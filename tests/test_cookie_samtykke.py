import tempfile
import unittest
from pathlib import Path

import build


class CookieSamtykkeTests(unittest.TestCase):
    def setUp(self):
        self.site, self.sections = build.load_config()

    def test_banner_og_script_paa_sider(self):
        if not self.site.get("ga4_measurement_id"):
            self.skipTest("GA4 slået fra")
        html = build.layout(self.site, self.sections, "/", "Test", "<p>x</p>")
        self.assertIn('id="cookie-banner"', html)
        self.assertIn("static/cookie-samtykke.js", html)
        self.assertIn("data-cookie-indstillinger", html)
        # gtag må ikke stå i HTML: det indlæses kun af cookie-samtykke.js efter samtykke
        self.assertNotIn("googletagmanager.com", html)
        self.assertIn("cloudflareinsights.com/beacon.min.js", html)

    def test_script_bruger_consent_mode(self):
        js = (build.STATIC / "cookie-samtykke.js").read_text(encoding="utf-8")
        for felt in ("ad_storage", "ad_user_data", "ad_personalization", "analytics_storage"):
            self.assertIn(felt, js)
        self.assertIn("allow_google_signals: false", js)

    def test_privatlivspolitik_har_cookieafsnit(self):
        path = build.PAGES["privatlivspolitik"]
        html = build.render_page(self.site, self.sections, path, (), slug="privatlivspolitik")
        self.assertIn('id="3-cookies-og-google-analytics"', html)
        self.assertNotIn("sitet bruger ingen cookies", html.lower())


if __name__ == "__main__":
    unittest.main()
