#!/usr/bin/env python3
"""Rewrite stub FAQ answers into answer-engine friendly ones (data/faq-aeo.json).

Why: many generated FAQ answers were one-liners like «Дәрігер айтады», «Көрсеткіш бойынша»,
«Иә.» — nothing an answer engine can quote. Each rule replaces such an answer with a short
one that opens with the concrete fact (minutes, days, price, list) and only then says that
the personal plan is set after diagnostics. Optionally it also rewrites a telegraphic
question («Бағасы?») into a full one, or drops a stub that duplicates a better question.

Works on the built HTML, on both the visible <details> block and FAQPage JSON-LD, so it
covers every generator layer at once. Runs last in build-seo.py. Idempotent: after a run
the old question/answer pairs are gone, so a second run changes nothing.
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "faq-aeo.json"
SKIP_DIRS = {"node_modules", "asiakoz-homepage", "graphify-out", "admin", "asiakoz-admin", "marketing", ".git"}

CITY = {
    "almaty": {
        "kk": {"city": "Алматы", "addr": "Алматы, Райымбек даңғылы, 176А"},
        "ru": {"city": "Алматы", "in_city": "в Алматы", "addr": "Алматы, проспект Райымбека, 176А"},
        "wa": "+7 700 360 01 80",
    },
    "aktau": {
        "kk": {"city": "Ақтау", "addr": "Ақтау, 7А шағынауданы, 11/3"},
        "ru": {"city": "Актау", "in_city": "в Актау", "addr": "Актау, 7А микрорайон, 11/3"},
        "wa": "+7 775 863 01 80",
    },
    "shymkent": {
        "kk": {"city": "Шымкент", "addr": "Шымкент, Байтұрсынов көшесі, 86/7, Тұран"},
        "ru": {"city": "Шымкент", "in_city": "в Шымкенте", "addr": "Шымкент, улица Байтурсынова, 86/7, мкр. Туран"},
        "wa": "+7 708 075 01 80",
    },
}

DETAILS_RE = re.compile(r"(<details[^>]*>\s*<summary>)(.*?)(</summary>)(.*?)(</details>)([ \t]*\n?)", re.S)
LD_RE = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)
MORE_RE = re.compile(r'\s*<a class="link" href="[^"]*/stati/[^"]*">[^<]*→</a>')
TAG_RE = re.compile(r"<[^>]+>")


def norm(s: str) -> str:
    return " ".join(html.unescape(TAG_RE.sub("", s)).split())


def city_of(page: str) -> str:
    if "aktau" in page or "aqtau" in page:
        return "aktau"
    if "shymkent" in page:
        return "shymkent"
    return "almaty"


def fill(s: str, lang: str, city: str) -> str:
    c = CITY[city]
    out = s.replace("{wa}", c["wa"])
    for k, v in c[lang].items():
        out = out.replace("{" + k + "}", v)
    return out


def pick(rules: list[dict], lang: str, page: str, q: str) -> dict | None:
    for r in rules:
        if r["lang"] == lang and r["q"] == q and re.search(r.get("on", ""), page):
            return r
    return None


def faq_nodes(node, out: list) -> None:
    if isinstance(node, dict):
        if node.get("@type") == "FAQPage":
            out.append(node)
        for v in node.values():
            faq_nodes(v, out)
    elif isinstance(node, list):
        for v in node:
            faq_nodes(v, out)


def process(t: str, rules: list[dict], lang: str, page: str) -> tuple[str, int]:
    city = city_of(page)
    n = 0
    names = [norm(m.group(2)) for m in DETAILS_RE.finditer(t)]

    def taken(q2: str, q: str) -> bool:
        """True when the new question already exists on the page as another entry."""
        return q2 != q and q2 in names

    def vis(m: re.Match) -> str:
        nonlocal n
        q = norm(m.group(2))
        r = pick(rules, lang, page, q)
        if not r:
            return m.group(0)
        q2 = fill(r.get("q2", q), lang, city)
        n += 1
        if r.get("drop") or taken(q2, q):
            return ""
        more = MORE_RE.search(m.group(4))
        body = f"<p>{fill(r['a'], lang, city)}{more.group(0) if more else ''}</p>"
        return f"{m.group(1)}{html.escape(q2, quote=False)}{m.group(3)}{body}{m.group(5)}{m.group(6)}"

    t = DETAILS_RE.sub(vis, t)

    def ld(m: re.Match) -> str:
        nonlocal n
        try:
            data = json.loads(m.group(2))
        except json.JSONDecodeError:
            return m.group(0)
        faqs: list = []
        faq_nodes(data, faqs)
        changed = False
        for faq in faqs:
            ents = faq.get("mainEntity") or []
            if isinstance(ents, dict):
                ents = [ents]
            have = [e.get("name", "") for e in ents]
            new = []
            for e in ents:
                q = " ".join(str(e.get("name", "")).split())
                r = pick(rules, lang, page, q)
                if not r:
                    new.append(e)
                    continue
                changed = True
                q2 = fill(r.get("q2", q), lang, city)
                if r.get("drop") or (q2 != q and q2 in have):
                    continue
                e["name"] = q2
                e["acceptedAnswer"] = {"@type": "Answer", "text": norm(fill(r["a"], lang, city))}
                new.append(e)
            faq["mainEntity"] = new
        if not changed:
            return m.group(0)
        n += 1
        if m.group(2).startswith("\n"):  # keep the generator's pretty-printed layout
            return m.group(1) + "\n" + json.dumps(data, ensure_ascii=False, indent=2) + "\n  " + m.group(3)
        return m.group(1) + json.dumps(data, ensure_ascii=False) + m.group(3)

    t = LD_RE.sub(ld, t)
    return t, n


def main() -> None:
    rules = json.loads(DATA.read_text(encoding="utf-8"))["rules"]
    pages = 0
    for path in sorted(ROOT.rglob("index.html")):
        rel = path.relative_to(ROOT).parts
        if SKIP_DIRS & set(rel):
            continue
        lang = "kk" if rel[0] == "kk" else "ru"
        page = "/".join(rel[1:-1] if lang == "kk" else rel[:-1])
        t = path.read_text(encoding="utf-8")
        if 'id="root"' in t or "<details" not in t and "FAQPage" not in t:
            continue
        new, n = process(t, rules, lang, page)
        if n and new != t:
            path.write_text(new, encoding="utf-8")
            pages += 1
    print(f"faq aeo: {pages} pages")


if __name__ == "__main__":
    main()
