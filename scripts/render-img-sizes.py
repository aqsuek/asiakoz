#!/usr/bin/env python3
"""Add width/height to local <img> tags on static pages that lack them.

Why: without them the browser does not know the picture's shape until it loads and the
page jumps (layout shift). Found 30.11.2026 on doctor pages, the doctors list, news and
the logo on every page. Sizes are read from the image files (PNG, JPEG, WebP headers).
Runs from build-seo.py.
"""
from __future__ import annotations

import re
import struct
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@lru_cache(maxsize=None)
def size_of(path: Path) -> tuple[int, int] | None:
    try:
        b = path.read_bytes()[:256 * 1024]
    except OSError:
        return None
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", b[16:24])
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
        kind = b[12:16]
        if kind == b"VP8 ":
            w, h = struct.unpack("<HH", b[26:30])
            return w & 0x3FFF, h & 0x3FFF
        if kind == b"VP8L":
            v = int.from_bytes(b[21:25], "little")
            return (v & 0x3FFF) + 1, ((v >> 14) & 0x3FFF) + 1
        if kind == b"VP8X":
            return int.from_bytes(b[24:27], "little") + 1, int.from_bytes(b[27:30], "little") + 1
    if b[:2] == b"\xff\xd8":
        i = 2
        while i < len(b) - 9:
            if b[i] != 0xFF:
                i += 1
                continue
            marker = b[i + 1]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w = struct.unpack(">HH", b[i + 5:i + 9])
                return w, h
            i += 2 + struct.unpack(">H", b[i + 2:i + 4])[0]
    return None


ASSET = re.compile(r'((?:src|poster)=")((?:\.\./)+[^"?:]+\.(?:png|jpe?g|webp|svg|mp4))')


def absolutize(page: Path, t: str) -> str:
    """Relative ../images paths copied from RU pages break under /kk/ (found 30.11.2026:
    doctor photos 404 on /kk/doctor-*/). Point them at the site root when they do."""
    def one(m: re.Match) -> str:
        rel = m.group(2)
        if (page.parent / rel).resolve().exists():
            return m.group(0)
        root_path = "/" + re.sub(r"^(\.\./)+", "", rel)
        return m.group(1) + root_path if (ROOT / root_path.lstrip("/")).exists() else m.group(0)

    return ASSET.sub(one, t)


def fix(page: Path, t: str) -> str:
    t = absolutize(page, t)

    def tag(m: re.Match) -> str:
        s = m.group(0)
        if re.search(r"\bwidth=", s) or re.search(r"\bheight=", s):
            return s
        src = re.search(r'\bsrc="([^"]+)"', s)
        if not src or src.group(1).startswith(("http", "data:")):
            return s
        rel = src.group(1).split("?")[0]
        f = (ROOT / rel.lstrip("/")) if rel.startswith("/") else (page.parent / rel).resolve()
        wh = size_of(f)
        if not wh:
            return s
        return s.replace("<img", f'<img width="{wh[0]}" height="{wh[1]}"', 1)

    return re.sub(r"<img\b[^>]*>", tag, t)


def main() -> None:
    n = 0
    for page in ROOT.glob("**/index.html"):
        if any(p in page.parts for p in ("node_modules", "asiakoz-homepage", ".git")):
            continue
        t = page.read_text(encoding="utf-8")
        if 'id="root"' in t:
            continue
        new = fix(page, t)
        # Link previews (WhatsApp, Telegram) need a picture; legal and FAQ pages had none.
        if "og:image" not in new and 'http-equiv="refresh"' not in new and "</title>" in new:
            new = new.replace("</title>", '</title>\n  <meta property="og:image" content="https://asiakoz.com/images/clinic-building.png" />', 1)
        if new != t:
            page.write_text(new, encoding="utf-8")
            n += 1
    print(f"img sizes: {n} pages")


if __name__ == "__main__":
    main()
