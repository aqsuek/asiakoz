#!/usr/bin/env python3
"""Last-pass SEO fixes that other generators would otherwise undo.

Runs from build-seo.py right before trim_long_titles().
1. Root *.html redirect stubs that point at another redirect get the final target.
2. Hand-picked title / description / H1 overrides (query ownership, length).
3. Generic length rules: titles > 60 drop " | AsiaKoz"; descriptions > 160
   are cut at a sentence (or comma) boundary.
"""
from __future__ import annotations

import html as htmllib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP = {".git", "node_modules", "asiakoz-homepage", "assets", "scripts", "admin", "asiakoz-admin", "graphify-out"}
SUFFIX = " | AsiaKoz"

# path (relative dir) -> overrides
OVERRIDES: dict[str, dict] = {
    # /almaty/ owns «глазная клиника в Алматы»; this page now owns «офтальмолог (окулист) Алматы».
    "glaznaya-klinika-almaty": {
        "title": "Офтальмолог в Алматы — приём турецкого врача, 20 000 ₸",
        "desc": "Приём офтальмолога (окулиста) в Алматы: турецкие врачи AsiaKoz, полная диагностика и переводчик — 20 000 ₸. Катаракта, лазер, сетчатка, дети. Райымбека, 176А.",
        "h1": "Офтальмолог (окулист) в Алматы",
        "replace": [("Глазная клиника (Алматы)", "Офтальмолог (Алматы)")],
    },
    "kk/glaznaya-klinika-almaty": {
        "title": "Алматыдағы көз дәрігері (офтальмолог) — қабылдау 20 000 ₸",
        "desc": "Алматыдағы офтальмолог (окулист) қабылдауы: AsiaKoz түрік дәрігерлері, толық диагностика мен аудармашы — 20 000 ₸. Катаракта, лазер, тор қабық, балалар.",
        "h1": "Алматыдағы көз дәрігері (офтальмолог, окулист)",
        "replace": [("Көз клиникасы (Алматы)", "Офтальмолог (Алматы)")],
    },
    "zamena-hrustalika-almaty": {
        "title": "Замена хрусталика в Алматы — цена от 450 000 ₸",
    },
    "kontakty": {"title": "Контакты AsiaKoz — клиники в Алматы, Актау и Шымкенте"},
    # Kazakh search wording (07.12.2026): «қылилық операциясы», «көзге лазер», «көз дәрігері».
    "kk/kosoglazie": {
        "title": "Қылилық операциясы Алматыда — балалар мен ересектер",
        "h1": "Алматыда қылилық операциясы және емі",
    },
    "kk/kosoglazie-aktau": {
        "title": "Қылилық операциясы Ақтауда — балалар мен ересектер",
        "h1": "Ақтауда қылилық операциясы және емі",
    },
    "kk/kosoglazie-shymkent": {
        "title": "Қылилық операциясы Шымкентте — балалар мен ересектер",
        "h1": "Шымкентте қылилық операциясы және емі",
    },
    "kk/laser": {"title": "Көзге лазер Алматыда — ReLEx SMILE, бағасы"},
    "kk/lazer-aktau": {
        "title": "Көзге лазер Ақтауда — ReLEx SMILE, бағасы",
        "h1": "Ақтауда көзге лазер — ReLEx SMILE",
    },
    "kk/lazer-shymkent": {
        "title": "Көзге лазер Шымкентте — LASIK және PRK, бағасы",
        "h1": "Шымкентте көзге лазер — LASIK және PRK",
    },
    "kk/kontakty": {"title": "AsiaKoz байланыс — Алматы, Ақтау, Шымкент клиникалары"},
    "o-klinike": {"title": "О клинике AsiaKoz — Алматы, Актау, Шымкент"},
    "kk/o-klinike": {"title": "AsiaKoz клиникасы туралы — Алматы, Ақтау, Шымкент"},
    "diabeticheskaya-katarakta-almaty": {"title": "Диабетическая катаракта в Алматы — диагностика и лечение"},
    "diagnostika-shymkent": {"title": "Проверка зрения в Шымкенте — офтальмолог, от 20 000 ₸"},
    "lazer-shymkent": {"title": "Лазерная коррекция в Шымкенте — LASIK от 300 000 ₸, PRK"},
    "lazernaya-koagulyatsiya-setchatki-almaty": {"title": "Лазерная коагуляция сетчатки в Алматы | AsiaKoz"},
    "vmd-almaty": {"title": "ВМД (макулярная дегенерация) в Алматы — лечение"},
    "kk/prices": {"title": "AsiaKoz бағалары — қабылдау, катаракта, лазер"},
}

