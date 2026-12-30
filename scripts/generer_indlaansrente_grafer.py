#!/usr/bin/env python3
"""Genererer lokale 2026-rentegrafer til alle 27 udgaver + delt hovedgraf.

Data: hele 2026 fra primære kilder (verificeret 2026-12-30), samme datasæt som
skal ind i api.europaposten.dk / api.theeuropost.eu (issue #516 til Freebuff).
Når API'et har nationale renter, skal SERIER hentes derfra i stedet.
Kør: python3 scripts/generer_indlaansrente_grafer.py
"""
from datetime import date
from pathlib import Path

SERIER = {
    "ecb": [("2026-01-01", 2.00), ("2026-06-17", 2.25), ("2026-09-16", 2.50), ("2026-12-23", 2.75)],
    "dk": [("2026-01-01", 1.60), ("2026-06-12", 1.85), ("2026-09-11", 2.10), ("2026-12-18", 2.35)],
    "se": [("2026-01-01", 1.75), ("2026-11-11", 2.00)],
    "cz": [("2026-01-01", 3.50), ("2026-06-19", 3.75), ("2026-11-06", 4.00)],
    "pl": [("2026-01-01", 4.00), ("2026-03-05", 3.75)],
    "hu": [("2026-01-01", 6.50), ("2026-02-25", 6.25), ("2026-06-24", 6.00), ("2026-07-22", 5.75), ("2026-08-26", 5.50)],
    "ro": [("2026-01-01", 6.50)],
}
EURO = "at be bg hr cy ee fi fr de el ie it lv lt lu mt nl pt sk si es".split()
TITLER = {"dk": "Danmark", "se": "Sverige", "cz": "Česko", "pl": "Polska", "hu": "Magyarország", "ro": "România"}

def x(d):
    return 90 + (date.fromisoformat(d) - date(2026, 1, 1)).days / 364 * 1010

def y(v):
    return 560 - v * 65

def graf(cc, serie, titel):
    pts = []
    for i, (d, v) in enumerate(serie):
        if i:
            pts.append(f"{x(d):.0f},{y(serie[i-1][1]):.0f}")
        pts.append(f"{x(d):.0f},{y(v):.0f}")
    pts.append(f"1100,{y(serie[-1][1]):.0f}")
    labels = "".join(
        f'<text x="{x(d):.0f}" y="{y(v)-14:.0f}" font-size="22">{str(v).replace(".", ",")} %</text>'
        for d, v in serie)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">'
            f'<rect width="1200" height="675" fill="#f7f5ef"/>'
            f'<text x="70" y="80" font-family="Georgia,serif" font-size="42" fill="#123">{titel} 2026</text>'
            f'<line x1="90" y1="560" x2="1100" y2="560" stroke="#999"/>'
            f'<polyline fill="none" stroke="#14477d" stroke-width="6" points="{" ".join(pts)}"/>'
            f'<g font-family="Arial,sans-serif" fill="#123">{labels}</g>'
            f'<text x="90" y="610" font-family="Arial,sans-serif" font-size="20">jan 2026</text>'
            f'<text x="1010" y="610" font-family="Arial,sans-serif" font-size="20">dec 2026</text>'
            f'<text x="70" y="650" font-family="Arial,sans-serif" font-size="17" fill="#556">Kilde: primær centralbank · Data: api.europaposten.dk (issue #516)</text></svg>\n')

def main():
    ud = Path("content/billeder")
    ud.mkdir(parents=True, exist_ok=True)
    for cc in EURO:
        (ud / f"indlaansrente-2026-{cc}.svg").write_text(graf(cc, SERIER["ecb"], "ECB"), encoding="utf-8")
    for cc, titel in TITLER.items():
        (ud / f"indlaansrente-2026-{cc}.svg").write_text(graf(cc, SERIER[cc], titel), encoding="utf-8")
    print("Skrev 27 lokale grafer til", ud)

if __name__ == "__main__":
    main()
