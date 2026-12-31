import re
import unittest
from pathlib import Path
from types import SimpleNamespace

import build


class GrafStandardTests(unittest.TestCase):
    # Silas 31.12.2026: grafer maa ALDRIG beskæres paa forside/lister/arkiv.
    def test_svg_er_altid_graf(self):
        a = SimpleNamespace(illustration="aktiesparekonto-loft-2027.svg", illustration_alt="", illustration_credit="")
        self.assertTrue(build.is_graphic(a))

    def test_graf_css_bruger_contain_og_fast_format(self):
        css = Path("static/style.css").read_text(encoding="utf-8")
        for sel in (".card-graf .card-media", ".teaser-img-graf", ".story-illustration img"):
            m = re.search(re.escape(sel) + r"\{([^}]*)\}", css)
            self.assertIsNotNone(m, sel)
            self.assertNotIn("object-fit:cover", m.group(1), sel)
        self.assertIn(".card-graf .card-media{aspect-ratio:16/9;background:#f7f2e7}", css)
        self.assertIn(".card-graf .card-media img{height:100%;object-fit:contain", css)
        self.assertIn(".teaser-img-graf{aspect-ratio:16/9;object-fit:contain;background:#f7f2e7}", css)
        for sel, body in re.findall(r"([^{}]*graf[^{}]*)\{([^}]*)\}", css):
            self.assertNotIn("object-fit:cover", body, sel)


if __name__ == "__main__":
    unittest.main()
