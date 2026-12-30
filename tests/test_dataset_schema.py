import json
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import build  # noqa: E402


def _datasets(html):
    ud = []

    def walk(o):
        if isinstance(o, dict):
            t = o.get("@type")
            if t == "Dataset" or (isinstance(t, list) and "Dataset" in t):
                ud.append(o)
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    for b in re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', html, re.S):
        walk(json.loads(b))
    return ud


class DatasetSchemaTest(unittest.TestCase):
    def test_dataset_creator_er_organization_med_navn(self):
        site, sections = build.load_config()
        arts = build.load_articles(sections)
        for slug in ("data", "eu-grafer"):
            html = build.render_page(site, sections, build.PAGES[slug], arts, slug=slug)
            ds = _datasets(html)
            self.assertTrue(ds, slug)
            for d in ds:
                self.assertTrue(d.get("name"), slug)
                self.assertTrue(50 <= len(d.get("description", "")) <= 5000, slug)
                c = d.get("creator")
                self.assertIsInstance(c, dict, slug)
                self.assertIn(c.get("@type"), ("Organization", "Person"), slug)
                self.assertTrue(c.get("name"), slug)
                for dist in d.get("distribution", []):
                    self.assertEqual(dist.get("@type"), "DataDownload", slug)
                    self.assertTrue(dist.get("contentUrl"), slug)
                    self.assertTrue(dist.get("encodingFormat"), slug)


if __name__ == "__main__":
    unittest.main()
