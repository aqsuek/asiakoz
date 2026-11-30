#!/usr/bin/env python3
"""«Контакты» page: /kontakty/ and /kk/kontakty/.

Why: the menu item «Контакты» only scrolled to a block on the home page (30.11.2026 the
owner asked that every menu item open its own page). One page with all three branches:
address, WhatsApp, hours, route in 2GIS, Instagram, requisites. Branch data is shared with
render-about.py. Runs from build-seo.py.
"""
from __future__ import annotations

import html
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://asiakoz.com"


def _load(name: str, file: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


news = _load("news", "render-news-pages.py")
about = _load("about", "render-about.py")

EXTRA = {
    "Алматы": ("https://2gis.kz/almaty/firm/70000001081905733/tab/routes", "https://www.instagram.com/asiakoz.clinic/", "@asiakoz.clinic"),
    "Актау": ("https://2gis.kz/aktau/firm/70000001104276081/tab/routes", "https://www.instagram.com/asiakoz.aqtau/", "@asiakoz.aqtau"),
    "Шымкент": ("https://2gis.kz/shymkent/firm/70000001116492847/tab/routes", "https://www.instagram.com/asiakoz.shymkent/", "@asiakoz.shymkent"),
}

CSS = """  <style>
  .ct{max-width:960px}.ct p{font-size:16px;line-height:1.6;margin:6px 0}
  .ct h1.section-title{font-size:34px;line-height:1.2}
  .ct-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:18px}
  .ct-card{border:1px solid rgba(12,18,34,.1);border-radius:16px;padding:18px;background:#fff}
  .ct-card h2{font-size:22px;margin:0 0 10px}
  .ct .ct-card a{display:inline!important;padding:0!important;border:0!important;background:none!important;box-shadow:none!important;border-radius:0!important;font-size:inherit!important;color:var(--accent-hover);font-weight:600}
  .ct .ct-card a.btn{display:inline-flex!important;padding:10px 16px!important;background:#15803d!important;color:#fff!important;border-radius:999px!important;margin-top:10px}
  .ct-muted{color:var(--text-muted)}
  @media(max-width:860px){.ct-grid{grid-template-columns:1fr}.ct h1.section-title{font-size:26px}}
  </style>"""


def render(lang: str) -> str:
    kk = lang == "kk"
    i = 1 if kk else 0
    pre = "/kk" if kk else ""
    h = html.escape
    T = (lambda ru, kz: kz if kk else ru)
    cards = ""
    for b in about.BRANCHES:
        route, ig, handle = EXTRA[b["ru"]]
        r, cnt, reviews = b["rating"]
        cards += f"""<div class="ct-card">
        <h2>{h(b["kk" if kk else "ru"])}</h2>
        <p>{h(b["addr"][i])}</p>
        <p>WhatsApp: <a href="https://wa.me/{b["wa"]}" target="_blank" rel="noopener" data-fixed-contact>{b["wa_show"]}</a></p>
        <p>{T("Пн–Пт 09:00–17:00, Сб до 14:00, Вс — выходной", "Дс–Жм 09:00–17:00, Сб 14:00-ге дейін, Жс — демалыс")}</p>
        <p><a href="{route}" target="_blank" rel="noopener">{T("Маршрут в 2ГИС", "2ГИС-те бағыт")}</a> · <a href="{reviews}" target="_blank" rel="noopener">★ {r} ({cnt})</a></p>
        <p>Instagram: <a href="{ig}" target="_blank" rel="noopener">{handle}</a></p>
        <p class="ct-muted">{T("Страница филиала", "Филиал беті")}: <a href="{b["href"][i]}">{h(b["kk" if kk else "ru"])}</a></p>
        <a class="btn" href="https://wa.me/{b["wa"]}" target="_blank" rel="noopener" data-fixed-contact>{T("Записаться", "Жазылу")}</a>
      </div>"""

    title = T("Контакты AsiaKoz — адреса и WhatsApp клиник в Алматы, Актау, Шымкенте",
              "AsiaKoz байланыс — Алматы, Ақтау, Шымкенттегі клиникалардың мекенжайы мен WhatsApp")
    h1 = T("Контакты", "Байланыс")
    desc = T("Адреса, WhatsApp, часы работы и маршрут в 2ГИС глазных клиник AsiaKoz: Алматы (пр. Райымбека, 176А), Актау (7А мкр, 11/3), Шымкент (ул. Байтурсынова, 86/7).",
             "AsiaKoz көз клиникаларының мекенжайы, WhatsApp, жұмыс уақыты және 2ГИС бағыты: Алматы (Райымбек даңғ., 176А), Ақтау (7А шағынауданы, 11/3), Шымкент (Байтұрсынов к., 86/7).")
    body = f"""    <section class="section ct">
      <h1 class="section-title">{h1}</h1>
      <p>{T("Запись к врачу — через WhatsApp филиала: напишите город, жалобу и удобный день, администратор подберёт время. Приём турецкого офтальмолога — 20 000 ₸ (диагностика, врач и переводчик включены).",
               "Дәрігерге жазылу — филиалдың WhatsApp-ы арқылы: қаланы, шағымды және ыңғайлы күнді жазыңыз, әкімші уақыт таңдайды. Түрік офтальмологының қабылдауы — 20 000 ₸ (диагностика, дәрігер және аудармашы кіреді).")}</p>
      <div class="ct-grid">{cards}</div>
      <h2 class="section-title" style="font-size:22px;margin-top:30px">{T("Реквизиты", "Деректемелер")}</h2>
      <p>{T("ТОО «ASIA KOZ», БИН 231040028960. Юридический адрес: 050016, г. Алматы, Алмалинский район, пр. Райымбека, 176А. Лицензия № 23027526 от 20.12.2023.",
               "«ASIA KOZ» ЖШС, БСН 231040028960. Заңды мекенжайы: 050016, Алматы қ., Алмалы ауданы, Райымбек даңғ., 176А. Лицензия № 23027526, 20.12.2023.")}
        <a class="link" href="{pre}/o-klinike/#rekvizity">{T("Подробнее о клинике", "Клиника туралы толығырақ")}</a></p>
    </section>"""
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "ContactPage", "@id": f"{SITE}{pre}/kontakty/#webpage", "url": f"{SITE}{pre}/kontakty/", "name": title,
         "description": desc, "inLanguage": "kk-KZ" if kk else "ru-KZ", "about": {"@id": f"{SITE}/#organization"}},
        *[{"@type": "MedicalClinic", "name": f"AsiaKoz {b['ru']}", "telephone": b["tel"], "url": f"{SITE}{b['href'][0]}",
           "address": {"@type": "PostalAddress", "streetAddress": b["addr"][0], "addressLocality": b["ru"], "addressCountry": "KZ"},
           "openingHours": ["Mo-Fr 09:00-17:00", "Sa 09:00-14:00"]} for b in about.BRANCHES],
    ]}
    return news.shell(
        lang=lang, title=title, desc=desc, canonical=f"{SITE}{pre}/kontakty/",
        ru_url=f"{SITE}/kontakty/", kk_url=f"{SITE}/kk/kontakty/",
        breadcrumb=f'<nav class="breadcrumb"><a href="{pre}/">{T("Главная", "Басты бет")}</a> / {h1}</nav>',
        body=body, lang_switch=news.lang_switch_block(lang, "/kontakty/", "/kk/kontakty/"),
        og_image=f"{SITE}/images/clinic-building.png",
        extra_head=CSS + f'\n  <script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>',
    )


def main() -> None:
    for lang, d in (("ru", ROOT / "kontakty"), ("kk", ROOT / "kk" / "kontakty")):
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(render(lang), encoding="utf-8")
    print("contacts page: /kontakty/ x2")


if __name__ == "__main__":
    main()
