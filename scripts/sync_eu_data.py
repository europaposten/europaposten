#!/usr/bin/env python3
"""Hent Europapostens statiske eksporter fra Cloudflare R2.

Læser R2_ENDPOINT, R2_BUCKET, R2_ACCESS_KEY_ID og R2_SECRET_ACCESS_KEY.
Valgfri prefix: R2_EXPORT_PREFIX (standard: exports/europaposten/).

Uden de fire R2-variabler forsøger scriptet den offentlige preview-API på
https://api.europaposten.dk. Hvis preview heller ikke kan hentes, afsluttes
scriptet med kode 0, så lokal udvikling og PR-CI kan bygge sitet med de
committede fallback-filer.

Med nøgler hentes graf-JSON fra exports/europaposten/ til
static/data/eu-platform/, news_signals.md til docs/eu-data-signals/ og
gold-marts (elstrømme, TED, lobbyregister, sanktioner) som kompakte pakker
under static/data/eu-platform/packs/. Manglende valgfri filer springes
over, så sitet aldrig knækker.

Kun Python-standardbiblioteket. Signering er AWS Signature Version 4 mod
R2's S3-kompatible API (path-style, region auto).
"""
from __future__ import annotations

import datetime as dt
import hashlib
import time
import hmac
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JSON_DIR = ROOT / "static" / "data" / "eu-platform"
PACK_DIR = JSON_DIR / "packs"
SIGNALS_PATH = ROOT / "docs" / "eu-data-signals" / "news_signals.md"
DEFAULT_PREFIX = "exports/europaposten/"
REQUIRED = ("R2_ENDPOINT", "R2_BUCKET", "R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY")
EMPTY_SHA256 = hashlib.sha256(b"").hexdigest()
S3_NS = {"s3": "http://s3.amazonaws.com/doc/2006-03-01/"}
CHART_FILES = (
    "charts/dk_hicp_vs_eu.json",
    "charts/dk_unemployment_vs_eu.json",
)
PACK_FILES = (
    "packs/energy.json",
    "packs/ted.json",
    "packs/lobby.json",
    "packs/sanctions.json",
)
OPTIONAL_MARTS = (
    "eu_energy_flows",
    "ted_dk_eu_tenders",
    "ted_procurement_summary",
    "eu_lobby_register_summary",
    "eu_sanctions_summary",
)
PREVIEW_MARTS = OPTIONAL_MARTS
PREVIEW_BASE = "https://api.europaposten.dk/v1/marts/"
PREVIEW_PAGE = 20
# Preview er kun til at se de første rækker. Fuld eksport sker via R2.
# Loftet her forhindrer, at et manuelt kald paginerer tusindvis af
# 20-rækkers svar og rammer Worker'ens CPU-grænse.
PREVIEW_MAX_OFFSET = 100
MART_KEY_CANDIDATES = (
    "exports/europaposten/{name}.json",
    "exports/{name}.json",
    "gold/{name}.json",
)
SPEND_OUTLIER_EUR = 50_000_000
TED_NOTICE_LIMIT = 500
LOBBY_TOP_LIMIT = 15
LOBBY_DK_LIMIT = 80
ENERGY_TABLE_LIMIT = 48
CPV_NAVN = {
    "03": "Landbrug",
    "09": "Energi",
    "14": "Råstoffer",
    "15": "Fødevarer",
    "22": "Tryksager",
    "30": "Kontorudstyr",
    "33": "Medicinsk udstyr",
    "34": "Transportudstyr",
    "35": "Sikkerhedsudstyr",
    "38": "Laboratorieudstyr",
    "39": "Møbler",
    "42": "Industrimaskiner",
    "44": "Byggematerialer",
    "45": "Bygge og anlæg",
    "48": "Software",
    "50": "Reparation",
    "55": "Hotel og restauration",
    "60": "Transport",
    "63": "Hjælpetransport",
    "64": "Post og tele",
    "65": "Forsyning",
    "66": "Finans",
    "70": "Ejendomme",
    "71": "Arkitekt og teknik",
    "72": "IT-tjenester",
    "73": "Forskning",
    "75": "Offentlig administration",
    "76": "Olie og gas",
    "77": "Miljø",
    "79": "Erhvervstjenester",
    "80": "Uddannelse",
    "85": "Sundhed",
    "90": "Kloak og renovation",
    "92": "Kultur",
    "98": "Andre tjenester",
}


def env_config():
    values = {name: (os.environ.get(name) or "").strip() for name in REQUIRED}
    prefix = (os.environ.get("R2_EXPORT_PREFIX") or DEFAULT_PREFIX).strip() or DEFAULT_PREFIX
    if not prefix.endswith("/"):
        prefix += "/"
    missing = [name for name, value in values.items() if not value]
    return values, prefix, missing


def _sign(key: bytes, msg: str) -> bytes:
    return hmac.new(key, msg.encode("utf-8"), hashlib.sha256).digest()


