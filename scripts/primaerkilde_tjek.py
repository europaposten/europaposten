#!/usr/bin/env python3
"""Advarsler, når en artikel ikke linker til en officiel primærkilde.

Brug: python3 scripts/primaerkilde_tjek.py fil1.md fil2.md
Uden filer tjekkes alle artikler i content/artikler/.

Reglen står i stil/europaposten-stemme.md: hver artikel skal linke direkte til
mindst én officiel primærkilde (EUR-Lex, Folketinget, Kommissionen, Rådet,
Europa-Parlamentet, Eurostat, ECB, OECD, ENTSO-E, EEA eller Danmarks Statistik).

Kun advarsler: scriptet fejler aldrig et build. Med --strikt giver det exit 1,
når der er advarsler (til brug i CI, når alle gamle artikler er rettet).
Dagens tegning, Ugen i EU og Klar Tale er ikke omfattet af kravet.
"""
import argparse
import pathlib
import re
import sys

PRIMAER_DOMÆNER = (
    "eur-lex.europa.eu",
    "ft.dk",
    "ec.europa.eu",
    "consilium.europa.eu",
    "europarl.europa.eu",
    "ecb.europa.eu",
    "oecd.org",
    "entsoe.eu",
    "eea.europa.eu",
    "dst.dk",
    "data.europa.eu",
)

KRAEVENDE_TYPER = {"nyhed", "analyse", "forklaring", "faktatjek", "ministersvar", "long-read"}

LINK_MOENSTER = re.compile(r"https?://[^\s\)\]\"']+")


def front_matter(tekst):
    moenster = re.match(r"---\n(.*?)\n---", tekst, re.S)
    if not moenster:
        return {}
    felt = {}
    for linje in moenster.group(1).splitlines():
        if ":" in linje and not linje.lstrip().startswith("#"):
            noegle, _, vaerdi = linje.partition(":")
            felt[noegle.strip().lower()] = vaerdi.strip().strip('"').strip("'")
    return felt


def har_primaerkilde(tekst):
    for link in LINK_MOENSTER.findall(tekst):
        if any(domæne in link for domæne in PRIMAER_DOMÆNER):
            return True
    return False


def tjek_fil(sti):
    """Returnerer en liste af advarsler for én fil (tom, hvis intet at bemærke)."""
    tekst = pathlib.Path(sti).read_text(encoding="utf-8")
    meta = front_matter(tekst)
    if meta.get("type", "").lower() not in KRAEVENDE_TYPER:
        return []
    if har_primaerkilde(tekst):
        return []
    return [f"Mangler link til officiel primærkilde (type: {meta.get('type')})"]


def artikler():
    sti = pathlib.Path("content/artikler")
    if not sti.is_dir():
        return []
    return sorted(str(p) for p in sti.glob("*.md"))


def main(argv=None):
    parser = argparse.ArgumentParser(description="Advarsler om manglende primærkildelink.")
    parser.add_argument("filer", nargs="*", help="Markdown-filer. Uden filer: alle artikler.")
    parser.add_argument("--strikt", action="store_true", help="Exit 1, hvis der er advarsler.")
    args = parser.parse_args(argv)

    filer = args.filer or artikler()
    antal = 0
    for sti in filer:
        if not str(sti).endswith(".md"):
            continue
        for advarsel in tjek_fil(sti):
            print(f"{sti}: {advarsel}")
            antal += 1

    if antal:
        print(f"{antal} advarsler")
    else:
        print(f"Ingen advarsler ({len(filer)} filer tjekket)")
    return 1 if (args.strikt and antal) else 0


if __name__ == "__main__":
    sys.exit(main())
