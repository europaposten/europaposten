"""The Euro Post: GA4 on every page, loaded only after consent."""
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from euro_post import analytics, build as euro
from euro_post.editions import EDITION_BY_CC


NODE_TEST = r"""
const fs = require('fs');
const vm = require('vm');
const assert = require('assert');
const source = fs.readFileSync(process.argv[1], 'utf8');

function page(storage, choice) {
  if (choice) storage['euro-post-cookie-samtykke'] = JSON.stringify({valg: choice});
  const elements = {};
  const listeners = {};
  function el(name) {
    if (!elements[name]) elements[name] = {
      hidden: name === '#cookie-banner',
      addEventListener(type, fn) { listeners[name] = fn; },
      focus() {},
      querySelector(sel) { return el(sel); }
    };
    return elements[name];
  }
  const attrs = {'data-maale-id':'G-ZVME6JPMLM','data-edition':'de','data-language':'de'};
  const added = [];
  let reloads = 0;
  const document = {
    currentScript: {getAttribute: k => attrs[k] ?? null},
    documentElement: {lang:'de'},
    title: 'Test',
    cookie: '',
    getElementById: id => el('#' + id),
    querySelectorAll: sel => [el(sel)],
    createElement: () => ({}),
    head: {appendChild: s => added.push(s)}
  };
  const window = {
    localStorage: {
      getItem: k => storage[k] ?? null,
      setItem: (k,v) => { storage[k] = v; }
    },
    location: {href:'https://theeuropost.eu/de/',hostname:'theeuropost.eu',reload(){reloads++;}}
  };
  vm.runInNewContext(source, {window, document, encodeURIComponent, Date, JSON});
  return {
    window, document, added,
    hidden: () => el('#cookie-banner').hidden,
    click: name => listeners[name]({preventDefault() {}}),
    calls: () => Array.from(window.dataLayer || [], x => Array.from(x)),
    reloads: () => reloads
  };
}

const storage = {};
const first = page(storage);
assert.equal(first.hidden(), false);
assert.equal(first.added.length, 0);
assert.equal(first.calls().length, 0);

first.click('[data-cookie-accepter]');
assert.equal(first.hidden(), true);
assert.equal(first.added.length, 1);
assert.equal(first.added[0].src, 'https://www.googletagmanager.com/gtag/js?id=G-ZVME6JPMLM');
let calls = first.calls();
const config = calls.find(c => c[0] === 'config');
assert.equal(config[1], 'G-ZVME6JPMLM');
assert.equal(config[2].allow_google_signals, false);
assert.equal(config[2].allow_ad_personalization_signals, false);
assert.equal(config[2].send_page_view, false);
const consent = calls.filter(c => c[0] === 'consent');
assert.equal(consent[0][1], 'default');
for (const c of [consent[0]]) {
  assert.equal(c[2].ad_storage, 'denied');
  assert.equal(c[2].ad_user_data, 'denied');
  assert.equal(c[2].ad_personalization, 'denied');
}
assert.equal(consent[1][2].analytics_storage, 'granted');
const views = calls.filter(c => c[0] === 'event' && c[1] === 'page_view');
assert.equal(views.length, 1);
assert.equal(views[0][2].edition, 'de');
assert.equal(views[0][2].edition_language, 'de');

first.click('[data-cookie-accepter]');
assert.equal(first.calls().filter(c => c[0] === 'event' && c[1] === 'page_view').length, 1);
assert.equal(first.added.length, 1);

const returning = page(storage);
assert.equal(returning.added.length, 1);
assert.equal(returning.hidden(), true);
returning.document.cookie = '_ga=123';
returning.click('[data-cookie-indstillinger]');
assert.equal(returning.hidden(), false);
returning.click('[data-cookie-afvis]');
assert.equal(returning.window['ga-disable-G-ZVME6JPMLM'], true);
assert.match(returning.document.cookie, /_ga=; expires=/);
assert.equal(returning.reloads(), 1);

const rejected = page(storage);
assert.equal(rejected.added.length, 0);
assert.equal(rejected.calls().length, 0);
assert.equal(rejected.hidden(), true);

const fresh = page({});
fresh.click('[data-cookie-afvis]');
assert.equal(fresh.added.length, 0);
assert.equal(fresh.calls().length, 0);
"""


class EuroPostAnalyticsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.old_out = euro.OUT
        cls.out = Path(cls.tmp.name) / "site"
        try:
            euro.OUT = cls.out
            euro.build()
        finally:
            euro.OUT = cls.old_out

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_alle_sider_har_samtykkebanner(self):
        count = 0
        for path in self.out.rglob("*.html"):
            rel = path.relative_to(self.out)
            if rel.parts[0] == "static":
                continue
            text = path.read_text(encoding="utf-8")
            if '<meta http-equiv="refresh"' in text:
                # Omdirigeringer måles på målsiden.
                self.assertNotIn("euro-post-analytics", text, str(rel))
                continue
            count += 1
            with self.subTest(page=str(rel)):
                tags = re.findall(r'<script src="/static/euro-post-analytics(?:\.[0-9a-f]{8})?\.js"[^>]*><\/script>', text)
                self.assertEqual(len(tags), 1)
                tag = tags[0]
                self.assertIn('data-maale-id="G-ZVME6JPMLM"', tag)
                self.assertNotIn("googletagmanager.com", text)
                self.assertNotIn("G-W2JNBDCNEM", text)
                self.assertEqual(text.count('id="cookie-banner"'), 1)
                self.assertIn('id="cookie-banner-titel"', text)
                self.assertRegex(text, r'id="cookie-banner"[^>]* hidden>')
                self.assertIn("data-cookie-indstillinger", text)
                self.assertIn("data-cookie-accepter", text)
                self.assertIn("data-cookie-afvis", text)
                lang = re.search(r'<html lang="([^"]+)"', text).group(1)
                self.assertIn(f'data-language="{lang}"', tag)
                if len(rel.parts) > 1 and rel.parts[0] in EDITION_BY_CC:
                    code = rel.parts[0]
                elif str(rel) == "404.html":
                    code = None
                else:
                    code = "hub"
                if code:
                    self.assertIn(f'data-edition="{code}"', tag)
        self.assertGreater(count, 27)
        self.assertTrue((self.out / "static" / "euro-post-analytics.js").is_file())

    def test_privatlivspolitik_beskriver_google_analytics(self):
        pages = [("en", self.out / "privacy" / "index.html")]
        pages += [(ed["lang"], self.out / cc / "privatlivspolitik" / "index.html")
                  for cc, ed in EDITION_BY_CC.items()]
        for lang, path in pages:
            with self.subTest(page=str(path)):
                text = path.read_text(encoding="utf-8")
                self.assertIn('id="google-analytics"', text)
                self.assertIn("Google Analytics 4", analytics.STRINGS[lang]["privacy"])

    @unittest.skipUnless(shutil.which("node"), "Node.js mangler")
    def test_samtykke_og_sidevisning(self):
        script = Path(__file__).resolve().parent.parent / "static" / "euro-post-analytics.js"
        result = subprocess.run(
            ["node", "-e", NODE_TEST, str(script)],
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
