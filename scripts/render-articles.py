#!/usr/bin/env python3
"""Render expert articles from data/articles.json to /stati/<slug>/ and /kk/stati/<slug>/.

Why: the priority services (laser, cataract, vitrectomy, strabismus, cornea) had only
service pages. Articles answer the questions people search before booking and link
back to the service pages; service pages get a «Статьи по теме» block in return.
Also adds review videos (data/review-videos.json) under each article when present.
Runs from build-seo.py after news.
"""

from __future__ import annotations

import html
import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://asiakoz.com"
DATA = ROOT / "data" / "articles.json"

_spec = importlib.util.spec_from_file_location("news", ROOT / "scripts" / "render-news-pages.py")
news = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(news)

START, END = "<!--articles:start-->", "<!--articles:end-->"


def body_html(text: str) -> str:
    out, items = [], []

    def flush():
        if items:
            out.append('<ul class="plain-list">' + "".join(f"<li>{i}</li>" for i in items) + "</ul>")
            items.clear()

    for line in [l.strip() for l in text.split("\n") if l.strip()]:
        esc = news._linkify(html.escape(line))
        if line.startswith("## "):
            flush()
            out.append(f'<h2 class="section-title" style="margin-top:28px;">{html.escape(line[3:])}</h2>')
        elif line.startswith("- "):
            items.append(news._linkify(html.escape(line[2:])))
        else:
            flush()
            out.append(f"<p>{esc}</p>")
    flush()
    return "\n".join(out)


def kk_path(p: str) -> str:
    cand = "/kk" + p
    return cand if (ROOT / cand.strip("/") / "index.html").exists() else p


def service_label(p: str, lang: str) -> str:
    f = ROOT / (("kk" + p) if lang == "kk" and (ROOT / ("kk" + p)).exists() else p.strip("/")) / "index.html"
    if not f.exists():
        f = ROOT / p.strip("/") / "index.html"
    t = f.read_text(encoding="utf-8") if f.exists() else ""
    m = re.search(r"<title>(.*?)</title>", t, re.S)
    return re.sub(r"\s*\|\s*AsiaKoz.*$", "", html.unescape(m.group(1)).strip()) if m else p


def videos_html(art: dict, lang: str) -> str:
    vids_file = ROOT / "data" / "review-videos.json"
    if not vids_file.exists():
        return ""
    vids = [v for v in json.loads(vids_file.read_text(encoding="utf-8")) if art["slug"] in v.get("articles", [])][:4]
    if not vids:
        return ""
    h = "Пациенттердің видеопікірлері" if lang == "kk" else "Видеоотзывы пациентов"
    cards = "".join(
        f'<figure style="margin:0"><video controls preload="none" playsinline poster="{v["poster"]}" '
        f'style="width:100%;aspect-ratio:9/16;object-fit:cover;border-radius:12px;background:#0f172a">'
        f'<source src="{v["src"]}" type="video/mp4"></video>'
        f'<figcaption style="font-size:13px;color:var(--text-muted);margin-top:6px">{html.escape(v.get("captionKz" if lang == "kk" else "captionRu", ""))}</figcaption></figure>'
        for v in vids
    )
    return (f'<h2 class="section-title" style="margin-top:28px;">{h}</h2>'
            f'<div style="display:grid;gap:14px;grid-template-columns:repeat(auto-fill,minmax(170px,1fr))">{cards}</div>')


