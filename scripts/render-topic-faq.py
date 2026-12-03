#!/usr/bin/env python3
"""Add «people also ask» questions from data/topic-faq.json to service pages.

Why: Google shows «Вопросы по теме» for our key searches (косоглазие, витрэктомия,
сетчатка, ретинопатия). Each question gets a short answer in the page FAQ (visible
<details> + FAQPage JSON-LD) and a link to the article in /stati/ with the full answer.
Idempotent: the visible block sits between markers and questions are replaced by name
in JSON-LD, so re-running does not duplicate. Runs from build-seo.py after articles.
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "topic-faq.json"
START, END = "<!--topicfaq:start-->", "<!--topicfaq:end-->"
LD_RE = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)


def details(items: list[dict], lang: str) -> str:
    more = "Толығырақ мақалада →" if lang == "kk" else "Подробнее в статье →"
    return "".join(
        f'\n      <details><summary>{html.escape(i["q"])}</summary>'
        f'<p>{html.escape(i["a"])} <a class="link" href="{i["link"]}">{more}</a></p></details>'
        for i in items
    )


def find_faq(node):
    if isinstance(node, dict):
        if node.get("@type") == "FAQPage":
            return node
        for v in node.values():
            r = find_faq(v)
            if r:
                return r
    elif isinstance(node, list):
        for v in node:
            r = find_faq(v)
            if r:
                return r
    return None


def update_ld(t: str, items: list[dict]) -> str:
    names = {i["q"] for i in items}
    qs = [{"@type": "Question", "name": i["q"], "acceptedAnswer": {"@type": "Answer", "text": i["a"]}} for i in items]
    for m in LD_RE.finditer(t):
        try:
            data = json.loads(m.group(2))
        except json.JSONDecodeError:
            continue
        faq = find_faq(data)
        if not faq:
            continue
        ents = faq.get("mainEntity") or []
        if isinstance(ents, dict):
            ents = [ents]
        faq["mainEntity"] = qs + [e for e in ents if e.get("name") not in names]
        new = m.group(1) + json.dumps(data, ensure_ascii=False) + m.group(3)
        return t[: m.start()] + new + t[m.end():]
    script = '<script type="application/ld+json">' + json.dumps(
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": qs}, ensure_ascii=False) + "</script>"
    return t.replace("</head>", f"  {script}\n</head>", 1)


def inject(t: str, items: list[dict], lang: str) -> str:
    t = re.sub(re.escape(START) + r".*?" + re.escape(END), "", t, flags=re.S)
    block = f"{START}{details(items, lang)}\n      {END}"
    m = re.search(r'<section[^>]*class="section faq"[^>]*>', t) or re.search(r'<section[^>]*id="faq"[^>]*>', t)
    if m:
        i = t.find("<details", m.end())
        close = t.find("</section>", m.end())
        pos = i if 0 <= i < close else close
        return t[:pos] + block + "\n      " + t[pos:]
    h = "Жиі қойылатын сұрақтар" if lang == "kk" else "Частые вопросы"
    section = f'{START}<section class="section faq" id="faq-search">\n      <h2 class="section-title">{h}</h2>{details(items, lang)}\n    </section>{END}'
    for anchor in ("<!--articles:start-->", "<!--city-links:start-->", "<footer"):
        i = t.find(anchor)
        if i >= 0:
            return t[:i] + section + "\n    " + t[i:]
    return t


def main() -> None:
    data = json.loads(DATA.read_text(encoding="utf-8"))
    n = 0
    for page, langs in data.items():
        for lang, items in langs.items():
            path = ROOT / (("kk" + page) if lang == "kk" else page.strip("/")).strip("/") / "index.html"
            if not path.exists():
                continue
            t = path.read_text(encoding="utf-8")
            if 'id="root"' in t:
                continue
            t = update_ld(inject(t, items, lang), items)
            path.write_text(t, encoding="utf-8")
            n += 1
    print(f"topic faq: {n} pages")


if __name__ == "__main__":
    main()
