#!/usr/bin/env python3
"""Put real patient video reviews into the «Видеоотзывы пациентов» section of diagnosis pages.

Why: 90 static pages had a «Видеоотзывы» heading with no video in it. Videos come from the
clinic's own Instagram reels (laptop copies in ~/Movies/Азиякөз/05_Отзывтар), compressed to
~480p and listed in data/review-videos.json with the topics each patient talks about.
A page gets up to 3 videos on its topic, same city first. Runs from build-seo.py.
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "review-videos.json"
START, END = "<!--review-videos:start-->", "<!--review-videos:end-->"

# page slug (without /kk) -> (topics in priority order, city)
PAGE_TOPICS: dict[str, tuple[list[str], str]] = {}
for city, suf in (("almaty", "-almaty"), ("aktau", "-aktau"), ("shymkent", "-shymkent")):
    PAGE_TOPICS[f"katarakta{suf}"] = (["katarakta", "general"], city)  # general = adult reviews only
    PAGE_TOPICS[f"vitrektomiya{suf}"] = (["vitrektomiya", "setchatka", "general"], city)
    PAGE_TOPICS[f"glaukoma{suf}"] = (["glaukoma", "general"], city)
    PAGE_TOPICS[f"deti{suf}"] = (["deti", "kosoglazie", "general"], city)
    PAGE_TOPICS[f"diagnostika{suf}"] = (["general", "katarakta", "laser"], city)
PAGE_TOPICS.update({
    "kosoglazie": (["kosoglazie"], "almaty"),
    "kosoglazie-aktau": (["kosoglazie"], "aktau"),
    "kosoglazie-shymkent": (["kosoglazie"], "shymkent"),
    "lazer-aktau": (["laser"], "aktau"),
    "smile-lasik-prk": (["laser"], "almaty"),
    # Shymkent does LASIK/PRK only: show laser reviews that do not name SMILE or a doctor
    "lazer-shymkent": (["laser-generic"], "shymkent"),
    "icl-almaty": (["icl", "laser"], "almaty"),
    "miopiya-almaty": (["laser", "general"], "almaty"),
    "astigmatizm-almaty": (["laser", "general"], "almaty"),
    "setchatka-almaty": (["setchatka", "vitrektomiya", "general"], "almaty"),
    "makula-almaty": (["setchatka", "vitrektomiya", "general"], "almaty"),
    "lazernaya-koagulyatsiya-setchatki-almaty": (["setchatka", "vitrektomiya", "general"], "almaty"),
    "intravitrealnye-inektsii-almaty": (["setchatka", "vitrektomiya", "general"], "almaty"),
    "operatsiya-glaukoma-almaty": (["glaukoma", "general"], "almaty"),
    "peresadka-rogovitsy-almaty": (["rogovitsa", "general"], "almaty"),
    "keratokonus-almaty": (["rogovitsa", "laser"], "almaty"),
    "glaznaya-klinika-almaty": (["general", "katarakta", "laser"], "almaty"),
    "vtoroe-mnenie-oftalmolog-almaty": (["general", "katarakta"], "almaty"),
    "ambliopiya-almaty": (["kosoglazie", "deti"], "almaty"),
    "miopiya-u-detey-almaty": (["deti", "kosoglazie"], "almaty"),
    "dalnozorkost-almaty": (["laser", "general"], "almaty"),
    "vmd-almaty": (["setchatka", "general"], "almaty"),
    "pterigiym-almaty": (["general"], "almaty"),
    "sukhoy-glaz-almaty": (["general"], "almaty"),
    "pokrasnenie-glaza-almaty": (["general"], "almaty"),
    "bol-v-glazu-almaty": (["general"], "almaty"),
    "srochnye-simptomy-glaz-almaty": (["general"], "almaty"),
})


def pick(videos: list[dict], topics: list[str], city: str, n: int = 4) -> list[dict]:
    out: list[dict] = []
    for t in topics:
        cand = [v for v in videos if t in v["topics"]]
        cand.sort(key=lambda v: (v.get("city") != city, -v.get("score", 0)))
        for v in cand:
            if v not in out:
                out.append(v)
            if len(out) >= n:
                return out
    return out


STYLE = ("<style>.rv-grid{display:grid;gap:14px;grid-template-columns:repeat(4,1fr);margin:14px 0}"
         ".rv-grid video{width:100%;aspect-ratio:9/16;object-fit:cover;border-radius:12px;background:#0f172a}"
         ".rv-grid figcaption{font-size:13px;line-height:1.4;margin-top:6px;color:#475569}"
         "@media(max-width:640px){.rv-grid{grid-template-columns:repeat(2,1fr)}}</style>")


def grid(vids: list[dict], kk: bool) -> str:
    cards = "".join(
        f'<figure style="margin:0"><video controls preload="none" playsinline poster="{v["poster"]}">'
        f'<source src="{v["src"]}" type="video/mp4"></video>'
        f'<figcaption>{html.escape(v["captionKz"] if kk else v["captionRu"])}</figcaption></figure>'
        for v in vids
    )
    return f'{START}{STYLE}<div class="rv-grid">{cards}</div>{END}'


def main() -> None:
    if not DATA.exists():
        print("review videos: no data")
        return
    videos = json.loads(DATA.read_text(encoding="utf-8"))
    n = 0
    for slug, (topics, city) in PAGE_TOPICS.items():
        vids = pick(videos, topics, city)
        if not vids:
            continue
        for kk in (False, True):
            f = ROOT / (("kk/" if kk else "") + slug) / "index.html"
            if not f.exists():
                continue
            t = f.read_text(encoding="utf-8")
            if 'id="root"' in t:
                continue
            t = re.sub(re.escape(START) + r".*?" + re.escape(END), "", t, flags=re.S)
            m = re.search(r'(<section class="section" id="reviews">\s*<h2[^>]*>.*?</h2>)', t, re.S)
            if not m:
                continue
            t = t[: m.end()] + grid(vids, kk) + t[m.end():]
            f.write_text(t, encoding="utf-8")
            n += 1
    print(f"review videos: {len(videos)} videos on {n} pages")


if __name__ == "__main__":
    main()
