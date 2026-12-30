"""Paritet med europaposten.dk: soegning, deling, laes op, nyhedsbrev, 404."""
import json, pathlib, unittest
ROOT=pathlib.Path(__file__).resolve().parent.parent
class ParitetTest(unittest.TestCase):
 def test_i18n_noegler(self):
  from euro_post.i18n import REQUIRED_KEYS, languages, load_strings
  for k in ('share','read_aloud','newsletter','search_no_results'):
   self.assertIn(k,REQUIRED_KEYS)
  for lang in languages():
   s=load_strings(lang)
   for k in ('share','link_copied','read_aloud','stop_reading','newsletter','newsletter_text'):
    self.assertTrue(s[k],(lang,k))
 def test_static_js(self):
  for f in ('euro-soeg.js','euro-artikel.js'):
   self.assertTrue((ROOT/'static'/f).exists(),f)
  self.assertIn('speechSynthesis',(ROOT/'static/euro-artikel.js').read_text())
  self.assertIn('navigator.share',(ROOT/'static/euro-artikel.js').read_text())
 def test_build_output(self):
  out=ROOT/'public-euro-post'
  if not out.exists(): self.skipTest('ikke bygget')
  for cc in ('de','fr','dk'):
   self.assertIn('soeg-form',(out/cc/'soeg/index.html').read_text())
   self.assertTrue(json.loads((out/cc/'soeg-data.json').read_text()))
   self.assertTrue((out/cc/'nyhedsbrev/index.html').exists())
   self.assertTrue((out/cc/'404.html').exists())
   self.assertIn('nyhedsbrev/',(out/cc/'sitemap.xml').read_text())
   art=next((out/cc/'artikler').glob('*/index.html')).read_text()
   self.assertIn('article-tools',art); self.assertIn('euro-artikel.js',art)
   self.assertIn('nyhedsbrev/',art)  # footer-link
if __name__=='__main__': unittest.main()
