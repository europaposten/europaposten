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
        self.assertIn(".teaser-img-graf{height:auto;aspect-ratio:16/9;object-fit:contain;background:#f7f2e7}", css)
        for sel, body in re.findall(r"([^{}]*graf[^{}]*)\{([^}]*)\}", css):
            self.assertNotIn("object-fit:cover", body, sel)

    def test_teaser_billede_har_fast_hoejde(self):
        # Silas 31.12.2026: grafkort paa theeuropost.eu/dk/ var over 2,5x saa
        # hoeje som brede. Aarsag: img uden CSS-hoejde bruger height-attributten
        # (fx 900) som pixelhoejde. Eksplicit height:auto + aspect-ratio er
        # derfor obligatorisk paa alle teaser-billeder, foto som graf.
        css = Path("static/style.css").read_text(encoding="utf-8")
        self.assertIn(".teaser-img{display:block;width:100%;height:auto;aspect-ratio:16/9;", css)
        euro = Path("static/euro-post.css").read_text(encoding="utf-8")
        self.assertIn(".teaser picture img{display:block;width:100%;height:auto;aspect-ratio:16/9}", euro)

    def test_graf_svg_viewbox_i_baand(self):
        # Nye grafer laves til 16/9 (forhold 1,78). Baand 1,40-2,10 giver
        # plads til variation, men fanger hoejformat, som bliver ulæseligt
        # smaat i et 16/9-kort eller goer kortet alt for hoejt.
        # To aeldre elpris-grafer er allowlistet; de skal laves om ved naeste brug.
        allowlist = {"eu-graf-elpris-husholdninger-2026h1.svg", "elpris-eu-2026.svg"}
        fejl = []
        for p in sorted(Path("content/billeder").glob("*.svg")):
            if p.name in allowlist:
                continue
            m = re.search(r'viewBox="[\d.\-]+\s+[\d.\-]+\s+([\d.]+)\s+([\d.]+)"',
                          p.read_text(encoding="utf-8", errors="ignore")[:2000])
            if not m:
                fejl.append(f"{p.name}: ingen viewBox")
                continue
            forhold = float(m.group(1)) / float(m.group(2))
            if not 1.40 <= forhold <= 2.10:
                fejl.append(f"{p.name}: viewBox-forhold {forhold:.2f} uden for 1,40-2,10")
        self.assertEqual(fejl, [])


if __name__ == "__main__":
    unittest.main()
