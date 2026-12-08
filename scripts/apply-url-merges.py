#!/usr/bin/env python3
"""Apply thin-page merges: hub anchors, soft redirect stubs, emergency hub, short uslugi catalog."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from site_nav import header_nav_html  # noqa: E402

SITE = "https://asiakoz.com"
MERGES_PATH = ROOT / "data" / "url-merges.json"
NAV_RU = header_nav_html("ru")


def load_merges() -> list[dict]:
    data = json.loads(MERGES_PATH.read_text(encoding="utf-8"))
    return data["merges"]


def write_soft_redirect(from_path: str, to_path: str, title: str) -> None:
    """GitHub Pages cannot do server 301 — write noindex + canonical + meta refresh stub."""
    slug = from_path.strip("/")
    path = ROOT / slug / "index.html"
    path.parent.mkdir(parents=True, exist_ok=True)
    target_url = f"{SITE}{to_path}"
    # canonical without hash for SEO
    canon = target_url.split("#", 1)[0]
    if not canon.endswith("/"):
        canon += "/"
    html = f"""<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8" />
  <meta name="robots" content="noindex, follow" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{title} — перенаправление | AsiaKoz</title>
  <link rel="canonical" href="{canon}" />
  <meta http-equiv="refresh" content="0; url={to_path}" />
  <script>location.replace({json.dumps(to_path)});</script>
</head>
<body>
  <p>Страница объединена. <a href="{to_path}">Перейти: {title}</a></p>
</body>
</html>
"""
    path.write_text(html, encoding="utf-8")
    print(f"merge stub: {from_path} → {to_path}")


def ensure_id_on_section(html: str, heading_pattern: str, section_id: str) -> str:
    """Add id= to the nearest <section> before a matching h2 if missing."""
    if f'id="{section_id}"' in html:
        return html
    # Prefer: <section class="section"> ... <h2 ...>Heading
    pat = rf'(<section\s+class="section")(>\s*<h2[^>]*>\s*{heading_pattern})'
    if re.search(pat, html, flags=re.I | re.S):
        return re.sub(pat, rf'\1 id="{section_id}"\2', html, count=1, flags=re.I | re.S)
    # Fallback: wrap h2 with id on itself
    pat2 = rf'(<h2[^>]*class="section-title"[^>]*>)({heading_pattern})'
    if re.search(pat2, html, flags=re.I):
        return re.sub(
            pat2,
            rf'<h2 class="section-title" id="{section_id}">\2',
            html,
            count=1,
            flags=re.I,
        )
    return html


def patch_lazer() -> None:
    path = ROOT / "lazer-almaty" / "index.html"
    html = path.read_text(encoding="utf-8")
    # Remove SEO-speak intro
    html = html.replace(
        "Если вы ищете «лазер Алматы», «SMILE / ReLEx SMILE Алматы», «Femto‑LASIK Алматы» или «коррекция зрения Алматы» — в Азиякоз вы проходите диагностику, подбор методики и коррекцию в одном месте. Оперируют офтальмохирурги с опытом работы в клиниках Турции. После обследования врач скажет, подходит ли лазерная коррекция и какой вариант будет безопаснее именно для вас.",
        "В AsiaKoz Алматы после полной диагностики подбираем методику лазерной коррекции и выполняем процедуру с контрольными осмотрами. Решение о возможности коррекции и выборе метода принимает врач по результатам обследования.",
    )
    # Add id metody to methods section
    html = re.sub(
        r'<section class="section">\s*<h2 class="section-title">Методы лазерной коррекции</h2>',
        '<section class="section" id="metody">\n      <h2 class="section-title">Методы лазерной коррекции</h2>',
        html,
        count=1,
    )
    # Replace method cards links to internal anchors + comparison table if missing
    if "methods-compare" not in html:
        table = """
      <div class="methods-compare" style="overflow-x:auto;margin-top:18px;">
        <table style="width:100%;border-collapse:collapse;font-size:14px;">
          <thead>
            <tr style="text-align:left;border-bottom:1px solid rgba(15,23,42,.12);">
              <th style="padding:10px 8px;">Метод</th>
              <th style="padding:10px 8px;">Особенности</th>
              <th style="padding:10px 8px;">Восстановление</th>
            </tr>
          </thead>
          <tbody>
            <tr style="border-bottom:1px solid rgba(15,23,42,.06);"><td style="padding:10px 8px;"><b>ReLEx SMILE</b></td><td style="padding:10px 8px;">Минимальный разрез роговицы; не всем подходит</td><td style="padding:10px 8px;">Часто быстрее, решение после диагностики</td></tr>
            <tr style="border-bottom:1px solid rgba(15,23,42,.06);"><td style="padding:10px 8px;"><b>Femto-LASIK / LASIK</b></td><td style="padding:10px 8px;">Классические методы; есть противопоказания</td><td style="padding:10px 8px;">Часто быстрое улучшение зрения</td></tr>
            <tr><td style="padding:10px 8px;"><b>PRK / LASEK</b></td><td style="padding:10px 8px;">Альтернатива при особенностях роговицы</td><td style="padding:10px 8px;">Может быть дольше</td></tr>
          </tbody>
        </table>
        <p style="margin-top:10px;font-size:13px;color:#64748b;">Подходящий метод выбирается только после диагностики. Цены и точные показания обсуждаются на приёме.</p>
      </div>
