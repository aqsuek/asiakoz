#!/usr/bin/env python3
"""Small site-wide fixes from the 30.11.2026 audit, applied to static pages after every build.

- <img>/<link rel=preload> of a PNG use the WebP twin when it exists (hero photos were 183 KB PNG)
- header/footer logo uses an 80px-high WebP instead of the 1024px PNG
- doctor photos with an empty alt get the doctor's name
- images inside links with an empty alt get the link target's title (cards were empty links)
- target="_blank" links always carry rel="noopener"
- inline 11px text becomes 12px
- review videos load nothing until played (preload="none") and show a poster frame
Runs from build-seo.py.
"""
from __future__ import annotations

import html as H
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

DOCTORS = {
    "orel": ("Орел Талип", "Орел Талип"), "orel-talip": ("Орел Талип", "Орел Талип"),
    "mehmet-esat-teker": ("Мехмет Есат Текер", "Мехмет Есат Текер"),
    "musay": ("Нурмухамед Мусай", "Нұрмұхамед Мусай"),
    "kadyr-kyrboga": ("Кадыр Кырбога", "Қадыр Қырбога"),
    "ali-keskin": ("Али Кескин", "Али Кескин"),
    "aliya": ("Алия Усманова", "Алия Усманова"),
    "nazgul": ("Назгуль Сагындыкова", "Назгуль Сагындыкова"), "nazgul-sagyndykova": ("Назгуль Сагындыкова", "Назгуль Сагындыкова"),
    "erol": ("Эрол Джошкун", "Эрол Джошкун"), "erol-joshkun": ("Эрол Джошкун", "Эрол Джошкун"),
}
LOGO = "/images/logo-asiakoz-h80.webp"
_titles: dict[str, str] = {}


def page_title(href: str) -> str:
    if href in _titles:
        return _titles[href]
    f = ROOT / href.strip("/") / "index.html"
    title = ""
    if f.exists():
        m = re.search(r"<title>(.*?)</title>", f.read_text(encoding="utf-8"), re.S)
        if m:
            title = re.sub(r"\s*[|—]\s*(AsiaKoz|Азияк[оө]з).*$", "", H.unescape(m.group(1)).strip())
    _titles[href] = title
    return title


def webp_twin(src: str) -> str:
    path, _, q = src.partition("?")
    if not path.startswith("/images/") or not path.endswith(".png") or "logo" in path:
        return src
    w = ROOT / (path[1:-4] + ".webp")
    p = ROOT / path[1:]
    if w.exists() and p.exists() and w.stat().st_size < p.stat().st_size:
        return path[:-4] + ".webp" + (("?" + q) if q else "")
    return src


def polish(t: str, kk: bool) -> str:
    # 1. PNG -> WebP in images and preloads (not in og/twitter meta)
    t = re.sub(r'(<img\b[^>]*\bsrc=")([^"]+)(")', lambda m: m.group(1) + webp_twin(m.group(2)) + m.group(3), t)
    t = re.sub(r'(<link rel="preload" as="image" href=")([^"]+)(")', lambda m: m.group(1) + webp_twin(m.group(2)) + m.group(3), t)
    t = re.sub(r'(<source\b[^>]*\bsrcset=")([^"]+\.png[^"]*)(")', lambda m: m.group(1) + webp_twin(m.group(2)) + m.group(3), t)

    # 2. logo
    def logo(m: re.Match) -> str:
        tag = re.sub(r'src="/images/logo-asiakoz\.png[^"]*"', f'src="{LOGO}"', m.group(0))
        tag = re.sub(r'\swidth="\d+"', "", tag)
        tag = re.sub(r'\sheight="\d+"', "", tag)
        return tag.replace("<img", '<img width="229" height="40"', 1)
    t = re.sub(r'<img\b[^>]*src="/images/logo-asiakoz\.png[^"]*"[^>]*>', logo, t)

    # 3. doctor photos
    def doc_alt(m: re.Match) -> str:
        tag = m.group(0)
        s = re.search(r'src="[^"]*(?:doctor-|doctors/)([a-z-]+)\.(?:png|webp|jpg)', tag)
        if not s:
            return tag
        names = DOCTORS.get(s.group(1))
        return tag.replace('alt=""', f'alt="{names[1] if kk else names[0]}"') if names else tag
    t = re.sub(r'<img\b[^>]*alt=""[^>]*>', doc_alt, t)

    # 4. images inside links
    def link_img(m: re.Match) -> str:
        a, inner = m.group(1), m.group(2)
        if 'alt=""' not in inner or re.sub(r"<[^>]+>", "", inner).strip():
            return m.group(0)
        href = re.search(r'href="(/[^"#?]*)"', a)
        title = page_title(href.group(1)) if href else ""
        return a + inner.replace('alt=""', f'alt="{H.escape(title, quote=True)}"', 1) + "</a>" if title else m.group(0)
    t = re.sub(r'(<a\b[^>]*>)(\s*<img\b[^>]*>\s*)</a>', link_img, t)

    # 5. noopener
    def rel(m: re.Match) -> str:
        tag = m.group(0)
        if "noopener" in tag:
            return tag
        if re.search(r'\srel="', tag):
            return re.sub(r'\srel="([^"]*)"', r' rel="\1 noopener"', tag, count=1)
        return tag.replace(' target="_blank"', ' target="_blank" rel="noopener"', 1)
    t = re.sub(r'<a\b[^>]*target="_blank"[^>]*>', rel, t)

    # 5b. «О клинике» opens the About page, not a home-page anchor
    # Every menu item opens its own page, not a home-page block (owner's request 30.11.2026).
    for anchor, page in (("about", "o-klinike"), ("services", "uslugi"), ("doctors", "doctors"),
                         ("reviews", "otzyvy-asiakoz-almaty"), ("contacts", "kontakty")):
        t = t.replace(f'href="/#{anchor}"', f'href="/{page}/"').replace(f'href="/kk/#{anchor}"', f'href="/kk/{page}/"')

    # 6. tiny inline text
    t = re.sub(r"font-size:\s*11px", "font-size:12px", t)

    # 7. videos
    def video(m: re.Match) -> str:
        tag, body = m.group(1), m.group(2)
        src = re.search(r'src="(/images/[^"?]+\.mp4)', tag + body)
        if not src:
            return m.group(0)
        tag = re.sub(r'\spreload="\w+"', "", tag).replace("<video", '<video preload="none"', 1)
        poster = src.group(1)[:-4] + ".poster.webp"
        if "poster=" not in tag and (ROOT / poster[1:]).exists():
            tag = tag.replace("<video", f'<video poster="{poster}"', 1)
        return tag + body + "</video>"
    t = re.sub(r"(<video\b[^>]*>)(.*?)</video>", video, t, flags=re.S)
    return t


def main() -> None:
    n = 0
    for page in [*ROOT.glob("**/index.html"), ROOT / "404.html"]:
        if not page.exists() or any(p in page.parts for p in ("node_modules", "asiakoz-homepage", ".git")):
            continue
        t = page.read_text(encoding="utf-8")
        if 'id="root"' in t:
            continue
        new = polish(t, kk=page.relative_to(ROOT).parts[0] == "kk")
        if new != t:
            page.write_text(new, encoding="utf-8")
            n += 1
    print(f"polish: {n} pages")


if __name__ == "__main__":
    main()
