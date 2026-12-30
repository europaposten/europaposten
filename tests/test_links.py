"""Interne links i content/ skal pege på artikler/sider, der findes (Bing fandt 404-links, 2. dec 2026)."""
import glob
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SIDER = {"om-os", "om-eu", "emner", "arkiv", "data", "mcp", "redaktionelle-retningslinjer", "saadan-bruger-vi-ai", "rettelser-og-klager", "vilkaar", "privatlivspolitik", "klar-tale", "klar-tale-saadan-arbejder-vi", "redaktion-og-metode", "ugen-i-eu", "eu-grafer", "nyhedsbrev", "rss.xml", "llms.txt"}
UDEN_KONTROL = {"forfatter","sektion", "type", "sag", "billeder", "static", "api"}


class LinkTests(unittest.TestCase):
    def test_interne_links_findes(self):
        slugs = set()
        for f in glob.glob(str(ROOT / "content/artikler/*.md")):
            t = Path(f).read_text(encoding="utf-8")
            m = re.search(r"^slug:\s*[\"']?([^\"'\n]+?)[\"']?\s*$", t, re.M)
            if m:
                slugs.add(m.group(1))
        omdirigeret = set()
        fil = ROOT / "content" / "omdirigeringer.txt"
        if fil.exists():
            for l in fil.read_text(encoding="utf-8").splitlines():
                if "->" in l and not l.lstrip().startswith("#"):
                    omdirigeret.add(l.split("->")[0].strip().strip("/"))
        fejl = []
        for f in glob.glob(str(ROOT / "content/**/*.md"), recursive=True):
            t = Path(f).read_text(encoding="utf-8")
            for a, b in re.findall(r"\]\((https://europaposten\.dk[^)\s]*|/[^)\s]*)\)|(https://europaposten\.dk/[^\s)|\"']+)", t):
                u = a or b
                p = u.replace("https://europaposten.dk", "").split("#")[0].strip("/")
                if not p or p in omdirigeret:
                    continue
                dele = p.split("/")
                if dele[0] == "artikler":
                    if len(dele) < 2 or dele[1] not in slugs:
                        fejl.append((Path(f).name, u))
                elif dele[0] not in UDEN_KONTROL and dele[0] not in SIDER:
                    fejl.append((Path(f).name, u))
        self.assertEqual(fejl, [])


if __name__ == "__main__":
    unittest.main()