"""
        html = html.replace(
            '</div>\n    </section>\n\n    <section class="section">\n      <h2 class="section-title">Наши врачи</h2>',
            f'</div>{table}\n    </section>\n\n    <section class="section">\n      <h2 class="section-title">Наши врачи</h2>',
            1,
        )
    # Point "Подробнее" links to #metody instead of thin pages
    html = html.replace('href="/smile-almaty/"', 'href="#metody"')
    html = html.replace('href="/femto-lasik-almaty/"', 'href="#metody"')
    html = html.replace('href="/prk-lasek-almaty/"', 'href="#metody"')
    path.write_text(html, encoding="utf-8")
    print("patched: /lazer-almaty/ #metody")


def patch_katarakta() -> None:
    path = ROOT / "katarakta-almaty" / "index.html"
    html = path.read_text(encoding="utf-8")
    html = re.sub(
        r'<section class="section">\s*<h2 class="section-title">Линзы \(ИОЛ\): какие бывают</h2>',
        '<section class="section" id="iol">\n      <h2 class="section-title">Линзы (ИОЛ): какие бывают</h2>',
        html,
        count=1,
    )
    # Remove SEO-speak if present
    html = re.sub(
        r"Если вы ищете[^<]{20,400}",
        "В AsiaKoz Алматы проводим диагностику катаракты, подбор ИОЛ и операцию факоэмульсификации с контрольными осмотрами.",
        html,
        count=1,
    )
    path.write_text(html, encoding="utf-8")
    print("patched: /katarakta-almaty/ #iol")


def patch_kosoglazie() -> None:
    path = ROOT / "kosoglazie" / "index.html"
    html = path.read_text(encoding="utf-8")
    # Insert sections before "Как проходит лечение" if missing
    if 'id="deti"' not in html:
        block = """
    <section class="section" id="deti">
      <h2 class="section-title">Косоглазие у детей</h2>
      <p class="section-subtitle">Ранняя диагностика важна для сохранения бинокулярного зрения. После осмотра врач определяет тактику: наблюдение, оптика, ортоптика или операция.</p>
    </section>
    <section class="section" id="vzroslye">
      <h2 class="section-title">Косоглазие у взрослых</h2>
      <p class="section-subtitle">У взрослых операция чаще решает эстетическую и функциональную задачу. План лечения — после обследования и оценки угла отклонения.</p>
    </section>
    <section class="section" id="operatsiya">
      <h2 class="section-title">Операция при косоглазии</h2>
      <p class="section-subtitle">Хирургия косоглазия выполняется по показаниям. Перед операцией — диагностика, обсуждение ожидаемого результата и контрольные осмотры после процедуры.</p>
    </section>
