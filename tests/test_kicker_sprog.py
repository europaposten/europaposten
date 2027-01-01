"""Kicker skal være på udgavens sprog, ikke dansk.

Issue #561 (Freebuff-review af #552): tobakartiklerne 1.1.2027 havde
kicker "Tobak og nikotin" uoversat i alle 26 ikke-danske udgaver, og
hverken stil_tjek eller primaerkilde_tjek fangede det. Det danske
bindeord "og" findes ikke i nogen af de 26 udgivelsessprog (svensk
bruger "och"), så en kicker med " og " i en ikke-dansk udgave er et
sikkert tegn på en uoversat dansk kicker.
"""

import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
EURO_POST = ROOT / "content" / "euro-post"


class TestKickerSprog(unittest.TestCase):
    def test_ingen_dansk_kicker_i_ikke_danske_udgaver(self):
        fejl = []
        for artikel in sorted(EURO_POST.glob("*/artikler/*.md")):
            tekst = artikel.read_text(encoding="utf-8")
            m = re.search(r"^kicker:\s*(.+)$", tekst, re.MULTILINE)
            if not m:
                continue
            kicker = m.group(1).strip().strip('"')
            if re.search(r"\bog\b", kicker, re.IGNORECASE):
                fejl.append(f"{artikel.relative_to(ROOT)}: kicker {kicker!r}")
        self.assertEqual(
            fejl,
            [],
            "Dansk kicker i ikke-dansk udgave (oversæt til udgavens sprog):\n"
            + "\n".join(fejl),
        )


if __name__ == "__main__":
    unittest.main()
