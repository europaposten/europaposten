#!/usr/bin/env python3
"""Hent Europapostens statiske eksporter fra Cloudflare R2.

Læser R2_ENDPOINT, R2_BUCKET, R2_ACCESS_KEY_ID og R2_SECRET_ACCESS_KEY.
Valgfri prefix: R2_EXPORT_PREFIX (standard: exports/europaposten/).

Uden de fire R2-variabler afsluttes scriptet med kode 0, så lokal udvikling
og PR-CI kan bygge sitet med de committede fallback-filer.

Med nøgler hentes alle .json-filer til static/data/eu-platform/ (plus
manifest.json) og news_signals.md til docs/eu-data-signals/news_signals.md.

Kun Python-standardbiblioteket. Signering er AWS Signature Version 4 mod
R2's S3-kompatible API (path-style, region auto).
"""
from __future__ import annotations

import datetime as dt
import hashlib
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
SIGNALS_PATH = ROOT / "docs" / "eu-data-signals" / "news_signals.md"
DEFAULT_PREFIX = "exports/europaposten/"
REQUIRED = ("R2_ENDPOINT", "R2_BUCKET", "R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY")
EMPTY_SHA256 = hashlib.sha256(b"").hexdigest()
S3_NS = {"s3": "http://s3.amazonaws.com/doc/2006-03-01/"}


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


def sync(values: dict[str, str], prefix: str) -> int:
    endpoint = values["R2_ENDPOINT"]
    bucket = values["R2_BUCKET"]
    access_key = values["R2_ACCESS_KEY_ID"]
    secret_key = values["R2_SECRET_ACCESS_KEY"]
    keys = list_keys(endpoint, bucket, prefix, access_key, secret_key)
    json_relatives = []
    signals_key = None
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
    for key, relative in sorted(json_relatives, key=lambda item: item[1]):
        payload = signed_get(r2_url(endpoint, bucket, key), access_key, secret_key)
        json.loads(payload.decode("utf-8"))  # afvis ugyldig JSON før filen lander
        dest = JSON_DIR / relative
        write_bytes(dest, payload)
        written.append(relative.replace("\\", "/"))

    keep = set(written) | {"manifest.json"}
    for existing in JSON_DIR.rglob("*.json"):
        rel = existing.relative_to(JSON_DIR).as_posix()
        if rel not in keep:
            existing.unlink()

    if signals_key:
        markdown = signed_get(r2_url(endpoint, bucket, signals_key), access_key, secret_key)
        write_bytes(SIGNALS_PATH, markdown)
        print(f"Hentede news_signals.md til {SIGNALS_PATH.relative_to(ROOT)}")
    else:
        print("Advarsel: news_signals.md blev ikke fundet i R2; den committede fil er uændret.")

    manifest = {
        "synced_at": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "source": "r2",
        "prefix": prefix,
        "files": written,
    }
    write_bytes(JSON_DIR / "manifest.json", (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    print(f"Synkroniserede {len(written)} JSON-filer fra R2 til {JSON_DIR.relative_to(ROOT)}")
    return 0


def main() -> int:
    values, prefix, missing = env_config()
    if missing:
        print("Springer R2-sync over: " + ", ".join(missing) + " mangler. Beholder committede fallback-filer.")
        return 0
    try:
        return sync(values, prefix)
    except Exception as exc:
        print(f"R2-sync fejlede: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
