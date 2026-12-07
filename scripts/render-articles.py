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

CSS = """  <style>
  .breadcrumb{font-size:14px;color:#4a5568}
  .art{max-width:760px}
  .art h1.section-title{font-size:34px;line-height:1.2}
  .art .article-body h2,.art h2.section-title{font-size:23px;line-height:1.3;margin:30px 0 10px}
  .art .article-body p,.art .article-body li{font-size:17px;line-height:1.65}
  .art .article-body h3{font-size:19px;line-height:1.35;margin:22px 0 8px}
  .art-cover{width:100%;height:auto;border-radius:12px;margin:12px 0 20px}
  .rv-grid{display:grid;gap:14px;grid-template-columns:repeat(4,1fr)}
  .rv-grid video{width:100%;aspect-ratio:9/16;object-fit:cover;border-radius:12px;background:#0f172a}
  .rv-grid figcaption{font-size:13px;line-height:1.4;color:#4a5568;margin-top:6px}
  .art-grid{display:grid;gap:20px;grid-template-columns:repeat(4,1fr);align-items:start}
  .art-grid .card:first-child{grid-column:1/-1;display:grid;grid-template-columns:1.25fr 1fr;gap:24px;align-items:center}
  .art-grid .card:first-child img{margin:0}
  .art-grid .card:first-child h2{font-size:26px}
  .art-grid .card:first-child p{font-size:16px}
  .art-card{padding:16px}
  .art-card img{display:block;width:100%;height:auto !important;aspect-ratio:16/9;object-fit:cover;border-radius:8px;margin-bottom:12px}
  .art-card h2{font-size:18px;line-height:1.3;margin:0 0 8px}
  .art-card h2 a{color:#0c1222;text-decoration:none}
  .art-card h2 a:hover{color:#007c8f}
  .art-card p{font-size:15px;line-height:1.5;color:#4a5568;margin:0}
  @media(max-width:900px){.art-grid{grid-template-columns:repeat(2,1fr)}.art-grid .card:first-child{grid-template-columns:1fr}}
  @media(max-width:640px){.rv-grid{grid-template-columns:repeat(2,1fr)}.art-grid{grid-template-columns:1fr}.art-grid .card:first-child h2{font-size:20px}.art h1.section-title{font-size:26px}.art .article-body h2,.art h2.section-title{font-size:20px}}
  </style>"""


def nb(s: str) -> str:
    """Keep prices on one line: 450 000 ₸ never breaks."""
    s = re.sub(r"(\d) (?=\d{3}\b)", "\\1\u00a0", s)
    return s.replace(" ₸", "\u00a0₸")


MD_LINK = re.compile(r"\[([^\]]+)\]\((/[\w\-/#]*)\)")


def inline(s: str) -> str:
    """Escape a line, then turn [text](/path) into internal links and bare asiakoz.com URLs into links."""
    return MD_LINK.sub(r'<a class="link" href="\2">\1</a>', news._linkify(html.escape(nb(s))))


def body_html(text: str) -> str:
    out, items = [], []

    def flush():
        if items:
            out.append('<ul class="plain-list">' + "".join(f"<li>{i}</li>" for i in items) + "</ul>")
            items.clear()

    for line in [l.strip() for l in text.split("\n") if l.strip()]:
        esc = inline(line)
        if line.startswith("### "):
            flush()
            out.append(f"<h3>{html.escape(line[4:])}</h3>")
        elif line.startswith("## "):
            flush()
            out.append(f"<h2>{html.escape(line[3:])}</h2>")
        elif line.startswith("- "):
            items.append(inline(line[2:]))
        else:
            flush()
            out.append(f"<p>{esc}</p>")
    flush()
    return "\n".join(out)


def kk_path(p: str) -> str:
    cand = "/kk" + p
    return cand if (ROOT / cand.strip("/") / "index.html").exists() else p


def resolve_redirect(p: str) -> str:
    """Follow a soft-redirect stub (meta refresh) so links and labels use the real page."""
    for _ in range(3):
        f = ROOT / p.strip("/") / "index.html"
        if not f.exists():
            return p
        m = re.search(r'http-equiv="refresh" content="0;\s*url=([^"]+)"', f.read_text(encoding="utf-8"))
        if not m:
            return p
        p = m.group(1).replace("https://asiakoz.com", "")
    return p


def service_label(p: str, lang: str) -> str:
    f = ROOT / (("kk" + p) if lang == "kk" and (ROOT / ("kk" + p)).exists() else p.strip("/")) / "index.html"
    if not f.exists():
        f = ROOT / p.strip("/") / "index.html"
    t = f.read_text(encoding="utf-8") if f.exists() else ""
    m = re.search(r"<title>(.*?)</title>", t, re.S)
    return re.sub(r"\s*\|\s*(AsiaKoz|Asiakoz|Азияк[оө]з|Азия к[оө]з).*$", "", html.unescape(m.group(1)).strip()) if m else p