"""
        html = html.replace(
            '<section class="section">\n      <h2 class="section-title">Как проходит лечение</h2>',
            block + '\n    <section class="section">\n      <h2 class="section-title">Как проходит лечение</h2>',
            1,
        )
    # Fix related links to hub sections
    for old, new in [
        ("/kosoglazie-u-detey-almaty/", "/kosoglazie/#deti"),
        ("/kosoglazie-u-vzroslyh-almaty/", "/kosoglazie/#vzroslye"),
        ("/operatsiya-kosoglazie-almaty/", "/kosoglazie/#operatsiya"),
    ]:
        html = html.replace(old, new)
    path.write_text(html, encoding="utf-8")
    print("patched: /kosoglazie/ anchors")


def patch_diagnostika() -> None:
    path = ROOT / "diagnostika-almaty" / "index.html"
    html = path.read_text(encoding="utf-8")
    if 'id="proverka"' not in html:
        block = """
    <section class="section" id="proverka">
      <h2 class="section-title">Проверка зрения</h2>
      <p class="section-subtitle">Оцениваем остроту зрения и рефракцию — базовый этап любой офтальмологической диагностики.</p>
    </section>
    <section class="section" id="checkup">
      <h2 class="section-title">Чек-ап зрения</h2>
      <p class="section-subtitle">Расширенное обследование: зрение, давление, глазное дно и дополнительные методы по показаниям.</p>
    </section>
    <section class="section" id="konsultatsiya">
      <h2 class="section-title">Консультация офтальмолога</h2>
      <p class="section-subtitle">Врач собирает жалобы, проводит осмотр и формирует план обследования или лечения.</p>
    </section>
    <section class="section" id="glaznoe-dno">
      <h2 class="section-title">Осмотр глазного дна</h2>
      <p class="section-subtitle">Оцениваем сетчатку и диск зрительного нерва — важно при диабете, близорукости и глаукоме.</p>
    </section>
    <section class="section" id="okt">
      <h2 class="section-title">ОКТ глаза и зрительного нерва</h2>
      <p class="section-subtitle">Оптическая когерентная томография помогает детально оценить сетчатку и зрительный нерв.</p>
    </section>
    <section class="section" id="perimetriya">
      <h2 class="section-title">Периметрия</h2>
      <p class="section-subtitle">Исследование поля зрения — ключевой метод при подозрении на глаукому и неврологические изменения.</p>
    </section>
    <section class="section" id="tonometriya">
      <h2 class="section-title">Тонометрия</h2>
      <p class="section-subtitle">Измерение внутриглазного давления — обязательный этап диагностики глаукомы и предоперационного обследования.</p>
    </section>
    <section class="section" id="gonioskopiya">
      <h2 class="section-title">Гониоскопия</h2>
      <p class="section-subtitle">Осмотр угла передней камеры глаза при глаукоме и уточнении типа заболевания.</p>
    </section>
    <section class="section" id="podbor-optik">
      <h2 class="section-title">Подбор очков и контактных линз</h2>
      <p class="section-subtitle">После рефрактометрии и проверки зрения подбираем оптическую коррекцию по показаниям.</p>
    </section>
"""
        html = html.replace(
            '<section class="section">\n      <h2 class="section-title">Что входит в диагностику</h2>',
            '<section class="section" id="methods">\n      <h2 class="section-title">Что входит в диагностику</h2>',
            1,
        )
        html = html.replace(
            '<section class="section" id="methods">',
            block + '\n    <section class="section" id="methods">',
            1,
        )
    path.write_text(html, encoding="utf-8")
    print("patched: /diagnostika-almaty/ anchors")


def patch_deti() -> None:
    path = ROOT / "deti-almaty" / "index.html"
    html = path.read_text(encoding="utf-8")
    if 'id="astigmatizm"' not in html:
        block = """
    <section class="section" id="astigmatizm">
      <h2 class="section-title">Астигматизм у детей</h2>
      <p class="section-subtitle">После осмотра детский офтальмолог определяет необходимость оптики, наблюдения или дополнительного обследования.</p>
    </section>
    <section class="section" id="profilakticheskiy-osmotr">
      <h2 class="section-title">Профилактический осмотр перед школой</h2>
      <p class="section-subtitle">Проверяем остроту зрения и выявляем скрытые нарушения, которые могут мешать учёбе.</p>
    </section>
"""
        html = html.replace(
            '<section class="section">\n      <h2 class="section-title">Что мы делаем для детей</h2>',
            block + '\n    <section class="section">\n      <h2 class="section-title">Что мы делаем для детей</h2>',
            1,
        )
    path.write_text(html, encoding="utf-8")
    print("patched: /deti-almaty/ anchors")



def add_std_footer(html: str, lang: str, cities) -> str:
    """Insert the standard site footer before the container closes (pages had none)."""
    from site_chrome import std_footer
    if "<footer" in html:
        return html
    k = html.rfind("</div>", 0, html.rfind("<script"))
    return html[:k] + std_footer(lang, cities) + "\n  " + html[k:]


def write_emergency_hub() -> None:
    path = ROOT / "srochnye-simptomy-glaz-almaty" / "index.html"
    path.parent.mkdir(parents=True, exist_ok=True)
    html = """<!DOCTYPE html>