def render(art: dict, lang: str) -> str:
    slug = art["slug"]
    ru_url, kk_url = f"{SITE}/stati/{slug}/", f"{SITE}/kk/stati/{slug}/"
    canonical = kk_url if lang == "kk" else ru_url
    kk = lang == "kk"
    title = art["titleKz"] if kk else art["titleRu"]
    desc = art["descKz"] if kk else art["descRu"]
    cover = art["cover"]
    services = [kk_path(p) if kk else p for p in art["service"]]
    links = "".join(f'<li><a class="link" href="{p}">{html.escape(service_label(p, lang))}</a></li>' for p in services)
    doc = art.get("doctor")
    doc_line = ""
    if doc:
        doc_line = (f'<p style="font-size:14px;color:var(--text-muted)">{"Мақаланы тексерген" if kk else "Материал проверил"}: '
                    f'<a class="link" href="{kk_path(doc) if kk else doc}">{html.escape(service_label(doc, lang).split("—")[0].strip())}</a></p>')
    home = "/kk/" if kk else "/"
    idx = "/kk/stati/" if kk else "/stati/"
    crumb = (f'<nav class="breadcrumb"><a href="{home}">{"Басты бет" if kk else "Главная"}</a> / '
             f'<a href="{idx}">{"Мақалалар" if kk else "Статьи"}</a> / {html.escape(title)}</nav>')
    body = f"""    <article class="section">
      <h1 class="section-title">{html.escape(title)}</h1>
      {doc_line}
      <img src="{cover}" alt="{html.escape(title)}" width="1200" height="675" style="width:100%;max-width:820px;height:auto;border-radius:12px;margin:12px 0 20px;" loading="eager" />
      <div class="article-body">{body_html(art["bodyKz"] if kk else art["bodyRu"])}</div>
      {videos_html(art, lang)}
      <h2 class="section-title" style="margin-top:28px;">{"Қызмет беттері" if kk else "Где сделать в AsiaKoz"}</h2>
      <ul class="plain-list">{links}</ul>
      <p style="margin-top:24px;"><a class="link" href="{idx}">← {"Барлық мақалалар" if kk else "Все статьи"}</a></p>
    </article>"""
    ld = {
        "@context": "https://schema.org",
        "@type": "MedicalWebPage",
        "headline": title,
        "name": title,
        "description": desc,
        "image": [f"{SITE}{cover}"],
        "datePublished": art["publishedAt"],
        "dateModified": art.get("updatedAt", art["publishedAt"]),
        "inLanguage": "kk-KZ" if kk else "ru-KZ",
        "mainEntityOfPage": canonical,
        "lastReviewed": art.get("updatedAt", art["publishedAt"]),
        "author": {"@type": "Organization", "name": "AsiaKoz", "url": f"{SITE}/"},
        "publisher": {"@type": "Organization", "name": "AsiaKoz", "logo": {"@type": "ImageObject", "url": f"{SITE}/images/logo.png"}},
    }
    if doc:
        ld["reviewedBy"] = {"@type": "Physician", "url": f"{SITE}{doc}"}
    return news.shell(
        lang=lang, title=title if len(title) > 55 else f"{title} | AsiaKoz", desc=desc, canonical=canonical,
        ru_url=ru_url, kk_url=kk_url, breadcrumb=crumb, body=body,
        lang_switch=news.lang_switch_block(lang, f"/stati/{slug}/", f"/kk/stati/{slug}/"),
        og_image=f"{SITE}{cover}",
        extra_head=f'  <script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>',
    )