def videos_html(art: dict, lang: str) -> str:
    vids_file = ROOT / "data" / "review-videos.json"
    if not vids_file.exists():
        return ""
    vids = [v for v in json.loads(vids_file.read_text(encoding="utf-8")) if art["slug"] in v.get("articles", [])][:4]
    if not vids:
        return ""
    h = "Пациенттердің видеопікірлері" if lang == "kk" else "Видеоотзывы пациентов"
    cards = "".join(
        f'<figure style="margin:0"><video controls preload="none" playsinline poster="{v["poster"]}">'
        f'<source src="{v["src"]}" type="video/mp4"></video>'
        f'<figcaption>{html.escape(v.get("captionKz" if lang == "kk" else "captionRu", ""))}</figcaption></figure>'
        for v in vids
    )
    return f'<h2 class="section-title">{h}</h2><div class="rv-grid">{cards}</div>'


DOCTORS = {
    "orel": ("/doctor-orel/", "/images/doctor-orel.webp",
             ("Орел Талип", "Витреоретинальный хирург из Турции", "20+ лет опыта, 15 000+ операций: сетчатка, витрэктомия, косоглазие", "Алматы"),
             ("Орел Талип", "Түркиядан келген витреоретиналды хирург", "20 жылдан астам тәжірибе, 15 000+ ота: тор қабық, витрэктомия, қылилық", "Алматы")),
    "teker": ("/doctor-mehmet-esat-teker/", "/images/doctor-mehmet-esat-teker.webp",
              ("Мехмет Есат Текер", "Офтальмохирург из Турции", "20+ лет: 10 000+ операций катаракты, 5 000+ лазерных, 6 500+ при глаукоме", "Алматы, Шымкент"),
              ("Мехмет Есат Текер", "Түркиядан келген офтальмохирург", "20 жылдан астам: 10 000+ катаракта, 5 000+ лазер, 6 500+ глаукома отасы", "Алматы, Шымкент")),
    "keskin": ("/doctor-ali-keskin/", "/images/doctor-ali-keskin.webp",
               ("Али Кескин", "Офтальмохирург из Турции", "15 000+ операций катаракты, 3 500+ витреоретинальных, 3 000+ при косоглазии", "Актау, Шымкент"),
               ("Али Кескин", "Түркиядан келген офтальмохирург", "15 000+ катаракта, 3 500+ витреоретиналды, 3 000+ қылилық отасы", "Ақтау, Шымкент")),
    "erol": ("/doctor-erol/", "/images/doctor-erol.webp",
             ("Эрол Джошкун", "Офтальмохирург из Турции", "25 лет опыта: катаракта, глаукома, косоглазие", "Актау"),
             ("Эрол Джошкун", "Түркиядан келген офтальмохирург", "25 жыл тәжірибе: катаракта, глаукома, қылилық", "Ақтау")),
    "kadyr": ("/doctor-kadyr-kyrboga/", "/images/doctor-kadyr-kyrboga.webp",
              ("Кадыр Кырбога", "Офтальмохирург из Турции", "20+ лет, 20 000+ операций: катаракта, лазер, косоглазие, витрэктомия", "Шымкент"),
              ("Кадыр Кырбога", "Түркиядан келген офтальмохирург", "20 жылдан астам, 20 000+ ота: катаракта, лазер, қылилық, витрэктомия", "Шымкент")),
    "aliya": ("/doctor-aliya/", "/images/doctor-aliya.webp",
              ("Алия Усманова", "Офтальмохирург высшей категории", "18 лет: катаракта, лазер, инъекции в глаз, лазерная капсулотомия", "Алматы"),
              ("Әлия Усманова", "Жоғары санатты офтальмохирург", "18 жыл: катаракта, лазер, көзге инъекция, лазерлік капсулотомия", "Алматы")),
}

TEAM_CSS = """  <style>
  .team-grid{display:grid;gap:14px;grid-template-columns:repeat(2,1fr);margin-top:14px}
  .team-card{display:flex;gap:14px;align-items:center;text-decoration:none;color:inherit;background:#fff;border:1px solid #e5eef0;border-radius:14px;padding:12px}
  .team-card img{width:72px;height:72px;border-radius:50%;object-fit:cover;object-position:top;flex:none}
  .team-card b{display:block;font-size:16px;color:#0c1222}.team-card span{display:block;font-size:14px;line-height:1.4;color:#4a5568}
  .team-card .tc-city{color:#007c8f;font-weight:600;font-size:13px;margin-top:2px}
  .team-card:hover b{color:#007c8f}
  @media(max-width:640px){.team-grid{grid-template-columns:1fr}}
  </style>"""