<html lang="ru">
<head>
<script async src="https://www.googletagmanager.com/gtag/js?id=AW-17817733574"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','AW-17817733574');</script>
<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);})(window,document,'script','dataLayer','GTM-TJ4QBS3W');</script>
  <meta charset="UTF-8" />
  <meta name="robots" content="index, follow, max-image-preview:large" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Срочные симптомы глаз — когда к офтальмологу в Алматы</title>
  <meta name="description" content="Вспышки, мушки, шторка, резкое падение зрения, боль и травма глаза: что требует осмотра в тот же день. Приём в AsiaKoz Алматы — 20 000 ₸, Райымбека, 176А." />
  <link rel="canonical" href="https://asiakoz.com/srochnye-simptomy-glaz-almaty/" />
  <meta property="og:type" content="article" />
  <meta property="og:locale" content="ru_KZ" />
  <meta property="og:site_name" content="AsiaKoz" />
  <meta property="og:url" content="https://asiakoz.com/srochnye-simptomy-glaz-almaty/" />
  <meta property="og:title" content="Срочные симптомы глаз — когда к офтальмологу в Алматы" />
  <meta property="og:description" content="Какие симптомы глаз требуют осмотра в тот же день и что делать до приёма врача." />
  <meta property="og:image" content="https://asiakoz.com/images/logo.png" />
  <link rel="stylesheet" href="/css/style.css?v=20261208a" />
  <script type="application/ld+json">
  {
    "@context": "https://schema.org",
    "@graph": [
      {
        "@type": "MedicalWebPage",
        "name": "Срочные симптомы глаз — когда к офтальмологу в Алматы",
        "url": "https://asiakoz.com/srochnye-simptomy-glaz-almaty/",
        "inLanguage": "ru-KZ",
        "lastReviewed": "2026-12-07",
        "about": [
          {"@type": "MedicalSignOrSymptom", "name": "Вспышки в глазах"},
          {"@type": "MedicalSignOrSymptom", "name": "Мушки перед глазами"},
          {"@type": "MedicalSignOrSymptom", "name": "Пелена (шторка) перед глазом"},
          {"@type": "MedicalSignOrSymptom", "name": "Резкое ухудшение зрения"},
          {"@type": "MedicalSignOrSymptom", "name": "Боль и покраснение глаза"},
          {"@type": "MedicalSignOrSymptom", "name": "Двоение в глазах"}
        ],
        "publisher": {"@id": "https://asiakoz.com/#organization"}
      },
      {
        "@type": "FAQPage",
        "mainEntity": [
      {"@type":"Question","name":"Это экстренная помощь 24/7?","acceptedAnswer":{"@type":"Answer","text":"Нет. AsiaKoz Алматы принимает по графику филиала: Пн–Пт 09:00–17:00, Сб до 14:00. При травме, химическом ожоге или внезапной потере зрения вне часов приёма обращайтесь в ближайший стационар или вызывайте скорую помощь (103)."}},
      {"@type":"Question","name":"Сколько стоит срочный осмотр?","acceptedAnswer":{"@type":"Answer","text":"Приём турецкого офтальмолога с полной диагностикой — 20 000 ₸, переводчик включён. Если нужна операция, цену врач назовёт после осмотра."}},
      {"@type":"Question","name":"Вспышки и мушки появились час назад — можно подождать до завтра?","acceptedAnswer":{"@type":"Answer","text":"Лучше не ждать. Внезапные вспышки вместе с новыми мушками — повод осмотреть глазное дно с расширенным зрачком в тот же день: так исключают разрыв и отслойку сетчатки."}},
      {"@type":"Question","name":"Что делать, если в глаз попала химия?","acceptedAnswer":{"@type":"Answer","text":"Сразу промывайте глаз чистой проточной водой не меньше 15 минут, не трите глаз и после промывания срочно обратитесь к врачу."}},
      {"@type":"Question","name":"Что взять на приём?","acceptedAnswer":{"@type":"Answer","text":"Удостоверение личности, список лекарств, очки или линзы, результаты прошлых обследований. После расширения зрачка 3–4 часа нельзя садиться за руль — приезжайте с сопровождающим."}}
        ]
      },
      {
        "@type": "BreadcrumbList",
        "itemListElement": [
          {"@type": "ListItem", "position": 1, "name": "Главная", "item": "https://asiakoz.com/"},
          {"@type": "ListItem", "position": 2, "name": "Услуги", "item": "https://asiakoz.com/uslugi/"},
          {"@type": "ListItem", "position": 3, "name": "Срочные симптомы", "item": "https://asiakoz.com/srochnye-simptomy-glaz-almaty/"}
        ]
      }
    ]
  }
  </script>
</head>
<body>
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=GTM-TJ4QBS3W" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
  <div class="container">
    <header class="site-header">
      <a href="/" class="logo" title="AsiaKoz"><img src="/images/logo-asiakoz.png" alt="AsiaKoz" class="logo-img" /></a>
