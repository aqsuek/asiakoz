#!/usr/bin/env python3
"""Branded 404 page for GitHub Pages (/404.html).

Why: until 30.11.2026 a wrong or old link showed GitHub's English «Page not found» with no
logo, phone or way back. This page has the site header, both languages, the main sections
and WhatsApp. All links are absolute because GitHub serves it at any missing path.
Runs from build-seo.py.
"""
from __future__ import annotations

import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("news", ROOT / "scripts" / "render-news-pages.py")
news = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(news)

LINKS = [
    ("/", "/kk/", "Главная", "Басты бет"),
    ("/o-klinike/", "/kk/o-klinike/", "О клинике", "Клиника туралы"),
    ("/almaty/", "/kk/almaty/", "Клиника в Алматы", "Алматыдағы клиника"),
    ("/aktau/", "/kk/aqtau/", "Клиника в Актау", "Ақтаудағы клиника"),
    ("/shymkent/", "/kk/shymkent/", "Клиника в Шымкенте", "Шымкенттегі клиника"),
    ("/laser/", "/kk/laser/", "Лазерная коррекция", "Лазерлік түзету"),
    ("/katarakta-almaty/", "/kk/katarakta-almaty/", "Катаракта", "Катаракта"),
    ("/doctors/", "/kk/doctors/", "Врачи", "Дәрігерлер"),
    ("/prices/", "/kk/prices/", "Цены", "Бағалар"),
    ("/kontakty/", "/kk/kontakty/", "Контакты", "Байланыс"),
]


def main() -> None:
    ru = "".join(f'<li><a class="link" href="{a}">{t}</a></li>' for a, _, t, _ in LINKS)
    kk = "".join(f'<li><a class="link" href="{b}">{t}</a></li>' for _, b, _, t in LINKS)
    body = f"""    <section class="section" style="max-width:760px">
      <p style="font-size:64px;font-weight:800;line-height:1;margin:0 0 8px;color:var(--accent)">404</p>
      <h1 class="section-title" style="font-size:26px">Страница не найдена</h1>
      <p>Возможно, ссылка устарела или в адресе опечатка. Выберите нужный раздел или напишите нам в WhatsApp — подскажем.</p>
      <ul class="plain-list" style="display:flex;flex-wrap:wrap;gap:8px;list-style:none;padding:0">{ru}</ul>
      <h2 class="section-title" style="font-size:22px;margin-top:28px">Бет табылмады</h2>
      <p>Сілтеме ескірген немесе мекенжайда қате болуы мүмкін. Керек бөлімді таңдаңыз немесе WhatsApp-қа жазыңыз — көмектесеміз.</p>
      <ul class="plain-list" style="display:flex;flex-wrap:wrap;gap:8px;list-style:none;padding:0">{kk}</ul>
      <p style="margin-top:24px"><a class="btn" href="https://wa.me/77003600180" target="_blank" rel="noopener">WhatsApp: +7 700 360 01 80</a></p>
    </section>"""
    page = news.shell(
        lang="ru", title="Страница не найдена — AsiaKoz", desc="Страница не найдена. Глазная клиника AsiaKoz в Алматы, Актау и Шымкенте.",
        canonical="https://asiakoz.com/", ru_url="https://asiakoz.com/", kk_url="https://asiakoz.com/kk/",
        breadcrumb='<nav class="breadcrumb"><a href="/">Главная</a> / 404</nav>', body=body,
        lang_switch=news.lang_switch_block("ru", "/", "/kk/"),
        extra_head='  <meta name="robots" content="noindex, follow" />',
    )
    # A 404 must not claim to be the home page.
    page = re.sub(r'\s*<link rel="canonical"[^>]*>', "", page)
    page = re.sub(r'\s*<link rel="alternate" hreflang[^>]*>', "", page)
    page = re.sub(r'<meta name="robots" content="index[^"]*"\s*/>', "", page)
    page = re.sub(r'\s*<meta property="og:url"[^>]*>', "", page)
    page = re.sub(r'<script type="application/ld\+json">.*?</script>', "", page, flags=re.S)
    (ROOT / "404.html").write_text(page, encoding="utf-8")
    print("404.html written")


if __name__ == "__main__":
    main()
