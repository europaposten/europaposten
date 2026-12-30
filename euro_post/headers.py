"""Security headers and cache policy for The Euro Post Worker."""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

HASHED_STATIC_RE = re.compile(r"^/static/.+\.[0-9a-f]{8,}\.(?:css|js)$")
HASHED_IMAGE_RE = re.compile(r"^/billeder/r/[0-9a-f]{8,}/")

CSP = (
    "default-src 'self'; "
    "script-src 'self' 'unsafe-inline' https://www.googletagmanager.com "
    "https://www.google-analytics.com https://*.googletagmanager.com "
    "https://*.google-analytics.com https://static.cloudflareinsights.com; "
    "style-src 'self'; "
    "img-src 'self' data: https://www.google-analytics.com "
    "https://www.googletagmanager.com https://*.google-analytics.com "
    "https://*.googletagmanager.com; "
    "font-src 'self'; "
    "connect-src 'self' https://www.google-analytics.com "
    "https://*.google-analytics.com https://*.analytics.google.com "
    "https://www.googletagmanager.com https://*.googletagmanager.com "
    "https://cloudflareinsights.com https://*.cloudflareinsights.com; "
    "frame-ancestors 'self'; "
    "base-uri 'self'; "
    "form-action 'self'; "
    "object-src 'none'"
)

SECURITY_HEADERS = {
    "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
    "Content-Security-Policy": CSP,
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=(), payment=(), usb=()",
    "X-Frame-Options": "SAMEORIGIN",
}

HTML_CACHE = "public, max-age=60, must-revalidate"
ASSET_CACHE = "public, max-age=31536000, immutable"
SHORT_CACHE = "public, max-age=0, must-revalidate"


def cache_control_for(path: str, content_type: str | None = None) -> str:
    path_only = (path or "/").split("?", 1)[0]
    if HASHED_STATIC_RE.match(path_only) or HASHED_IMAGE_RE.match(path_only):
        return ASSET_CACHE
    ctype = (content_type or "").lower()
    if "text/html" in ctype or path_only.endswith("/") or path_only.endswith(".html") or path_only in ("/", ""):
        return HTML_CACHE
    if path_only.endswith((".css", ".js", ".png", ".jpg", ".jpeg", ".webp", ".avif", ".svg", ".ico", ".woff", ".woff2")):
        return SHORT_CACHE
    return HTML_CACHE


def fingerprint_name(filename: str, content: bytes) -> str:
    digest = hashlib.sha256(content).hexdigest()[:8]
    stem, dot, ext = filename.rpartition(".")
    if not dot:
        return f"{filename}.{digest}"
    return f"{stem}.{digest}.{ext}"


def fingerprint_static(static_dir: Path, out_static: Path) -> dict[str, str]:
    """Copy CSS/JS to hashed names. Returns {'/static/style.css': '/static/style.abcd1234.css'}."""
    mapping: dict[str, str] = {}
    for src in sorted(static_dir.rglob("*")):
        if not src.is_file() or src.suffix.lower() not in {".css", ".js"}:
            continue
        rel = src.relative_to(static_dir).as_posix()
        hashed = fingerprint_name(src.name, src.read_bytes())
        dest_rel = str(Path(rel).with_name(hashed).as_posix())
        dest = out_static / dest_rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(src.read_bytes())
        mapping[f"/static/{rel}"] = f"/static/{dest_rel}"
    return mapping


def rewrite_asset_urls(html: str, mapping: dict[str, str]) -> str:
    for old, new in mapping.items():
        html = html.replace(old, new)
    return html
