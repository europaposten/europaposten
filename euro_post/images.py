"""Responsive WebP/AVIF variants for The Euro Post article and teaser images."""
from __future__ import annotations

import hashlib
import shutil
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

try:
    from PIL import Image, features
except ImportError:  # pragma: no cover
    Image = None
    features = None

WIDTHS = (480, 960, 1600)
RASTER = {".jpg", ".jpeg", ".png", ".webp"}
IMAGE_INFO: dict[str, dict] = {}

SIZES_LEAD = "(min-width: 901px) 740px, 100vw"
SIZES_SIDE = "(min-width: 901px) 380px, (min-width: 601px) 50vw, 100vw"
SIZES_CARD = "(min-width: 901px) 370px, (min-width: 601px) 50vw, 100vw"
SIZES_LIST = "(min-width: 641px) 200px, 112px"
SIZES_ARTICLE = "(min-width: 760px) 720px, 100vw"


def _avif_ok() -> bool:
    return bool(features and features.check("avif"))


def _file_hash(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def _svg_size(path: Path) -> tuple[int, int] | None:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return None
    import re
    w = re.search(r'\bwidth="([\d.]+)', text)
    h = re.search(r'\bheight="([\d.]+)', text)
    if w and h:
        return max(1, int(float(w.group(1)))), max(1, int(float(h.group(1))))
    vb = re.search(r'viewBox="[\d.\-]+\s+[\d.\-]+\s+([\d.]+)\s+([\d.]+)"', text)
    if vb:
        return max(1, int(float(vb.group(1)))), max(1, int(float(vb.group(2))))
    return None


def _save_variant(im: "Image.Image", dest: Path, fmt: str) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if fmt == "WEBP":
        im.save(dest, "WEBP", quality=78, method=4)
    elif fmt == "AVIF":
        im.save(dest, "AVIF", quality=50)
    else:
        raise ValueError(fmt)


def _prepare_raster(im: "Image.Image") -> "Image.Image":
    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
        return im.convert("RGBA")
    return im.convert("RGB")


def generate_for_file(src: Path, public_url: str, out_root: Path, cache_dir: Path) -> dict | None:
    suffix = src.suffix.lower()
    if suffix == ".svg":
        size = _svg_size(src)
        info = {"w": size[0] if size else None, "h": size[1] if size else None,
                "svg": True, "original": public_url, "variants": {}}
        IMAGE_INFO[public_url] = info
        return info
    if suffix not in RASTER or Image is None:
        return None
    digest = _file_hash(src)
    try:
        with Image.open(src) as raw:
            raw.load()
            orig_w, orig_h = raw.size
            prepared = _prepare_raster(raw)
    except Exception as exc:  # a broken image must not stop the build
        print(f"Advarsel: kunne ikke læse {src}: {exc}")
        return None

    widths = [w for w in WIDTHS if w < orig_w] or [orig_w]
    if orig_w not in widths and orig_w < WIDTHS[0]:
        widths = [orig_w]
    formats = ["webp"]
    if _avif_ok():
        formats.append("avif")

    variants: dict[str, list[tuple[int, str]]] = {fmt: [] for fmt in formats}
    jobs = []

    def _one(fmt: str, width: int) -> tuple[str, int, str]:
        height = max(1, round(orig_h * width / orig_w))
        cache_name = f"{digest}-{width}.{fmt}"
        cache_path = cache_dir / cache_name
        public_path = f"/billeder/r/{digest}/{src.stem}-{width}.{fmt}"
        dest = out_root / public_path.lstrip("/")
        if cache_path.is_file():
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(cache_path, dest)
            return fmt, width, public_path
        resized = prepared.resize((width, height), Image.LANCZOS)
        tmp = cache_path.with_suffix(cache_path.suffix + ".tmp")
        _save_variant(resized, tmp, fmt.upper())
        tmp.replace(cache_path)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(cache_path, dest)
        return fmt, width, public_path

    cache_dir.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        for fmt in formats:
            for width in widths:
                jobs.append(pool.submit(_one, fmt, width))
        for fut in as_completed(jobs):
            fmt, width, public_path = fut.result()
            variants[fmt].append((width, public_path))
    for fmt in variants:
        variants[fmt].sort()

    info = {
        "w": orig_w,
        "h": orig_h,
        "svg": False,
        "original": public_url,
        "hash": digest,
        "variants": variants,
        "og_ok": suffix in {".jpg", ".jpeg", ".png"},
    }
    IMAGE_INFO[public_url] = info
    return info


def collect_sources(articles_by_cc: dict, images_dir: Path, content_dir: Path) -> list[tuple[Path, str]]:
    seen: dict[str, Path] = {}
    for cc, arts in articles_by_cc.items():
        for article in arts:
            if not article.illustration:
                continue
            url = article.image_url
            src = article.illustration_source
            if src is None and getattr(article, "generated_svg", None) is not None:
                src = content_dir.parent / "public-euro-post" / "billeder" / article.illustration
            if src and Path(src).is_file():
                seen[url] = Path(src)
            # Inline images in the body.
            import re
            for name in re.findall(r'src="/billeder/([^"]+)"', article.body_html or ""):
                path = images_dir / name
                if path.is_file():
                    seen[f"/billeder/{name}"] = path
            if article.illustration.startswith("grafik/"):
                gsrc = content_dir / cc / "grafik" / article.illustration[len("grafik/"):]
                if gsrc.is_file():
                    seen[article.image_url] = gsrc
    # Also convert remaining rasters in content/billeder so search/index images work.
    if images_dir.exists():
        for path in images_dir.iterdir():
            if path.is_file() and path.suffix.lower() in RASTER | {".svg"}:
                seen.setdefault(f"/billeder/{path.name}", path)
    return [(src, url) for url, src in seen.items()]


def build_variants(articles_by_cc: dict, images_dir: Path, content_dir: Path, out_root: Path, cache_dir: Path) -> None:
    IMAGE_INFO.clear()
    sources = collect_sources(articles_by_cc, images_dir, content_dir)
    # Generated SVGs are written during the edition loop; register them afterwards if needed.
    for src, url in sources:
        generate_for_file(src, url, out_root, cache_dir)


def register_generated_svg(path: Path, public_url: str) -> None:
    if public_url not in IMAGE_INFO:
        generate_for_file(path, public_url, path.parent.parent, path.parent)


def _srcset(pairs: list[tuple[int, str]]) -> str:
    return ", ".join(f"{url} {width}w" for width, url in pairs)


def picture_html(
    public_url: str,
    alt: str,
    *,
    sizes: str,
    css_class: str = "",
    lazy: bool = True,
    priority: bool = False,
    esc=None,
) -> str:
    if not public_url:
        return ""
    escape = esc or (lambda s: s)
    info = IMAGE_INFO.get(public_url) or {}
    w, h = info.get("w"), info.get("h")
    dim = f' width="{w}" height="{h}"' if w and h else ""
    cls = f' class="{escape(css_class)}"' if css_class else ""
    loading = ""
    if priority:
        loading = ' fetchpriority="high"'
    elif lazy:
        loading = ' loading="lazy"'
    img = (
        f'<img{cls} src="{escape(public_url)}" alt="{escape(alt)}"{dim}{loading}>'
    )
    variants = info.get("variants") or {}
    if info.get("svg") or not variants:
        return img
    sources = []
    if variants.get("avif"):
        sources.append(
            f'<source type="image/avif" srcset="{escape(_srcset(variants["avif"]))}" sizes="{escape(sizes)}">'
        )
    if variants.get("webp"):
        sources.append(
            f'<source type="image/webp" srcset="{escape(_srcset(variants["webp"]))}" sizes="{escape(sizes)}">'
        )
    if not sources:
        return img
    return "<picture>" + "".join(sources) + img + "</picture>"


INLINE_IMG_RE = __import__("re").compile(
    r'<img([^>]*?)src="(/billeder/[^"]+)"([^>]*)>',
)


def rewrite_inline_pictures(html: str, esc=None) -> str:
    """Turn inline article images into <picture> with the same fallback original."""
    if not html:
        return html

    def repl(match):
        before, src, after = match.group(1), match.group(2), match.group(3)
        attrs = before + after
        alt_m = __import__("re").search(r'alt="([^"]*)"', attrs)
        alt = alt_m.group(1) if alt_m else ""
        return picture_html(src, alt, sizes=SIZES_ARTICLE, lazy=True, priority=False, esc=esc)

    return INLINE_IMG_RE.sub(repl, html)


def og_image_url(public_url: str, fallback: str) -> str:
    info = IMAGE_INFO.get(public_url) or {}
    if info.get("og_ok"):
        return public_url
    lower = public_url.lower()
    if lower.endswith((".jpg", ".jpeg", ".png")):
        return public_url
    return fallback
