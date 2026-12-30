"""Load and validate the 27 Euro Post editions."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EDITIONS_PATH = ROOT / "editions" / "editions.json"

EU27 = (
    "AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR", "DE", "GR",
    "HU", "IE", "IT", "LV", "LT", "LU", "MT", "NL", "PL", "PT", "RO", "SK",
    "SI", "ES", "SE",
)


def load_editions(path: Path | None = None) -> tuple[dict, list[dict]]:
    data = json.loads((path or EDITIONS_PATH).read_text(encoding="utf-8"))
    site = data["site"]
    editions = data["editions"]
    validate_editions(editions)
    return site, editions


def validate_editions(editions: list[dict]) -> None:
    if len(editions) != 27:
        raise ValueError(f"Expected 27 editions, got {len(editions)}")
    countries = [e["country"] for e in editions]
    prefixes = [e["prefix"] for e in editions]
    ccs = [e["cc"] for e in editions]
    if sorted(countries) != sorted(EU27):
        raise ValueError(f"Country set mismatch: {sorted(set(EU27) ^ set(countries))}")
    if len(set(prefixes)) != 27 or len(set(ccs)) != 27:
        raise ValueError("Edition prefixes and cc codes must be unique")
    by_cc = {e["cc"]: e for e in editions}
    if by_cc["de"]["lang"] != "de" or by_cc["at"]["lang"] != "de":
        raise ValueError("Germany and Austria must both be German-language editions")
    if by_cc["de"]["prefix"] == by_cc["at"]["prefix"]:
        raise ValueError("Germany and Austria must be separate editions")
    if by_cc["gr"]["lang"] != "el" or by_cc["cy"]["lang"] != "el":
        raise ValueError("Greece and Cyprus must both be Greek-language editions")
    if by_cc["gr"]["prefix"] == by_cc["cy"]["prefix"]:
        raise ValueError("Greece and Cyprus must be separate editions")
    for e in editions:
        if e["prefix"] != f"/{e['cc']}/":
            raise ValueError(f"{e['cc']}: prefix must be /{e['cc']}/")
        if not e.get("hreflang") or not e.get("lang"):
            raise ValueError(f"{e['cc']}: missing lang or hreflang")


SITE, EDITIONS = load_editions()
EDITION_BY_CC = {e["cc"]: e for e in EDITIONS}
EDITION_BY_COUNTRY = {e["country"]: e for e in EDITIONS}


def edition_by_cc(cc: str) -> dict:
    return EDITION_BY_CC[cc.lower()]


def languages() -> list[str]:
    return sorted({e["lang"] for e in EDITIONS})
