"""Tests for scripts/primaerkilde_tjek.py."""
import importlib.util
import sys
import unittest
from pathlib import Path

ROD = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("primaerkilde_tjek", ROD / "scripts" / "primaerkilde_tjek.py")
primaerkilde = importlib.util.module_from_spec(_spec)
sys.modules["primaerkilde_tjek"] = primaerkilde
_spec.loader.exec_module(primaerkilde)

ARTIKEL_MED_KILDE = """---
title: Test
date: 2026-12-29
type: Nyhed
section: politik
---

Teksten her. Læs mere i [forordningen](https://eur-lex.europa.eu/eli/reg/2024/1/oj).
"""

ARTIKEL_UDEN_KILDE = """---
title: Test
date: 2026-12-29
type: Nyhed
section: politik
---

Teksten her. Ifølge [et andet medie](https://www.dr.dk/nyheder/eksempel) skete det.
"""

TEGNING = """---
title: Dagens tegning
date: 2026-12-29
type: Dagens tegning
section: bag-facaden
illustration: billeder/tegning.jpg
---

Tegningen viser noget.
"""


class TestPrimaerkildeTjek(unittest.TestCase):
    def _skriv(self, midlertidig, navn, tekst):
        sti = Path(midlertidig) / navn
        sti.write_text(tekst, encoding="utf-8")
        return sti

    def test_artikel_med_primaerkilde_er_ok(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp:
            sti = self._skriv(tmp, "a.md", ARTIKEL_MED_KILDE)
            self.assertEqual(primaerkilde.tjek_fil(sti), [])

    def test_artikel_uden_primaerkilde_advarer(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp:
            sti = self._skriv(tmp, "b.md", ARTIKEL_UDEN_KILDE)
            advarsler = primaerkilde.tjek_fil(sti)
            self.assertEqual(len(advarsler), 1)
            self.assertIn("primærkilde", advarsler[0])

    def test_tegning_er_undtaget(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp:
            sti = self._skriv(tmp, "c.md", TEGNING)
            self.assertEqual(primaerkilde.tjek_fil(sti), [])

    def test_ft_dk_og_dst_taeller_som_primaerkilde(self):
        self.assertTrue(primaerkilde.har_primaerkilde("Se https://www.ft.dk/samling/20261/eksempel.htm"))
        self.assertTrue(primaerkilde.har_primaerkilde("Data: https://www.dst.dk/da/Statistik/emner"))
        self.assertFalse(primaerkilde.har_primaerkilde("Se https://www.altinget.dk/artikel/eksempel"))
