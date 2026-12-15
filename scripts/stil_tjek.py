#!/usr/bin/env python3
"""Advarsler om de mest typiske AI-tegn i en tekst (artikel, opslag eller svar).

Brug: python3 scripts/stil_tjek.py fil1.md fil2.txt
Kun advarsler: scriptet fejler aldrig et build. Regler: stil/europaposten-stemme.md
(i det interne arbejdsrum). Reglerne er tommelfingerregler, ikke censur.
"""
import re
import sys

REGLER = [
    (r"/Europaposten\s*$", "Signatur '/Europaposten' i bunden"),
    (r"(–|—|,) eller [^.?!\n]*\?", "Spørgsmålsformlen 'X – eller Y?'"),
    (r"[Ss]kriv i kommentarerne|[Hh]vad (synes|tænker|mener) (du|I)\b", "Fast opfordring til at kommentere"),
    (r"\bHold fast\b", "Åbningen 'Hold fast'"),
    (r"[Ii]kke (om )?[^.\n]{2,50}, men (om )?[^.\n]{2,60}\.", "'Ikke X, men Y'-pointe (højst én gang)"),
    (r"[\U0001F300-\U0001FAFF]", "Emoji (aldrig i gruppeopslag)"),
    (r"\b(afgørende|væsentlig|markant|dyster)\b", "Fyldeord: afgørende/væsentlig/markant/dyster"),
]


def tjek(tekst):
    advarsler = []
    for moenster, besked in REGLER:
        for m in re.finditer(moenster, tekst, re.M):
            advarsler.append(f"{besked}: »{m.group(0).strip()[:70]}«")
    streger = tekst.count(" – ")
    ord_antal = max(1, len(tekst.split()))
    if streger > 1 and streger / (ord_antal / 100) > 0.8:
        advarsler.append(f"Mange tankestreger: {streger} (mere end ca. 0,8 pr. 100 ord)")
    return advarsler


def main(stier):
    antal = 0
    for sti in stier:
        with open(sti, encoding="utf-8") as f:
            tekst = f.read()
        if tekst.startswith("---"):
            dele = tekst.split("---", 2)
            if len(dele) == 3:
                tekst = dele[2]
        for a in tjek(tekst):
            print(f"{sti}: {a}")
            antal += 1
    print(f"{antal} advarsler")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