""" + NAV_RU + """
      <a href="https://wa.me/77003600180" class="btn btn-header" target="_blank" rel="noopener">Записаться</a>
    </header>
    <nav class="breadcrumb"><a href="/">Главная</a> / <a href="/uslugi/">Услуги</a> / Срочные симптомы</nav>

    <section class="seo-hero spa-hero">
      <div class="spa-eyebrow">AsiaKoz · Алматы</div>
      <h1>Когда срочно обращаться к офтальмологу</h1>
      <p>Некоторые симптомы требуют осмотра в ближайшее время: вспышки света, внезапные «мушки», пелена или резкое падение зрения. Ниже — ориентиры, когда лучше не ждать. Решение о срочности и тактике принимает врач после осмотра.</p>
      <p><b>AsiaKoz Алматы:</b> пр. Райымбека, 176А · <a href="tel:+77778880180">+7 777 888 01 80</a> · <a href="https://wa.me/77003600180">WhatsApp</a></p>
      <p style="margin-top:12px;"><a class="btn" href="https://wa.me/77003600180?text=%D0%97%D0%B4%D1%80%D0%B0%D0%B2%D1%81%D1%82%D0%B2%D1%83%D0%B9%D1%82%D0%B5!%20%D0%9D%D1%83%D0%B6%D0%BD%D0%B0%20%D1%81%D1%80%D0%BE%D1%87%D0%BD%D0%B0%D1%8F%20%D0%BA%D0%BE%D0%BD%D1%81%D1%83%D0%BB%D1%8C%D1%82%D0%B0%D1%86%D0%B8%D1%8F%20%D0%BE%D1%84%D1%82%D0%B0%D0%BB%D1%8C%D0%BC%D0%BE%D0%BB%D0%BE%D0%B3%D0%B0">Написать в WhatsApp</a></p>
    </section>

    <section class="section" id="kogda">
      <h2 class="section-title">Когда идти к врачу в тот же день</h2>
      <p>Сразу или в течение нескольких часов к офтальмологу нужно, если:</p>
      <ul>
        <li>зрение одного или обоих глаз резко упало за минуты или часы;</li>
        <li>появились вспышки света и много новых «мушек»;</li>
        <li>сбоку или сверху наползает тень, «шторка», часть поля зрения пропала;</li>
        <li>глаз сильно болит, покраснел, болит голова, тошнит, вокруг источников света видны радужные круги;</li>
        <li>глаз травмирован, в него попало инородное тело или химическое вещество;</li>
        <li>внезапно появилось двоение.</li>
      </ul>
      <p>Если такие симптомы начались вне графика клиники, не ждите утра — обращайтесь в стационар или по номеру 103. Диагноз и срочность определяет врач после осмотра.</p>
    </section>

    <section class="section" id="vspyshki">
      <h2 class="section-title">Вспышки в глазах</h2>
      <p>Вспышки — короткие молнии или искры, чаще сбоку, заметнее в темноте. Их вызывает натяжение сетчатки стекловидным телом. С возрастом стекловидное тело отслаивается от сетчатки, и в этот момент сетчатка может надорваться.</p>
      <p>Срочно, если вспышки появились впервые, их стало больше, вместе с ними пришли новые мушки или тень в поле зрения. Врач расширяет зрачок и осматривает периферию сетчатки. Свежий разрыв без отслойки часто закрывают лазером за одну процедуру; если начать поздно, может понадобиться <a href="/vitrektomiya-almaty/">витрэктомия</a>.</p>
    </section>
    <section class="section" id="mushki">
      <h2 class="section-title">Мушки перед глазами</h2>
      <p>Единичные полупрозрачные точки и нити, которые плавают за взглядом и знакомы годами, обычно не опасны. Это помутнения стекловидного тела.</p>
      <p>Повод для осмотра в тот же день — когда мушки появились внезапно и сразу много, похожи на «облако», «паутину» или «копоть», особенно вместе со вспышками. Так может выглядеть кровоизлияние в стекловидное тело или разрыв сетчатки. Людям с диабетом и высокой близорукостью это особенно важно.</p>
    </section>
    <section class="section" id="pelena">
      <h2 class="section-title">Пелена или шторка перед глазом</h2>
      <p>Тень, которая наползает с одной стороны и не уходит при моргании, — частый признак <a href="/otsloyka-setchatki-almaty/">отслойки сетчатки</a>. Это экстренная ситуация: чем раньше операция, тем больше шансов сохранить зрение, особенно пока не затронут центр (макула).</p>
      <p>Равномерная пелена на обоих глазах, которая нарастает месяцами, чаще связана с <a href="/katarakta-almaty/">катарактой</a>. Она не экстренная, но требует плановой диагностики.</p>
    </section>
    <section class="section" id="rezkoe">
      <h2 class="section-title">Резкое ухудшение зрения</h2>
      <p>Если один глаз за короткое время перестал видеть или центр изображения стал искажённым, размытым, с тёмным пятном, причины могут быть разные: закупорка сосуда сетчатки, кровоизлияние, отёк или разрыв макулы, воспаление зрительного нерва. Часть из них лечат только в первые часы и дни.</p>
      <p>Проверьте каждый глаз отдельно, закрывая второй ладонью. Если прямые линии (дверной проём, плитка) кажутся волнистыми — скажите об этом врачу.</p>
    </section>
    <section class="section" id="bol">
      <h2 class="section-title">Боль, покраснение и радужные круги</h2>
      <p>Сильная боль в глазу и голове, красный твёрдый на ощупь глаз, затуманивание и радужные круги вокруг ламп, иногда тошнота — признаки острого приступа <a href="/glaukoma-almaty/">глаукомы</a>. Давление в глазу нужно снизить в течение часов.</p>
      <p>Покраснение без боли и без снижения зрения чаще бывает при конъюнктивите или сухости глаза — здесь достаточно планового приёма.</p>
    </section>
    <section class="section" id="travma">
      <h2 class="section-title">Травма и химический ожог</h2>
      <p>При попадании кислоты, щёлочи, бытовой химии сразу промывайте глаз проточной водой не меньше 15 минут, оттягивая веки, и только потом езжайте к врачу. При ранении не трите глаз, не вынимайте застрявший предмет, наложите сухую чистую повязку.</p>
    </section>
    <section class="section" id="dvoenie">
      <h2 class="section-title">Внезапное двоение</h2>
      <p>Двоение, которое появилось внезапно, особенно с опущенным веком, головной болью, слабостью в руке или нарушением речи, может быть неврологическим. В этом случае вызывайте скорую (103). Если двоение нарастает постепенно, запишитесь на плановый осмотр — косоглазие у взрослых лечится, см. <a href="/kosoglazie/">косоглазие</a>.</p>
    </section>

    <section class="section" id="priyom">
      <h2 class="section-title">Как проходит срочный осмотр в AsiaKoz</h2>
      <p>Проверяют остроту зрения и внутриглазное давление, осматривают глаз под микроскопом, затем расширяют зрачок и смотрят сетчатку. По показаниям делают ОКТ сетчатки. Приём турецкого офтальмолога с полной диагностикой — 20 000 ₸, переводчик включён. Напишите в WhatsApp, что беспокоит, — администратор подскажет ближайшее время.</p>
      <p>Филиалы: <a href="/almaty/">Алматы</a>, пр. Райымбека, 176А · <a href="/aktau/">Актау</a>, 7А мкр, 11/3 · <a href="/shymkent/">Шымкент</a>, ул. Байтурсынова, 86/7.</p>
    </section>

    <section class="section faq">
      <h2 class="section-title">Частые вопросы</h2>
      <details><summary>Это экстренная помощь 24/7?</summary><p>Нет. AsiaKoz Алматы принимает по графику филиала: Пн–Пт 09:00–17:00, Сб до 14:00. При травме, химическом ожоге или внезапной потере зрения вне часов приёма обращайтесь в ближайший стационар или вызывайте скорую помощь (103).</p></details>
      <details><summary>Сколько стоит срочный осмотр?</summary><p>Приём турецкого офтальмолога с полной диагностикой — 20 000 ₸, переводчик включён. Если нужна операция, цену врач назовёт после осмотра.</p></details>
      <details><summary>Вспышки и мушки появились час назад — можно подождать до завтра?</summary><p>Лучше не ждать. Внезапные вспышки вместе с новыми мушками — повод осмотреть глазное дно с расширенным зрачком в тот же день: так исключают разрыв и отслойку сетчатки.</p></details>
      <details><summary>Что делать, если в глаз попала химия?</summary><p>Сразу промывайте глаз чистой проточной водой не меньше 15 минут, не трите глаз и после промывания срочно обратитесь к врачу.</p></details>
      <details><summary>Что взять на приём?</summary><p>Удостоверение личности, список лекарств, очки или линзы, результаты прошлых обследований. После расширения зрачка 3–4 часа нельзя садиться за руль — приезжайте с сопровождающим.</p></details>
    </section>

    <p style="margin:24px 0;"><a class="link" href="/diagnostika-almaty/">Диагностика зрения в Алматы →</a> · <a class="link" href="/setchatka-almaty/">Сетчатка →</a> · <a class="link" href="/prices/">Цены →</a></p>
  </div>
  <script src="/js/conversion.js?v=2"></script>
  <script src="/js/compliance.js?v=14"></script>
