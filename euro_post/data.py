"""HTML data tables for each Euro Post edition (GEO: numbers as text, not only charts)."""
from __future__ import annotations

import json
from pathlib import Path

import build

from .i18n import format_date, t

ROOT = Path(__file__).resolve().parent.parent
EU_PLATFORM = ROOT / "static" / "data" / "eu-platform"


def _json(rel: str):
    p = EU_PLATFORM / rel
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _num(v, lang: str) -> str:
    if v is None or v == "":
        return "–"
    try:
        x = float(v)
    except (TypeError, ValueError):
        return build.esc(str(v))
    if lang == "da":
        return build.dk_tal(x)
    text = f"{x:.1f}" if abs(x) < 1000 else f"{x:,.1f}"
    return text


def _table(head, rows, caption) -> str:
    return build._tabel(head, rows, caption)


def country_chart_table(edition: dict, rel: str) -> str:
    d = _json(rel)
    if not d:
        return ""
    lang = edition["lang"]
    series = d.get("series") or {}
    eu = {r["period"]: r.get("value") for r in series.get("EU27_2020", [])}
    country_key = edition["eurostat"]
    local = {r["period"]: r.get("value") for r in series.get(country_key, [])}
    if not local and country_key == "DK":
        local = {r["period"]: r.get("value") for r in series.get("DK", [])}
    perioder = sorted(set(eu) | set(local))[-12:]
    unit = d.get("unit", "")
    title = d.get("title", rel)
    if local:
        rows = [[p, _num(local.get(p), lang), _num(eu.get(p), lang)] for p in reversed(perioder)]
        seneste = perioder[-1] if perioder else ""
        tekst = ""
        if seneste:
            tekst = "<p>" + t(
                lang, "data_country_vs_eu",
                title=title, period=seneste,
                country_value=_num(local.get(seneste), lang),
                eu_value=_num(eu.get(seneste), lang),
                unit=unit, country=edition["country_name"],
            ) + "</p>"
        head = [t(lang, "month_col"), t(lang, "country_col", country=edition["country_name"]), t(lang, "eu_col")]
        return tekst + _table(head, rows, f"{title}. {d.get('source_line', '')}")
    rows = [[p, _num(eu.get(p), lang)] for p in reversed(perioder)]
    tekst = "<p>" + t(lang, "data_eu_only", title=title, country=edition["country_name"]) + "</p>"
    return tekst + _table([t(lang, "month_col"), t(lang, "eu_col")], rows, f"{title}. {d.get('source_line', '')}")


def ted_table(edition: dict, antal: int = 15) -> str:
    d = _json("packs/ted.json")
    if not d:
        return ""
    lang = edition["lang"]
    notices = [n for n in d.get("notices", []) if (n.get("geo_iso2") or "").upper() == edition["country"]]
    notices.sort(key=lambda n: n.get("publication_date", ""), reverse=True)
    rows = []
    for n in notices[:antal]:
        val = "–" if n.get("estimated_value") in (None, "") else f"{n['estimated_value']} {n.get('currency') or ''}".strip()
        rows.append([
            build.esc(n.get("publication_date") or ""),
            build.esc(n.get("buyer_name") or ""),
            build.esc(n.get("title") or ""),
            build.esc(val),
        ])
    caption = f"TED notices for {edition['country_name']}. {d.get('source_line', '')}"
    if not rows:
        rows = [["–", "–", t(lang, "empty_list"), "–"]]
    return _table(["Date", "Buyer", "Title", "Value"], rows, caption)


def sanctions_table(edition: dict) -> str:
    html = build.data_tabel_sanktioner()
    return html


def data_page_tables(edition: dict) -> str:
    parts = [
        country_chart_table(edition, "charts/dk_hicp_vs_eu.json"),
        country_chart_table(edition, "charts/dk_unemployment_vs_eu.json"),
        ted_table(edition),
        sanctions_table(edition),
    ]
    return "\n".join(p for p in parts if p)


def data_files() -> list[str]:
    return build.data_filer()
