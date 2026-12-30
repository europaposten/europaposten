import json, pathlib, unittest
ROOT=pathlib.Path(__file__).resolve().parent.parent
class ParitetTest(unittest.TestCase):
 def test_i18n_noegler(self):
  from euro_post.i18n import REQUIRED_KEYS, languages, load_strings
  for k in ('share','read_aloud','search_no_results'):
   self.assertIn(k,REQUIRED_KEYS)
  for lang in languages():
   s=load_strings(lang)
   for k in ('share','link_copied','read_aloud','stop_reading'):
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
   self.assertTrue((out/cc/'404.html').exists())
   art=next((out/cc/'artikler').glob('*/index.html')).read_text()
   self.assertIn('article-tools',art); self.assertRegex(art, r'euro-artikel(?:\.[0-9a-f]{8})?\.js')
if __name__=='__main__': unittest.main()