def _signing_key(secret: str, datestamp: str, region: str, service: str) -> bytes:
    k_date = _sign(("AWS4" + secret).encode("utf-8"), datestamp)
    k_region = hmac.new(k_date, region.encode("utf-8"), hashlib.sha256).digest()
    k_service = hmac.new(k_region, service.encode("utf-8"), hashlib.sha256).digest()
    return hmac.new(k_service, b"aws4_request", hashlib.sha256).digest()


def _uri_encode(value: str, encode_slash: bool = True) -> str:
    safe = "-._~" if encode_slash else "-._~/"
    return urllib.parse.quote(value, safe=safe)


def sigv4_headers(method: str, url: str, access_key: str, secret_key: str,
                  region: str = "auto", service: str = "s3",
                  payload: bytes = b"", now: dt.datetime | None = None) -> dict[str, str]:
    parsed = urllib.parse.urlparse(url)
    now = now or dt.datetime.now(dt.timezone.utc)
    amz_date = now.strftime("%Y%m%dT%H%M%SZ")
    datestamp = now.strftime("%Y%m%d")
    payload_hash = hashlib.sha256(payload).hexdigest()
    canonical_uri = _uri_encode(parsed.path or "/", encode_slash=False)
    query_pairs = urllib.parse.parse_qsl(parsed.query, keep_blank_values=True)
    canonical_query = "&".join(
        f"{_uri_encode(k)}={_uri_encode(v)}" for k, v in sorted(query_pairs)
    )
    headers_to_sign = {
        "host": parsed.netloc,
        "x-amz-content-sha256": payload_hash,
        "x-amz-date": amz_date,
    }
    signed_headers = ";".join(sorted(headers_to_sign))
    canonical_headers = "".join(f"{k}:{headers_to_sign[k]}\n" for k in sorted(headers_to_sign))
    canonical_request = "\n".join([
        method, canonical_uri, canonical_query, canonical_headers, signed_headers, payload_hash,
    ])
    credential_scope = f"{datestamp}/{region}/{service}/aws4_request"
    string_to_sign = "\n".join([
        "AWS4-HMAC-SHA256",
        amz_date,
        credential_scope,
        hashlib.sha256(canonical_request.encode("utf-8")).hexdigest(),
    ])
    signature = hmac.new(
        _signing_key(secret_key, datestamp, region, service),
        string_to_sign.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    authorization = (
        f"AWS4-HMAC-SHA256 Credential={access_key}/{credential_scope}, "
        f"SignedHeaders={signed_headers}, Signature={signature}"
    )
    return {
        "Authorization": authorization,
        "x-amz-content-sha256": payload_hash,
        "x-amz-date": amz_date,
        "Host": parsed.netloc,
    }


def r2_url(endpoint: str, bucket: str, key: str = "", query: dict[str, str] | None = None) -> str:
    base = endpoint.rstrip("/")
    path = f"/{_uri_encode(bucket, encode_slash=False)}"
    if key:
        path += "/" + "/".join(_uri_encode(part, encode_slash=False) for part in key.split("/"))
    url = base + path
    if query:
        url += "?" + urllib.parse.urlencode(query, doseq=True)
    return url


def signed_get(url: str, access_key: str, secret_key: str, timeout: int = 60) -> bytes:
    headers = sigv4_headers("GET", url, access_key, secret_key)
    req = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read()
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")[:400]
        raise RuntimeError(f"R2 GET fejlede ({exc.code}) for {url}: {body}") from exc


def signed_get_optional(url: str, access_key: str, secret_key: str, timeout: int = 60) -> bytes | None:
    try:
        return signed_get(url, access_key, secret_key, timeout=timeout)
    except RuntimeError as exc:
        if " (404) " in str(exc) or " (403) " in str(exc):
            return None
        raise


def parse_list_xml(xml_bytes: bytes) -> tuple[list[str], str | None]:
    root = ET.fromstring(xml_bytes)
    keys = []
    for contents in root.findall("s3:Contents", S3_NS) or root.findall("Contents"):
        key_el = contents.find("s3:Key", S3_NS)
        if key_el is None:
            key_el = contents.find("Key")
        if key_el is not None and key_el.text:
            keys.append(key_el.text)
    token = None
    truncated = root.find("s3:IsTruncated", S3_NS)
    if truncated is None:
        truncated = root.find("IsTruncated")
    if truncated is not None and (truncated.text or "").lower() == "true":
        token_el = root.find("s3:NextContinuationToken", S3_NS)
        if token_el is None:
            token_el = root.find("NextContinuationToken")
        token = token_el.text if token_el is not None else None
    return keys, token


def list_keys(endpoint: str, bucket: str, prefix: str, access_key: str, secret_key: str) -> list[str]:
    keys: list[str] = []
    token = None
    while True:
        query = {"list-type": "2", "prefix": prefix}
        if token:
            query["continuation-token"] = token
        url = r2_url(endpoint, bucket, query=query)
        xml_bytes = signed_get(url, access_key, secret_key)
        page, token = parse_list_xml(xml_bytes)
        keys.extend(page)
        if not token:
            break
    return keys


def safe_relative(prefix: str, key: str) -> str | None:
    if not key.startswith(prefix):
        return None
    relative = key[len(prefix):]
    if not relative or relative.endswith("/"):
        return None
    parts = Path(relative).parts
    if ".." in parts or relative.startswith("/"):
        return None
    return relative


def write_bytes(path: Path, payload: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_bytes(payload)
    tmp.replace(path)


def write_json(path: Path, payload: dict) -> None:
    write_bytes(path, (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


def extract_rows(payload) -> list[dict]:
    if isinstance(payload, list):
        return [row for row in payload if isinstance(row, dict)]
    if isinstance(payload, dict):
        for key in ("rows", "data", "results"):
            value = payload.get(key)
            if isinstance(value, list):
                return [row for row in value if isinstance(row, dict)]
    raise ValueError("JSON-pakken har ingen rækker")


def payload_meta(payload) -> dict:
    if not isinstance(payload, dict):
        return {}
    meta = payload.get("meta") if isinstance(payload.get("meta"), dict) else {}
    return {
        "source_line": payload.get("source_line") or meta.get("source_line") or meta.get("attribution") or "",
        "updated_at": payload.get("updated_at") or meta.get("updated_at") or "",
        "dataset": payload.get("dataset") or "",
    }


def _as_float(value):
    if value is None or value == "":
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if number != number:  # NaN
        return None
    return number


def _as_int(value) -> int:
    number = _as_float(value)
    return int(number) if number is not None else 0


def _truthy(value) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    return str(value or "").strip().lower() in {"1", "true", "yes", "ja", "dk"}


def _source_from_rows(rows: list[dict], fallback: str) -> str:
    lines = sorted({
        str(row.get("_source_attribution") or row.get("source_attribution") or "").strip()
        for row in rows
    })
    lines = [line for line in lines if line]
    return " | ".join(lines) if lines else fallback


def _updated_from_rows(rows: list[dict], fallback: str = "") -> str:
    stamps = [
        str(row.get("_ingested_at") or row.get("updated_at") or row.get("_access_date") or "")
        for row in rows
    ]
    stamps = [stamp for stamp in stamps if stamp]
    return max(stamps) if stamps else fallback


def cpv_navn(division: str) -> str:
    kode = str(division or "").strip()
    return CPV_NAVN.get(kode, f"CPV {kode}" if kode else "Ukendt sektor")


def is_chart_pack(relative: str, payload) -> bool:
    if relative.startswith("charts/") and relative.endswith(".json"):
        return True
    return isinstance(payload, dict) and isinstance(payload.get("series"), dict)


def looks_like_signals_markdown(text: str) -> bool:
    stripped = (text or "").strip()
    if len(stripped) < 40:
        return False
    lowered = stripped[:200].lower()
    if lowered.startswith("<!doctype") or lowered.startswith("<html") or lowered.startswith("<?xml"):
        return False
    return stripped.startswith("#") or "kilde" in stripped.lower() or "nyhedstip" in stripped.lower()


def build_ted_pack(tenders_payload, summary_payload=None) -> dict:
    notices = extract_rows(tenders_payload)
    summary_rows = extract_rows(summary_payload) if summary_payload is not None else []
    meta = payload_meta(tenders_payload if isinstance(tenders_payload, dict) else {})
    source_line = meta.get("source_line") or _source_from_rows(
        notices, "Tenders Electronic Daily (TED), notices."
    )
    updated_at = meta.get("updated_at") or _updated_from_rows(notices)
    danish = [row for row in notices if _truthy(row.get("is_danish")) or str(row.get("geo_iso2") or "").upper() == "DK"]
    dates = [str(row.get("publication_date") or "") for row in notices if row.get("publication_date")]
    valued = [row for row in danish if _as_float(row.get("estimated_value")) is not None]
    valued.sort(key=lambda row: _as_float(row.get("estimated_value")) or 0, reverse=True)
    largest = valued[0] if valued else None

    def notice_view(row: dict) -> dict:
        division = str(row.get("cpv_division") or "")
        return {
            "notice_id": row.get("notice_id"),
            "publication_date": row.get("publication_date"),
            "buyer_country": row.get("buyer_country"),
            "geo_iso2": row.get("geo_iso2"),
            "buyer_name": row.get("buyer_name"),
            "cpv_code": row.get("cpv_code"),
            "cpv_division": division,
            "cpv_label": cpv_navn(division),
            "title": row.get("title"),
            "estimated_value": _as_float(row.get("estimated_value")),
            "currency": row.get("currency"),
            "notice_type": row.get("notice_type"),
            "is_danish": _truthy(row.get("is_danish")) or str(row.get("geo_iso2") or "").upper() == "DK",
        }

    ranked = sorted(
        notices,
        key=lambda row: (
            0 if (_truthy(row.get("is_danish")) or str(row.get("geo_iso2") or "").upper() == "DK") else 1,
            str(row.get("publication_date") or ""),
        ),
        reverse=False,
    )
    ranked = sorted(
        ranked,
        key=lambda row: str(row.get("publication_date") or ""),
        reverse=True,
    )
    ranked = sorted(
        ranked,
        key=lambda row: 0 if (_truthy(row.get("is_danish")) or str(row.get("geo_iso2") or "").upper() == "DK") else 1,
    )
    sectors = []
    if summary_rows:
        for row in summary_rows:
            geo = str(row.get("geo_iso2") or "").upper()
            if geo and geo != "DK":
                continue
            division = str(row.get("cpv_division") or "")
            sectors.append({
                "geo_iso2": geo or "DK",
                "cpv_division": division,
                "cpv_label": cpv_navn(division),
                "notice_count": _as_int(row.get("danish_notice_count") or row.get("notice_count")),
                "estimated_value_sum": _as_float(row.get("estimated_value_sum")),
                "estimated_value_max": _as_float(row.get("estimated_value_max")),
                "latest_publication_date": row.get("latest_publication_date"),
            })
    else:
        buckets: dict[str, dict] = {}
        for row in danish:
            division = str(row.get("cpv_division") or "")
            bucket = buckets.setdefault(division, {
                "geo_iso2": "DK",
                "cpv_division": division,
                "cpv_label": cpv_navn(division),
                "notice_count": 0,
                "estimated_value_sum": 0.0,
                "estimated_value_max": None,
                "latest_publication_date": "",
            })
            bucket["notice_count"] += 1
            value = _as_float(row.get("estimated_value"))
            if value is not None:
                bucket["estimated_value_sum"] += value
                current_max = bucket["estimated_value_max"]
                bucket["estimated_value_max"] = value if current_max is None else max(current_max, value)
            published = str(row.get("publication_date") or "")
            if published > str(bucket["latest_publication_date"] or ""):
                bucket["latest_publication_date"] = published
        sectors = list(buckets.values())
    sectors.sort(key=lambda row: (-row["notice_count"], row["cpv_division"]))
    countries = sorted({str(row.get("geo_iso2") or "") for row in notices if row.get("geo_iso2")})
    return {
        "pack_id": "ted",
        "title": "EU-udbud i Danmark (TED)",
        "source_line": source_line,
        "updated_at": updated_at,
        "kpis": {
            "notice_count": len(notices),
            "danish_notice_count": len(danish),
            "latest_publication_date": max(dates) if dates else "",
            "largest_danish_value": _as_float(largest.get("estimated_value")) if largest else None,
            "largest_danish_currency": largest.get("currency") if largest else None,
            "largest_danish_title": largest.get("title") if largest else None,
        },
        "notices": [notice_view(row) for row in ranked[:TED_NOTICE_LIMIT]],
        "sectors": sectors,
        "countries": countries,
        "country_stats": ted_country_stats(notices),
        "meta": {
            "source_line": source_line,
            "updated_at": updated_at,
            "datasets": ["ted_dk_eu_tenders", "ted_procurement_summary"],
        },
    }


def _spend_rank_value(row: dict):
    spend = _as_float(row.get("lobby_spend_eur"))
    if spend is None or spend < 0 or spend > SPEND_OUTLIER_EUR:
        return None
    return spend


def build_lobby_pack(payload) -> dict:
    rows = extract_rows(payload)
    meta = payload_meta(payload if isinstance(payload, dict) else {})
    source_line = meta.get("source_line") or _source_from_rows(
        rows, "EU Transparency Register, organisations."
    )
    updated_at = meta.get("updated_at") or _updated_from_rows(rows)
    danish = [
        row for row in rows
        if _truthy(row.get("is_danish")) or str(row.get("country_code") or "").upper() == "DK"
    ]
    ranked_source = [row for row in rows if _spend_rank_value(row) is not None]
    ranked_source.sort(key=lambda row: _spend_rank_value(row) or 0, reverse=True)
    danish_ranked = [row for row in danish if _spend_rank_value(row) is not None]
    danish_ranked.sort(key=lambda row: _spend_rank_value(row) or 0, reverse=True)
    danish_rest = [row for row in danish if row not in danish_ranked]
    danish_rest.sort(key=lambda row: str(row.get("name") or ""))

    def org_view(row: dict) -> dict:
        spend = _as_float(row.get("lobby_spend_eur"))
        return {
            "organisation_id": row.get("organisation_id"),
            "name": row.get("name"),
            "acronym": row.get("acronym"),
            "country": row.get("country"),
            "country_code": row.get("country_code"),
            "city": row.get("city"),
            "category": row.get("category"),
            "interest_represented": row.get("interest_represented"),
            "lobby_spend_eur": spend,
            "members_fte": _as_float(row.get("members_fte")),
            "ep_accredited_persons": _as_int(row.get("ep_accredited_persons")),
            "registration_date": row.get("registration_date"),
            "last_update_date": row.get("last_update_date"),
            "website": row.get("website"),
            "spend_rank": row.get("spend_rank"),
            "country_spend_rank": row.get("country_spend_rank"),
            "is_danish": _truthy(row.get("is_danish")) or str(row.get("country_code") or "").upper() == "DK",
            "spend_outlier": spend is not None and spend > SPEND_OUTLIER_EUR,
        }

    danish_spend = sum(_spend_rank_value(row) or 0 for row in danish)
    categories = sorted({str(row.get("category") or "") for row in danish if row.get("category")})
    return {
        "pack_id": "lobby",
        "title": "Danske organisationer i EU's lobbyregister",
        "source_line": source_line,
        "updated_at": updated_at,
        "kpis": {
            "organisation_count": len(rows),
            "danish_organisation_count": len(danish),
            "danish_spend_eur": danish_spend,
            "danish_ep_accredited": sum(_as_int(row.get("ep_accredited_persons")) for row in danish),
            "danish_fte": round(sum(_as_float(row.get("members_fte")) or 0 for row in danish), 2),
        },
        "top_eu": [org_view(row) for row in ranked_source[:LOBBY_TOP_LIMIT]],
        "danish": [org_view(row) for row in (danish_ranked + danish_rest)[:LOBBY_DK_LIMIT]],
        "categories": categories,
        "meta": {
            "source_line": source_line,
            "updated_at": updated_at,
            "datasets": ["eu_lobby_register_summary"],
            "spend_rank_cap_eur": SPEND_OUTLIER_EUR,
        },
    }


def build_sanctions_pack(payload) -> dict:
    rows = extract_rows(payload)
    meta = payload_meta(payload if isinstance(payload, dict) else {})
    source_line = meta.get("source_line") or _source_from_rows(
        rows, "EU Sanctions Map / Financial Sanctions Files, consolidated."
    )
    updated_at = meta.get("updated_at") or _updated_from_rows(rows)
    regimes: dict[str, dict] = {}
    entity_types = set()
    for row in rows:
        programme = str(row.get("programme") or "").strip() or "ukendt"
        entity_type = str(row.get("entity_type") or "ukendt")
        entity_types.add(entity_type)
        bucket = regimes.setdefault(programme, {
            "programme": programme,
            "regime_title": row.get("regime_title") or programme,
            "listing_count": 0,
            "recent_additions_90d": 0,
            "latest_listed_on": "",
            "entity_types": {},
            "entity_recent_90d": {},
        })
        if row.get("regime_title"):
            bucket["regime_title"] = row.get("regime_title")
        count = _as_int(row.get("listing_count") if row.get("listing_count") is not None else 1)
        recent = _as_int(row.get("recent_additions_90d"))
        bucket["listing_count"] += count
        bucket["recent_additions_90d"] += recent
        listed = str(row.get("latest_listed_on") or row.get("listed_on") or "")
        if listed > str(bucket["latest_listed_on"] or ""):
            bucket["latest_listed_on"] = listed
        bucket["entity_types"][entity_type] = bucket["entity_types"].get(entity_type, 0) + count
        bucket["entity_recent_90d"][entity_type] = bucket["entity_recent_90d"].get(entity_type, 0) + recent
    regime_list = sorted(
        regimes.values(),
        key=lambda item: (-item["listing_count"], -item["recent_additions_90d"], item["programme"]),
    )
    return {
        "pack_id": "sanctions",
        "title": "EU-sanktioner",
        "source_line": source_line,
        "updated_at": updated_at,
        "kpis": {
            "regime_count": len(regime_list),
            "listing_count": sum(item["listing_count"] for item in regime_list),
            "recent_additions_90d": sum(item["recent_additions_90d"] for item in regime_list),
            "latest_listed_on": max((item["latest_listed_on"] for item in regime_list), default=""),
        },
        "regimes": regime_list,
        "entity_types": sorted(entity_types),
        "meta": {
            "source_line": source_line,
            "updated_at": updated_at,
            "datasets": ["eu_sanctions_summary"],
        },
    }


LAND_NAVN = {
    "DK": "Danmark",
    "DE": "Tyskland",
    "NO": "Norge",
    "SE": "Sverige",
}


def land_navn(kode: str) -> str:
    kode = str(kode or "").upper()
    return LAND_NAVN.get(kode, kode or "ukendt")


def energy_direction_id(out_domain: str, in_domain: str) -> str:
    return f"{str(out_domain or '').upper()}_to_{str(in_domain or '').upper()}"


def build_energy_pack(payload) -> dict:
    rows = extract_rows(payload)
    meta = payload_meta(payload if isinstance(payload, dict) else {})
    flows = [
        row for row in rows
        if str(row.get("indicator") or row.get("dataset_code") or "") in {"physical_flow", "physical_flows"}
        or str(row.get("dataset_code") or "") == "physical_flows"
    ]
    if not flows:
        flows = [row for row in rows if row.get("in_domain") and row.get("out_domain")]
    source_line = _source_from_rows(
        flows, ""
    ) or meta.get("source_line") or "ENTSO-E Transparency Platform, physical_flows, CC BY 4.0."
    updated_at = meta.get("updated_at") or _updated_from_rows(flows or rows)
    grouped: dict[str, dict[str, list[float]]] = {}
    direction_meta: dict[str, dict] = {}
    latest_rows = []
    for row in flows:
        out_domain = str(row.get("out_domain") or "").upper()
        in_domain = str(row.get("in_domain") or "").upper()
        period = str(row.get("period") or "")
        value = _as_float(row.get("obs_value"))
        if not out_domain or not in_domain or not period or value is None:
            continue
        direction_id = energy_direction_id(out_domain, in_domain)
        border = in_domain if out_domain == "DK" else out_domain if in_domain == "DK" else (row.get("geo_iso2") or out_domain)
        direction_meta[direction_id] = {
            "id": direction_id,
            "border": str(border or "").upper(),
            "from": out_domain,
            "to": in_domain,
            "from_name": land_navn(out_domain),
            "to_name": land_navn(in_domain),
            "label": f"{land_navn(out_domain)} til {land_navn(in_domain)}",
            "geo_code": row.get("geo_code"),
        }
        grouped.setdefault(direction_id, {}).setdefault(period, []).append(value)
        latest_rows.append({
            "period": period,
            "direction_id": direction_id,
            "border": str(border or "").upper(),
            "from": out_domain,
            "to": in_domain,
            "from_name": land_navn(out_domain),
            "to_name": land_navn(in_domain),
            "label": f"{land_navn(out_domain)} til {land_navn(in_domain)}",
            "obs_value": value,
            "unit": "MW",
            "geo_code": row.get("geo_code"),
        })

    series = {}
    peaks = []
    for direction_id, by_period in grouped.items():
        points = []
        peak_obs = None
        peak_sum = None
        for period in sorted(by_period):
            observations = by_period[period]
            total = round(sum(observations), 6)
            point = {
                "period": period,
                "value": total,
                "observations": observations,
                "n": len(observations),
            }
            points.append(point)
            for obs in observations:
                if peak_obs is None or obs > peak_obs["obs_value"]:
                    peak_obs = {"period": period, "obs_value": obs, "direction_id": direction_id}
            if peak_sum is None or total > peak_sum["value"]:
                peak_sum = {"period": period, "value": total, "observations": observations, "direction_id": direction_id}
        series[direction_id] = points
        info = direction_meta[direction_id]
        peaks.append({
            **info,
            "peak_observation": peak_obs,
            "peak_sum": peak_sum,
        })

    latest_period = max((row["period"] for row in latest_rows), default="")
    latest = [row for row in latest_rows if row["period"] == latest_period]
    latest.sort(key=lambda row: (row["border"], row["from"], row["to"], -row["obs_value"]))
    table_rows = sorted(latest_rows, key=lambda row: (row["period"], row["direction_id"]), reverse=True)[:ENERGY_TABLE_LIMIT]
    directions = sorted(direction_meta.values(), key=lambda item: (item["border"], item["from"], item["to"]))
    borders = sorted({item["border"] for item in directions if item["border"]})
    peak_obs_all = None
    for item in peaks:
        obs = item.get("peak_observation")
        if obs and (peak_obs_all is None or obs["obs_value"] > peak_obs_all["obs_value"]):
            peak_obs_all = {**obs, "label": item["label"], "border": item["border"]}
    return {
        "pack_id": "energy",
        "title": "Elstrømme over Danmarks grænser",
        "unit": "MW",
        "source_line": source_line,
        "updated_at": updated_at,
        "kpis": {
            "observation_count": len(latest_rows),
            "direction_count": len(directions),
            "latest_period": latest_period,
            "peak_observation_mw": peak_obs_all["obs_value"] if peak_obs_all else None,
            "peak_observation_period": peak_obs_all["period"] if peak_obs_all else "",
            "peak_observation_label": peak_obs_all["label"] if peak_obs_all else "",
        },
        "borders": borders,
        "directions": directions,
        "series": series,
        "latest": latest,
        "peaks": peaks,
        "rows": table_rows,
        "meta": {
            "source_line": source_line,
            "updated_at": updated_at,
            "datasets": ["eu_energy_flows"],
            "license": "CC BY 4.0",
            "note": "Når samme retning har to målinger på samme tidspunkt, viser grafen summen. Summen er Europapostens beregning.",
        },
    }


def ted_country_stats(notices: list[dict]) -> list[dict]:
    buckets: dict[str, dict] = {}
    for row in notices:
        geo = str(row.get("geo_iso2") or "").upper() or "ukendt"
        bucket = buckets.setdefault(geo, {
            "geo_iso2": geo,
            "notice_count": 0,
            "valued_count": 0,
            "estimated_value_sum": 0.0,
        })
        bucket["notice_count"] += 1
        value = _as_float(row.get("estimated_value"))
        if value is not None:
            bucket["valued_count"] += 1
            bucket["estimated_value_sum"] += value
    stats = list(buckets.values())
    stats.sort(key=lambda row: (-row["notice_count"], row["geo_iso2"]))
    return stats


def parse_json_bytes(payload: bytes):
    return json.loads(payload.decode("utf-8"))


def preview_enabled() -> bool:
    flag = (os.environ.get("EU_DATA_SKIP_PREVIEW") or "").strip().lower()
    return flag not in {"1", "true", "yes", "ja"}


def public_get(url: str, timeout: int = 60, tries: int = 2) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "Europaposten-sync/1.0"}, method="GET")
    last_error = None
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", "replace")[:400]
            last_error = RuntimeError(f"Preview GET fejlede ({exc.code}) for {url}: {body}")
            if exc.code not in {429, 500, 502, 503, 504} or attempt == tries - 1:
                raise last_error from exc
        except urllib.error.URLError as exc:
            last_error = RuntimeError(f"Preview GET fejlede for {url}: {exc}")
            if attempt == tries - 1:
                raise last_error from exc
        time.sleep(min(20, 1.5 * (2 ** attempt)))
    raise last_error or RuntimeError(f"Preview GET fejlede for {url}")


def fetch_preview_mart(name: str) -> dict:
    rows: list[dict] = []
    meta = {}
    offset = 0
    source_line = ""
    updated_at = ""
    while offset <= PREVIEW_MAX_OFFSET:
        url = f"{PREVIEW_BASE}{name}?preview=true&offset={offset}"
        parsed = parse_json_bytes(public_get(url))
        if not isinstance(parsed, dict):
            raise ValueError(f"{name} preview er ikke et JSON-objekt")
        batch = extract_rows(parsed)
        meta = parsed.get("meta") if isinstance(parsed.get("meta"), dict) else meta
        if meta.get("attribution") and not source_line:
            source_line = str(meta.get("attribution") or "")
        if not batch:
            break
        rows.extend(batch)
        stamps = [str(row.get("_ingested_at") or "") for row in batch if row.get("_ingested_at")]
        if stamps:
            updated_at = max([updated_at, max(stamps)])
        limit = parsed.get("limit") or PREVIEW_PAGE
        if len(batch) < int(limit):
            break
        offset += len(batch)
        time.sleep(0.25)
    if not rows:
        raise ValueError(f"{name} preview havde ingen rækker")
    return {
        "dataset": name,
        "rows": rows,
        "row_count": len(rows),
        "source_line": source_line,
        "updated_at": updated_at,
        "meta": {
            "source_line": source_line,
            "updated_at": updated_at,
            "attribution": source_line,
        },
    }


def write_mart_packs(marts: dict) -> list[str]:
    PACK_DIR.mkdir(parents=True, exist_ok=True)
    written = []
    if "eu_energy_flows" in marts:
        write_json(PACK_DIR / "energy.json", build_energy_pack(marts["eu_energy_flows"]))
        written.append("packs/energy.json")
    if "ted_dk_eu_tenders" in marts:
        pack = build_ted_pack(marts["ted_dk_eu_tenders"], marts.get("ted_procurement_summary"))
        write_json(PACK_DIR / "ted.json", pack)
        written.append("packs/ted.json")
    if "eu_lobby_register_summary" in marts:
        write_json(PACK_DIR / "lobby.json", build_lobby_pack(marts["eu_lobby_register_summary"]))
        written.append("packs/lobby.json")
    if "eu_sanctions_summary" in marts:
        write_json(PACK_DIR / "sanctions.json", build_sanctions_pack(marts["eu_sanctions_summary"]))
        written.append("packs/sanctions.json")
    return written


def sync_preview() -> int:
    marts = {}
    for name in PREVIEW_MARTS:
        try:
            marts[name] = fetch_preview_mart(name)
            print(f"Hentede {name} fra preview-API ({marts[name]['row_count']} rækker)")
        except Exception as exc:
            print(f"Advarsel: {name} preview kunne ikke hentes ({exc}); beholder fallback-pakken.")
    if not marts:
        print("Preview-API gav ingen marts. Beholder committede fallback-filer.")
        return 0
    written = write_mart_packs(marts)
    files = existing_chart_files()
    packs = existing_pack_files()
    write_manifest("preview", "preview", files, packs)
    print(f"Opdaterede {len(written)} datapakker fra preview-API til {PACK_DIR.relative_to(ROOT)}")
    return 0


def fetch_optional_json(endpoint: str, bucket: str, access_key: str, secret_key: str,
                        keys_seen: set[str], name: str):
    candidates = []
    for template in MART_KEY_CANDIDATES:
        key = template.format(name=name)
        if key not in candidates:
            candidates.append(key)
    for key in candidates:
        if keys_seen and key not in keys_seen and not key.startswith("exports/europaposten/"):
            # Stadig prøv direkte GET: listen kan være begrænset til eksport-prefixet.
            pass
        payload = signed_get_optional(r2_url(endpoint, bucket, key), access_key, secret_key)
        if payload is None:
            continue
        try:
            parsed = parse_json_bytes(payload)
            extract_rows(parsed)
        except (ValueError, json.JSONDecodeError, UnicodeDecodeError) as exc:
            print(f"Advarsel: {key} kunne ikke læses ({exc}); springer over.")
            continue
        return key, parsed
    return None, None


def sync_news_signals(endpoint: str, bucket: str, prefix: str, access_key: str, secret_key: str,
                      listed_key: str | None) -> None:
    candidates = []
    if listed_key:
        candidates.append(listed_key)
    default_key = f"{prefix}news_signals.md"
    if default_key not in candidates:
        candidates.append(default_key)
    if "exports/europaposten/news_signals.md" not in candidates:
        candidates.append("exports/europaposten/news_signals.md")
    for key in candidates:
        payload = signed_get_optional(r2_url(endpoint, bucket, key), access_key, secret_key)
        if payload is None:
            continue
        try:
            text = payload.decode("utf-8")
        except UnicodeDecodeError:
            print(f"Advarsel: {key} er ikke gyldig UTF-8; beholder committed news_signals.md.")
            continue
        if not looks_like_signals_markdown(text):
            print(f"Advarsel: {key} ligner ikke news_signals.md; beholder den committede fil.")
            continue
        write_bytes(SIGNALS_PATH, text.encode("utf-8") if text.endswith("\n") else (text + "\n").encode("utf-8"))
        print(f"Hentede news_signals.md til {SIGNALS_PATH.relative_to(ROOT)}")
        return
    print("Advarsel: news_signals.md blev ikke fundet i R2; den committede fil er uændret.")


def existing_chart_files() -> list[str]:
    found = []
    for relative in CHART_FILES:
        if (JSON_DIR / relative).exists():
            found.append(relative)
    charts_dir = JSON_DIR / "charts"
    if charts_dir.exists():
        for path in sorted(charts_dir.glob("*.json")):
            relative = path.relative_to(JSON_DIR).as_posix()
            if relative not in found:
                found.append(relative)
    return found


def existing_pack_files() -> list[str]:
    found = []
    for relative in PACK_FILES:
        if (JSON_DIR / relative).exists():
            found.append(relative)
    if PACK_DIR.exists():
        for path in sorted(PACK_DIR.glob("*.json")):
            relative = path.relative_to(JSON_DIR).as_posix()
            if relative not in found:
                found.append(relative)
    return found


def write_manifest(prefix: str, source: str, files: list[str], packs: list[str]) -> None:
    manifest = {
        "synced_at": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "source": source,
        "prefix": prefix,
        "files": files,
        "packs": packs,
    }
    write_json(JSON_DIR / "manifest.json", manifest)


def sync(values: dict[str, str], prefix: str) -> int:
    endpoint = values["R2_ENDPOINT"]
    bucket = values["R2_BUCKET"]
    access_key = values["R2_ACCESS_KEY_ID"]
    secret_key = values["R2_SECRET_ACCESS_KEY"]
    keys = list_keys(endpoint, bucket, prefix, access_key, secret_key)
    json_relatives = []
    signals_key = None
    listed = set(keys)
    for key in keys:
        relative = safe_relative(prefix, key)
        if not relative:
            continue
        if relative.endswith(".json"):
            json_relatives.append((key, relative))
        elif relative == "news_signals.md" or relative.endswith("/news_signals.md"):
            signals_key = key
    if not json_relatives:
        raise RuntimeError(f"Ingen .json-filer under {prefix} i bucket {bucket}")

    JSON_DIR.mkdir(parents=True, exist_ok=True)
    written = []
    chart_files = []
    for key, relative in sorted(json_relatives, key=lambda item: item[1]):
        payload = signed_get(r2_url(endpoint, bucket, key), access_key, secret_key)
        parsed = parse_json_bytes(payload)  # afvis ugyldig JSON før filen lander
        dest = JSON_DIR / relative
        write_bytes(dest, payload)
        written.append(relative.replace("\\", "/"))
        if is_chart_pack(relative.replace("\\", "/"), parsed):
            chart_files.append(relative.replace("\\", "/"))

    keep = set(written) | {"manifest.json"} | set(existing_pack_files()) | set(CHART_FILES)
    for existing in JSON_DIR.rglob("*.json"):
        rel = existing.relative_to(JSON_DIR).as_posix()
        if rel not in keep and not rel.startswith("packs/"):
            existing.unlink()

    try:
        sync_news_signals(endpoint, bucket, prefix, access_key, secret_key, signals_key)
    except Exception as exc:
        print(f"Advarsel: news_signals.md kunne ikke synkroniseres ({exc}); den committede fil er uændret.")

    marts = {}
    for name in OPTIONAL_MARTS:
        try:
            key, parsed = fetch_optional_json(
                endpoint, bucket, access_key, secret_key, listed, name
            )
        except Exception as exc:
            print(f"Advarsel: {name} kunne ikke hentes ({exc}); beholder fallback-pakken.")
            continue
        if parsed is None:
            print(f"Advarsel: {name} blev ikke fundet i R2; beholder fallback-pakken.")
            continue
        marts[name] = parsed
        print(f"Hentede {name} fra {key}")

    write_mart_packs(marts)

    files = chart_files or existing_chart_files()
    packs = existing_pack_files()
    write_manifest(prefix, "r2", files, packs)
    print(f"Synkroniserede {len(written)} JSON-filer fra R2 til {JSON_DIR.relative_to(ROOT)}")
    return 0


def main() -> int:
    values, prefix, missing = env_config()
    if missing:
        print("Springer R2-sync over: " + ", ".join(missing) + " mangler.")
        if not preview_enabled():
            print("Springer preview-API over. Beholder committede fallback-filer.")
            return 0
        try:
            return sync_preview()
        except Exception as exc:
            print(f"Preview-sync fejlede: {exc}. Beholder committede fallback-filer.")
            return 0
    try:
        return sync(values, prefix)
    except Exception as exc:
        print(f"R2-sync fejlede: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