def team_html(art: dict, lang: str) -> str:
    team = [d for d in art.get("team", []) if d in DOCTORS]
    if not team:
        return ""
    kk = lang == "kk"
    head = "AsiaKoz-да кім емдейді" if kk else "Кто лечит в AsiaKoz"
    intro = (
        "AsiaKoz — Алматы, Ақтау және Шымкенттегі түрік офтальмохирургтары жұмыс істейтін көз клиникасы. "
        "Тәжірибесі 15–25 жыл, мыңдаған ота жасаған дәрігерлер күрделі жағдайларды да алады: тор қабықтың сыдырылуы, "
        "макула жыртылуы, диабеттің көзге асқынуы, катаракта мен глаукоманың қатар келуі, балалар мен ересектердегі қылилық. "
        "Түрік офтальмологының толық диагностикасы мен аудармашысы бар қабылдауы — 20 000 ₸. Түрік дәрігерлер кесте бойынша қабылдайды, күнін әкімшіден біліңіз."
        if kk else
        "AsiaKoz — глазная клиника с турецкими офтальмохирургами в Алматы, Актау и Шымкенте. "
        "Врачи с опытом 15–25 лет и тысячами операций берутся и за сложные случаи: отслойку сетчатки, разрыв макулы, "
        "осложнения диабета на глазах, сочетание катаракты и глаукомы, косоглазие у детей и взрослых. "
        "Приём турецкого офтальмолога с полной диагностикой и переводчиком — 20 000 ₸. Турецкие врачи принимают по графику, даты уточняйте у администратора."
    )
    cards = ""
    for d in team:
        path, img, ru, kz = DOCTORS[d]
        name, role, exp, city = kz if kk else ru
        href = kk_path(path) if kk else path
        cards += (f'<a class="team-card" href="{href}"><img src="{img}" alt="{html.escape(name)}" loading="lazy" width="72" height="72"/>'
                  f'<span><b>{html.escape(name)}</b><span>{html.escape(role)}</span><span>{html.escape(nb(exp))}</span>'
                  f'<span class="tc-city">{html.escape(city)}</span></span></a>')
    return f'<h2 class="section-title">{head}</h2><p>{html.escape(nb(intro))}</p><div class="team-grid">{cards}</div>'