def render_index(arts: list[dict], lang: str) -> str:
    kk = lang == "kk"
    pre = "/kk" if kk else ""
    cards = "".join(
        f'<div class="card" style="padding:16px"><a href="{pre}/stati/{a["slug"]}/"><img src="{a["cover"]}" alt="" loading="lazy" '
        f'style="width:100%;border-radius:8px;margin-bottom:10px"/></a><h2 style="font-size:18px;margin:0 0 6px">'
        f'<a class="link" href="{pre}/stati/{a["slug"]}/">{html.escape(a["titleKz"] if kk else a["titleRu"])}</a></h2>'
        f'<p style="font-size:14px">{html.escape(a["descKz"] if kk else a["descRu"])}</p></div>'
        for a in arts
    )
    title = "Көз аурулары туралы мақалалар — AsiaKoz" if kk else "Статьи о лечении глаз — AsiaKoz"
    desc = ("Лазерлік түзету, катаракта, витрэктомия, қылилық және мөлдір қабықты ауыстыру туралы AsiaKoz дәрігерлерінің мақалалары."
            if kk else "Статьи врачей AsiaKoz о лазерной коррекции зрения, катаракте, витрэктомии, косоглазии и пересадке роговицы.")
    body = f'    <section class="section"><h1 class="section-title">{"Мақалалар" if kk else "Статьи"}</h1>' \
           f'<div style="display:grid;gap:16px;grid-template-columns:repeat(auto-fill,minmax(260px,1fr))">{cards}</div></section>'
    crumb = f'<nav class="breadcrumb"><a href="{pre}/">{"Басты бет" if kk else "Главная"}</a> / {"Мақалалар" if kk else "Статьи"}</nav>'
    return news.shell(lang=lang, title=title, desc=desc, canonical=f"{SITE}{pre}/stati/", ru_url=f"{SITE}/stati/",
                      kk_url=f"{SITE}/kk/stati/", breadcrumb=crumb, body=body,
                      lang_switch=news.lang_switch_block(lang, "/stati/", "/kk/stati/"))


def link_from_services(arts: list[dict]) -> int:
    """Insert a «Статьи по теме» block above the footer links on each related service page."""
    by_page: dict[str, list[dict]] = {}
    for a in arts:
        for p in a["service"]:
            by_page.setdefault(p, []).append(a)
    n = 0
    for p, items in by_page.items():
        for lang, path in (("ru", p), ("kk", "/kk" + p)):
            f = ROOT / path.strip("/") / "index.html"
            if not f.exists():
                continue
            t = f.read_text(encoding="utf-8")
            if 'id="root"' in t:  # React pages are rebuilt by deploy scripts; they link via citySeo.js
                continue
            t = re.sub(re.escape(START) + r".*?" + re.escape(END), "", t, flags=re.S)
            kk = lang == "kk"
            cards = "".join(
                f'<a href="{"/kk" if kk else ""}/stati/{a["slug"]}/" style="display:block;text-decoration:none;color:inherit">'
                f'<img src="{a["cover"].replace(".jpg", ".webp")}" alt="{html.escape(a["titleKz"] if kk else a["titleRu"])}" loading="lazy" width="1200" height="675" '
                f'style="width:100%;height:auto;border-radius:10px"/><span class="link" style="display:block;margin-top:8px;font-weight:600">'
                f'{html.escape(a["titleKz"] if kk else a["titleRu"])}</span></a>'
                for a in items)
            block = (f'{START}<section class="section" id="articles"><h2 class="section-title">'
                     f'{"Тақырып бойынша мақалалар" if kk else "Статьи по теме"}</h2>'
                     f'<div style="display:grid;gap:16px;grid-template-columns:repeat(auto-fill,minmax(240px,1fr))">{cards}</div></section>{END}')
            anchor = "<!--city-links:start-->" if "<!--city-links:start-->" in t else "<footer"
            i = t.find(anchor)
            if i < 0:
                continue
            t = t[:i] + block + "\n    " + t[i:]
            f.write_text(t, encoding="utf-8")
            n += 1
    return n


def main() -> None:
    arts = json.loads(DATA.read_text(encoding="utf-8"))
    for lang, base in (("ru", ROOT / "stati"), ("kk", ROOT / "kk" / "stati")):
        base.mkdir(parents=True, exist_ok=True)
        (base / "index.html").write_text(render_index(arts, lang), encoding="utf-8")
        for a in arts:
            d = base / a["slug"]
            d.mkdir(parents=True, exist_ok=True)
            (d / "index.html").write_text(render(a, lang), encoding="utf-8")
    print(f"articles: {len(arts)} x2, service links on {link_from_services(arts)} pages")


if __name__ == "__main__":
    main()