</body>
</html>
"""
    html = add_std_footer(html, "ru", ("almaty",))
    path.write_text(html, encoding="utf-8")
    print("wrote: /srochnye-simptomy-glaz-almaty/")


def write_uslugi_catalog() -> None:
    path = ROOT / "uslugi" / "index.html"
    html = """<!DOCTYPE html>
<html lang="ru">
<head>
<script async src="https://www.googletagmanager.com/gtag/js?id=AW-17817733574"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','AW-17817733574');</script>
<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);})(window,document,'script','dataLayer','GTM-TJ4QBS3W');</script>
  <meta charset="UTF-8" />
  <meta name="robots" content="index, follow, max-image-preview:large" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Услуги офтальмологической клиники AsiaKoz</title>
  <meta name="description" content="Каталог услуг AsiaKoz: диагностика, лазерная коррекция, катаракта, витрэктомия, глаукома, косоглазие, детская офтальмология. Алматы и Актау." />
  <link rel="canonical" href="https://asiakoz.com/uslugi/" />
  <link rel="alternate" hreflang="ru-KZ" href="https://asiakoz.com/uslugi/" />
  <link rel="alternate" hreflang="kk-KZ" href="https://asiakoz.com/kk/uslugi/" />
  <link rel="alternate" hreflang="x-default" href="https://asiakoz.com/uslugi/" />
  <meta property="og:site_name" content="AsiaKoz" />
  <meta property="og:type" content="website" />
  <meta property="og:title" content="Услуги офтальмологической клиники AsiaKoz" />
  <meta property="og:description" content="Каталог направлений AsiaKoz в Алматы и Актау." />
  <meta property="og:url" content="https://asiakoz.com/uslugi/" />
  <meta property="og:image" content="https://asiakoz.com/images/logo.png" />
  <script type="application/ld+json">
  {"@context":"https://schema.org","@type":"MedicalWebPage","name":"Услуги AsiaKoz","url":"https://asiakoz.com/uslugi/","isPartOf":{"@type":"WebSite","name":"AsiaKoz","url":"https://asiakoz.com/"}}
  </script>
  <link rel="icon" href="/favicon.ico" />
  <link rel="stylesheet" href="/css/style.css?v=20261208a" />