def render(art: dict, lang: str) -> str:
    slug = art["slug"]
    ru_url, kk_url = f"{SITE}/stati/{slug}/", f"{SITE}/kk/stati/{slug}/"
    canonical = kk_url if lang == "kk" else ru_url
    kk = lang == "kk"
    title = art["titleKz"] if kk else art["titleRu"]
    desc = art["descKz"] if kk else art["descRu"]
    cover = art["cover"]
    services = []
    for p in art["service"]:
        p = resolve_redirect(p)
        p = kk_path(p) if kk else p
        if p not in services:
            services.append(p)
    links = "".join(f'<li><a class="link" href="{p}">{html.escape(nb(service_label(p, lang)))}</a></li>' for p in services)
    doc = art.get("doctor")
    doc_line = ""
    if doc:
        doc_line = (f'<p style="font-size:14px;color:var(--text-muted)">{"Мақаланы тексерген" if kk else "Материал проверил"}: '
                    f'<a class="link" href="{kk_path(doc) if kk else doc}">{html.escape(service_label(doc, lang).split("—")[0].strip())}</a></p>')
    home = "/kk/" if kk else "/"
    idx = "/kk/stati/" if kk else "/stati/"
    crumb = (f'<nav class="breadcrumb"><a href="{home}">{"Басты бет" if kk else "Главная"}</a> / '
             f'<a href="{idx}">{"Мақалалар" if kk else "Статьи"}</a> / {html.escape(title)}</nav>')
    body = f"""    <article class="section art">
      <h1 class="section-title">{html.escape(title)}</h1>
      {doc_line}
      <img class="art-cover" src="{cover.replace('.jpg', '.webp')}" alt="{html.escape(title)}" width="1200" height="675" loading="eager" />
      <div class="article-body">{body_html(art["bodyKz"] if kk else art["bodyRu"])}</div>
      {team_html(art, lang)}
      {videos_html(art, lang)}
      <h2 class="section-title">{"Қызмет беттері" if kk else "Где сделать в AsiaKoz"}</h2>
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
        lang=lang, title=(art.get("seoTitleKz" if kk else "seoTitleRu") or title) + " | AsiaKoz", desc=desc, canonical=canonical,
        ru_url=ru_url, kk_url=kk_url, breadcrumb=crumb, body=body,
        lang_switch=news.lang_switch_block(lang, f"/stati/{slug}/", f"/kk/stati/{slug}/"),
        og_image=f"{SITE}{cover}",
        extra_head=CSS + TEAM_CSS + f'\n  <script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>',
    )


def render_index(arts: list[dict], lang: str) -> str:
    kk = lang == "kk"
    pre = "/kk" if kk else ""
    cards = "".join(
        f'<div class="card art-card"><a href="{pre}/stati/{a["slug"]}/"><img src="{a["cover"].replace(".jpg", ".webp")}" alt="{html.escape(a["titleKz"] if kk else a["titleRu"])}" {'loading="eager" fetchpriority="high"' if i == 0 else 'loading="lazy"'} width="1200" height="675"/></a>'
        f'<div><h2><a href="{pre}/stati/{a["slug"]}/">{html.escape(a["titleKz"] if kk else a["titleRu"])}</a></h2>'
        f'<p>{html.escape(nb(a["descKz"] if kk else a["descRu"]))}</p></div></div>'
        for i, a in enumerate(arts)
    )
    title = "Көз аурулары туралы мақалалар — AsiaKoz" if kk else "Статьи о лечении глаз — AsiaKoz"
    desc = ("Лазерлік түзету, катаракта, витрэктомия, қылилық және мөлдір қабықты ауыстыру туралы AsiaKoz дәрігерлерінің мақалалары."
            if kk else "Статьи врачей AsiaKoz о лазерной коррекции зрения, катаракте, витрэктомии, косоглазии и пересадке роговицы.")
    body = f'    <section class="section"><h1 class="section-title">{"Мақалалар" if kk else "Статьи"}</h1>' \
           f'<div class="art-grid">{cards}</div></section>'
    crumb = f'<nav class="breadcrumb"><a href="{pre}/">{"Басты бет" if kk else "Главная"}</a> / {"Мақалалар" if kk else "Статьи"}</nav>'
    return news.shell(lang=lang, title=title, desc=desc, canonical=f"{SITE}{pre}/stati/", ru_url=f"{SITE}/stati/",
                      kk_url=f"{SITE}/kk/stati/", breadcrumb=crumb, body=body,
                      lang_switch=news.lang_switch_block(lang, "/stati/", "/kk/stati/"), extra_head=CSS)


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
            pre = "/kk" if kk else ""
            cards = "".join(
                f'<a class="sa-card" href="{pre}/stati/{a["slug"]}/">'
                f'<img src="{a["cover"].replace(".jpg", ".webp")}" alt="{html.escape(a["titleKz"] if kk else a["titleRu"])}" loading="lazy" width="1200" height="675"/>'
                f'<span class="sa-txt"><span class="sa-t">{html.escape(a["titleKz"] if kk else a["titleRu"])}</span>'
                f'<span class="sa-d">{html.escape(nb(a["descKz"] if kk else a["descRu"]))}</span>'
                f'<span class="sa-more">{"Мақаланы оқу →" if kk else "Читать статью →"}</span></span></a>'
                for a in items)
            style = ("<style>.sa-grid{display:grid;gap:18px;grid-template-columns:repeat(2,1fr)}"
                     ".sa-card{display:flex;gap:16px;align-items:center;text-decoration:none;color:inherit;background:#fff;"
                     "border:1px solid #e5eef0;border-radius:14px;padding:12px}"
                     ".sa-card img{width:42%;aspect-ratio:16/9;object-fit:cover;border-radius:10px;flex:none;height:auto}"
                     ".sa-txt{display:flex;flex-direction:column;gap:6px}.sa-t{font-weight:700;font-size:17px;line-height:1.3;color:#0c1222}"
                     ".sa-d{font-size:14px;line-height:1.45;color:#4a5568}.sa-more{font-size:14px;font-weight:600;color:#007c8f}"
                     ".sa-card:hover .sa-t{color:#007c8f}.sa-grid.one{grid-template-columns:1fr;max-width:820px}"
                     "@media(max-width:760px){.sa-grid{grid-template-columns:1fr}.sa-card{flex-direction:column;align-items:stretch}.sa-card img{width:100%}}</style>")
            block = (f'{START}{style}<section class="section" id="articles"><h2 class="section-title">'
                     f'{"Тақырып бойынша мақалалар" if kk else "Статьи по теме"}</h2>'
                     f'<div class="sa-grid{" one" if len(items) == 1 else ""}">{cards}</div></section>{END}')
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