REFRESH_RE = re.compile(r'http-equiv="refresh"\s+content="0;\s*url=([^"]+)"', re.I)


def target_of(path: Path) -> str | None:
    if not path.exists():
        return None
    m = REFRESH_RE.search(path.read_text(encoding="utf-8", errors="ignore"))
    return m.group(1) if m else None


def resolve(url: str, depth: int = 0) -> str:
    if depth > 5:
        return url
    rel = url.replace("https://asiakoz.com", "").split("#", 1)[0]
    if not rel.startswith("/"):
        return url
    page = ROOT / rel.strip("/") / "index.html" if rel.endswith("/") else ROOT / rel.lstrip("/")
    nxt = target_of(page)
    if not nxt or nxt == url:
        return url
    return resolve(nxt, depth + 1)


def collapse_root_redirects() -> None:
    for path in ROOT.glob("*.html"):
        t = target_of(path)
        if not t:
            continue
        final = resolve(t)
        if final == t:
            continue
        final_path = final.replace("https://asiakoz.com", "")
        text = path.read_text(encoding="utf-8")
        canon = "https://asiakoz.com" + final_path.split("#", 1)[0]
        text = re.sub(r'(rel="canonical"\s+href=")[^"]*(")', rf"\g<1>{canon}\2", text)
        text = re.sub(r'(http-equiv="refresh"\s+content="0;\s*url=)[^"]*(")', rf"\g<1>{final_path}\2", text)
        text = re.sub(r"location\.replace\([^)]*\)", f'location.replace("{final_path}")', text)
        path.write_text(text, encoding="utf-8")
        print(f"redirect chain: {path.name} → {final_path}")


def get_title(text: str) -> str | None:
    m = re.search(r"<title>([^<]*)</title>", text)
    return m.group(1) if m else None


def get_desc(text: str) -> str | None:
    m = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', text, re.I)
    return m.group(1) if m else None


def swap(text: str, old: str, new: str) -> str:
    if not old or old == new:
        return text
    text = text.replace(f"<title>{old}</title>", f"<title>{new}</title>")
    text = text.replace(f'"{old}"', f'"{new}"')
    esc_old, esc_new = htmllib.escape(old, quote=True), htmllib.escape(new, quote=True)
    if esc_old != old:
        text = text.replace(f'"{esc_old}"', f'"{esc_new}"')
    return text


def cut_desc(desc: str, limit: int = 160) -> str:
    plain = htmllib.unescape(desc)
    if len(plain) <= limit:
        return desc
    head = plain[:limit]
    for sep in (". ", "; "):
        i = head.rfind(sep)
        if i >= 100:
            return htmllib.escape(head[: i + 1].strip(), quote=False)
    i = head.rfind(", ")
    if i >= 100:
        return htmllib.escape(head[:i].strip() + ".", quote=False)
    i = head.rfind(" ")
    return htmllib.escape(head[:i].rstrip(",.;:—- ") + ".", quote=False)


def process(path: Path) -> None:
    rel = str(path.parent.relative_to(ROOT))
    text = path.read_text(encoding="utf-8")
    if REFRESH_RE.search(text):
        return
    orig = text
    ov = OVERRIDES.get(rel, {})
    title = get_title(text)
    if title is not None:
        new_title = ov.get("title", title)
        if len(new_title) > 60 and new_title.endswith(SUFFIX):
            new_title = new_title[: -len(SUFFIX)]
        text = swap(text, title, new_title)
    desc = get_desc(text)
    if desc is not None:
        new_desc = ov.get("desc") or cut_desc(desc)
        text = swap(text, desc, new_desc)
    if ov.get("h1"):
        text = re.sub(r"(<h1[^>]*>)[^<]*(</h1>)", rf"\g<1>{ov['h1']}\2", text, count=1)
    for a, b in ov.get("replace", []):
        text = text.replace(a, b)
    if text != orig:
        path.write_text(text, encoding="utf-8")


def main() -> None:
    collapse_root_redirects()
    for path in ROOT.rglob("index.html"):
        if any(p in SKIP for p in path.relative_to(ROOT).parts):
            continue
        process(path)
    print("seo overrides applied")


if __name__ == "__main__":
    main()