</head>
<body>
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=GTM-TJ4QBS3W" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
  <div class="container">
    <header class="site-header">
      <a href="/" class="logo" title="AsiaKoz"><img src="/images/logo-asiakoz.png" alt="AsiaKoz" class="logo-img" /></a>
""" + NAV_RU + """
      <div class="header-right">
        <div class="lang-switch" role="group" aria-label="Язык">
          <a href="/kk/uslugi/" hrefLang="kk">KZ</a>
          <a class="is-active" hrefLang="ru" aria-current="page">RU</a>
        </div>
        <a href="https://wa.me/77003600180" class="btn btn-header" target="_blank" rel="noopener">Записаться</a>
      </div>
    </header>
    <nav class="breadcrumb"><a href="/">Главная</a> / Услуги</nav>

    <section class="spa-hero">
      <div class="spa-eyebrow">AsiaKoz · Услуги</div>
      <h1>Услуги AsiaKoz</h1>
      <p>Краткий каталог направлений. Подробности, врачи и запись — на странице услуги. Алматы, Актау и Шымкент работают.</p>
    </section>

    <section class="section">

      <div class="catalog-grid">
        <article class="catalog-card" id="diagnostika">
          <h2>Диагностика зрения</h2>
          <p>Полный осмотр: острота зрения, давление, глазное дно и дополнительные методы по показаниям. Нужна как перед операцией, так и при жалобах на зрение.</p>
          <a class="btn" href="/diagnostika-almaty/">Подробнее</a>
        </article>
        <article class="catalog-card" id="lazer">
          <h2>Лазерная коррекция</h2>
          <p>ReLEx SMILE — в Алматы и Актау, LASIK и PRK — в Шымкенте. Метод выбираем после диагностики. Подходит не всем: решение принимает врач по параметрам роговицы и противопоказаниям.</p>
          <a class="btn" href="/laser/">Подробнее</a>
        </article>
        <article class="catalog-card" id="katarakta">
          <h2>Катаракта</h2>
          <p>Диагностика, подбор ИОЛ и факоэмульсификация. Сравниваем монофокальные, торические и мультифокальные линзы по показаниям пациента.</p>
          <a class="btn" href="/katarakta-almaty/">Подробнее</a>
        </article>
        <article class="catalog-card" id="vitrektomiya">
          <h2>Витрэктомия</h2>
          <p>Хирургия стекловидного тела и сетчатки при отслойке, кровоизлияниях и других показаниях. Тактика — после обследования витреоретинолога.</p>
          <a class="btn" href="/vitrektomiya-almaty/">Подробнее</a>
        </article>
        <article class="catalog-card" id="glaukoma">
          <h2>Глаукома</h2>
          <p>Контроль внутриглазного давления, поле зрения, ОКТ. Лечение: капли, лазер или операция — по стадии и ответу на терапию.</p>
          <a class="btn" href="/glaukoma-almaty/">Подробнее</a>
        </article>
        <article class="catalog-card" id="kosoglazie">
          <h2>Косоглазие</h2>
          <p>Диагностика и хирургия косоглазия у детей и взрослых. В Актау — отдельная страница с врачами и записью филиала.</p>
          <a class="btn" href="/kosoglazie/">Алматы</a>
          <a class="btn btn-outline" href="/kosoglazie-aktau/" style="margin-left:6px;">Актау</a>
        </article>
        <article class="catalog-card" id="icl">
          <h2>ICL</h2>
          <p>Имплантация факичных линз — альтернатива лазерной коррекции при высоких степенях нарушения или тонкой роговице, по показаниям.</p>
          <a class="btn" href="/icl-almaty/">Подробнее</a>
        </article>
        <article class="catalog-card" id="deti">
          <h2>Детская офтальмология</h2>
          <p>Осмотр детей, профосмотры, астигматизм и контроль миопии. План наблюдения или лечения — после приёма детского офтальмолога.</p>
          <a class="btn" href="/deti-almaty/">Подробнее</a>
        </article>
        <article class="catalog-card" id="retinopatiya">
          <h2>Диабетическая ретинопатия</h2>
          <p>Осмотр глазного дна, ОКТ и лечение осложнений диабета со стороны сетчатки по результатам обследования.</p>
          <a class="btn" href="/diabeticheskaya-retinopatiya-almaty/">Подробнее</a>
        </article>
        <article class="catalog-card" id="setchatka">
          <h2>Сетчатка / Retina</h2>
          <p>Hub по заболеваниям сетчатки: разрывы, отслойка, макулярные изменения. Отсюда — к профильным страницам и витрэктомии.</p>
          <a class="btn" href="/setchatka-almaty/">Подробнее</a>
        </article>
        <article class="catalog-card" id="srochno">
          <h2>Срочные симптомы</h2>
          <p>Вспышки, мушки, пелена, резкое ухудшение зрения — когда лучше обратиться к офтальмологу без откладывания.</p>
          <a class="btn" href="/srochnye-simptomy-glaz-almaty/">Подробнее</a>
        </article>
        <article class="catalog-card">
          <h2>Врачи</h2>
          <p>Каталог офтальмологов и хирургов сети AsiaKoz. Выберите врача и запишитесь через WhatsApp филиала.</p>
          <a class="btn" href="/doctors/">Каталог врачей</a>
        </article>
      </div>
    </section>

    <div class="cta-block" style="margin-top:28px;">
      <h2>Запись на консультацию</h2>
      <p>Алматы: <a href="tel:+77778880180">+7 777 888 01 80</a> · Актау: <a href="tel:+77758630180">+7 775 863 01 80</a> · Шымкент: <a href="tel:+77080750180">+7 708 075 01 80</a></p>
      <a href="https://wa.me/77003600180" class="btn" target="_blank" rel="noopener">WhatsApp Алматы</a>
      <a href="https://wa.me/77758630180" class="btn btn-outline" target="_blank" rel="noopener" style="margin-left:8px;">WhatsApp Актау</a>
      <a href="https://wa.me/77080750180" class="btn btn-outline" target="_blank" rel="noopener" style="margin-left:8px;">WhatsApp Шымкент</a>
    </div>
  </div>
  <script src="/js/compliance.js?v=14"></script>
</body>
</html>
"""
    html = add_std_footer(html, "ru", ("almaty", "aqtau", "shymkent"))
    path.write_text(html, encoding="utf-8")
    print("rewrote: /uslugi/ short catalog")


def update_htaccess(merges: list[dict]) -> None:
    path = ROOT / ".htaccess"
    text = path.read_text(encoding="utf-8") if path.exists() else "RewriteEngine On\n"
    marker = "# Thin page merges → hub pages"
    if marker in text:
        # replace block
        text = re.sub(
            rf"{re.escape(marker)}[\s\S]*?(?=\n# |\Z)",
            "",
            text,
        )
    lines = [marker]
    for m in merges:
        src = m["from"].strip("/")
        dest = m["to"]
        # Apache Location without hash is fine; browser keeps hash from client if needed
        dest_path = dest.split("#", 1)[0]
        lines.append(f"RewriteRule ^{re.escape(src)}/?$ {dest_path} [L,R=301]")
    block = "\n".join(lines) + "\n"
    if not text.endswith("\n"):
        text += "\n"
    text += "\n" + block
    path.write_text(text, encoding="utf-8")
    print("updated: .htaccess merge rules")


def main() -> None:
    merges = load_merges()
    write_uslugi_catalog()
    write_emergency_hub()
    patch_lazer()
    patch_katarakta()
    patch_kosoglazie()
    patch_diagnostika()
    patch_deti()
    for m in merges:
        write_soft_redirect(m["from"], m["to"], m["title"])
    update_htaccess(merges)
    print("url merges applied:", len(merges))


if __name__ == "__main__":
    main()
