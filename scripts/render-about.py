#!/usr/bin/env python3
"""«О клинике» page: /o-klinike/ and /kk/o-klinike/.

Why: until 30.11.2026 the menu item «О клинике» only scrolled to a four-card block on the
home page; the site had no page that says who runs the clinic, where the branches are,
which doctors work where, prices, ratings and the licence. Facts here come from the
branch data (asiakoz-homepage/src/data/branches.js, ratings.js), the licence block on
/glaznaya-klinika-almaty/ and the price list. Runs from build-seo.py.
"""
from __future__ import annotations

import html
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://asiakoz.com"
_spec = importlib.util.spec_from_file_location("news", ROOT / "scripts" / "render-news-pages.py")
news = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(news)

BRANCHES = [
    {
        "ru": "Алматы", "kk": "Алматы", "href": ("/almaty/", "/kk/almaty/"),
        "addr": ("проспект Райымбека, 176А", "Райымбек даңғылы, 176А"),
        "phone": "+7 777 888 01 80", "tel": "+77778880180", "wa": "77003600180", "wa_show": "+7 700 360 01 80",
        "photo": "/images/clinic/almaty/3.jpg",
        "rating": ("4,9", "1 443", "https://2gis.kz/almaty/firm/70000001081905733/tab/reviews"),
        "what": ("ReLEx SMILE, катаракта, витрэктомия, косоглазие, пересадка роговицы, глаукома, детский приём",
                 "ReLEx SMILE, катаракта, витрэктомия, қылилық, мөлдір қабықты ауыстыру, глаукома, балалар қабылдауы"),
    },
    {
        "ru": "Актау", "kk": "Ақтау", "href": ("/aktau/", "/kk/aqtau/"),
        "addr": ("7А микрорайон, 11/3, 1 этаж", "7А шағынауданы, 11/3, 1-қабат"),
        "phone": "+7 775 863 01 80", "tel": "+77758630180", "wa": "77758630180", "wa_show": "+7 775 863 01 80",
        "photo": "/images/clinic/aktau/1.jpg",
        "rating": ("4,8", "521", "https://2gis.kz/aktau/firm/70000001104276081/tab/reviews"),
        "what": ("ReLEx SMILE, косоглазие, катаракта, приём взрослых и детей",
                 "ReLEx SMILE, қылилық, катаракта, ересектер мен балаларды қабылдау"),
    },
    {
        "ru": "Шымкент", "kk": "Шымкент", "href": ("/shymkent/", "/kk/shymkent/"),
        "addr": ("улица Байтурсынова, 86/7, мкр. Туран", "Байтұрсынов көшесі, 86/7, Тұран"),
        "phone": "+7 708 075 01 80", "tel": "+77080750180", "wa": "77080750180", "wa_show": "+7 708 075 01 80",
        "photo": "/images/clinic/shymkent/2.jpg",
        "rating": ("4,9", "116", "https://2gis.kz/shymkent/firm/70000001116492847/tab/reviews"),
        "what": ("LASIK и PRK, катаракта, диагностика, хирургия",
                 "LASIK және PRK, катаракта, диагностика, хирургия"),
    },
]

DOCTORS = json.loads((ROOT / "data" / "doctors.json").read_text(encoding="utf-8"))["doctors"]
CITY = {"almaty": ("Алматы", "Алматы"), "aqtau": ("Актау", "Ақтау"), "shymkent": ("Шымкент", "Шымкент")}

# (file, ru alt, kk alt) — 2GIS photos without people, see images/clinic/
GALLERY = [
    ("/images/clinic/almaty/3.jpg", "Ресепшн AsiaKoz в Алматы", "AsiaKoz Алматы ресепшені"),
    ("/images/clinic/aktau/5.jpg", "Диагностический прибор Zeiss в AsiaKoz", "AsiaKoz-тағы Zeiss диагностикалық құрылғысы"),
    ("/images/clinic/aktau/6.jpg", "Кабинет диагностики AsiaKoz Актау", "AsiaKoz Ақтау диагностика кабинеті"),
    ("/images/clinic/aktau/4.jpg", "Детский уголок в AsiaKoz Актау", "AsiaKoz Ақтаудағы балалар бұрышы"),
    ("/images/clinic/aktau/2.jpg", "Холл AsiaKoz Актау", "AsiaKoz Ақтау холы"),
    ("/images/clinic/almaty/1.jpg", "Зона ожидания AsiaKoz Алматы", "AsiaKoz Алматы күту аймағы"),
    ("/images/clinic/shymkent/1.jpg", "AsiaKoz Шымкент", "AsiaKoz Шымкент"),
    ("/images/clinic/almaty/2.jpg", "Интерьер AsiaKoz Алматы", "AsiaKoz Алматы интерьері"),
]

PRICES = [
    ("Приём турецкого офтальмолога (диагностика, врач и переводчик включены)", "Түрік офтальмологының қабылдауы (диагностика, дәрігер және аудармашы кіреді)", "20 000 ₸", "20 000 ₸"),
    ("Приём казахстанского офтальмолога", "Қазақстандық офтальмолог қабылдауы", "10 000–15 000 ₸", "10 000–15 000 ₸"),
    ("ReLEx SMILE, оба глаза (Алматы, Актау)", "ReLEx SMILE, екі көз (Алматы, Ақтау)", "650 000 ₸", "650 000 ₸"),
    ("LASIK / PRK, оба глаза (Шымкент)", "LASIK / PRK, екі көз (Шымкент)", "от 300 000 / от 200 000 ₸", "300 000 / 200 000 ₸-ден"),
    ("Операция катаракты", "Катаракта операциясы", "от 450 000 ₸", "450 000 ₸-ден"),
    ("Операция при глаукоме", "Глаукома операциясы", "от 500 000 ₸", "500 000 ₸-ден"),
    ("Операция на косоглазие", "Қылилық операциясы", "от 600 000 ₸", "600 000 ₸-ден"),
    ("Витрэктомия (Алматы, Актау)", "Витрэктомия (Алматы, Ақтау)", "от 1 000 000 ₸", "1 000 000 ₸-ден"),
    ("Витрэктомия (Шымкент)", "Витрэктомия (Шымкент)", "от 600 000 ₸", "600 000 ₸-ден"),
]

CSS = """  <style>
  .ab{max-width:1080px}.ab p,.ab li{font-size:17px;line-height:1.65}
  .ab h2.section-title{font-size:26px;margin:44px 0 14px}
  .ab-hero{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);gap:28px;align-items:center;margin-top:8px}
  .ab-hero h1.section-title{font-size:38px;line-height:1.15;margin:0 0 14px}
  .ab-hero figure{margin:0;border-radius:20px;overflow:hidden;aspect-ratio:4/5;box-shadow:0 20px 40px -24px rgba(12,18,34,.45)}
  .ab-hero figure img,.ab-photo img,.ab-doc img,.ab-gal img{width:100%;height:100%;object-fit:cover;display:block}
  .ab-cta{display:flex;flex-wrap:wrap;gap:10px;margin-top:18px}
  .ab-stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:28px 0 0}
  .ab-stat{background:var(--accent-soft);border-radius:14px;padding:16px}
  .ab-stat b{display:block;font-size:26px;color:var(--accent-hover)}.ab-stat span{font-size:14px;color:var(--text-muted)}
  .ab-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
  .ab-card{border:1px solid rgba(12,18,34,.1);border-radius:16px;overflow:hidden;background:#fff}
  .ab-photo{aspect-ratio:4/3;background:var(--accent-soft)}
  .ab-card .ab-body{padding:16px}
  .ab-card h3{margin:0 0 8px;font-size:20px}.ab-card p{font-size:15px;margin:4px 0}
  .ab-steps{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;list-style:none;padding:0;counter-reset:st}
  .ab-steps li{counter-increment:st;border-top:3px solid var(--accent);padding-top:12px;font-size:15px}
  .ab-steps li::before{content:counter(st);display:block;font-size:28px;font-weight:800;color:var(--accent-hover);line-height:1.1}
  .ab-steps b{display:block;font-size:16px;margin:4px 0}
  .ab-docs{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;list-style:none;padding:0;margin:0}
  .ab-doc{border-radius:16px;overflow:hidden;background:#fff;border:1px solid rgba(12,18,34,.1)}
  .ab-doc .ph{aspect-ratio:3/4;background:linear-gradient(180deg,#e6f5f2,#f6fbfa)}
  .ab-doc .tx{padding:12px 14px;font-size:14px;line-height:1.45}
  .ab-doc .tx a{font-weight:800;font-size:16px;color:var(--text);text-decoration:none}
  .ab-doc .city{display:inline-block;font-size:12px;font-weight:700;color:var(--accent-hover);background:var(--accent-soft);border-radius:99px;padding:2px 8px;margin:6px 0}
  .ab-gal{display:flex;gap:12px;overflow-x:auto;scroll-snap-type:x mandatory;padding-bottom:8px}
  .ab-gal figure{flex:0 0 min(260px,70vw);aspect-ratio:3/4;margin:0;border-radius:14px;overflow:hidden;scroll-snap-align:start}
  .ab-treat{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;list-style:none;padding:0}
  .ab-treat li{border:1px solid rgba(12,18,34,.1);border-radius:14px;padding:14px 16px;font-size:15px}
  .ab-treat a{font-weight:800;font-size:16px}
  .ab-price{width:100%;border-collapse:collapse;font-size:15px}.ab-price td{padding:10px 8px;border-bottom:1px solid rgba(12,18,34,.08)}
  .ab-price td:last-child{text-align:right;font-weight:700;white-space:nowrap}
  .ab-lic{background:var(--accent-soft);border-radius:16px;padding:18px 20px}
  .ab .ab-card a,.ab .ab-doc a,.ab .ab-treat a{display:inline!important;padding:0!important;border:0!important;background:none!important;box-shadow:none!important;border-radius:0!important}
  .ab .ab-card p a{color:var(--accent-hover);font-weight:600}
  .ab .ab-card h3 a{color:var(--text);font-weight:800}
  @media(max-width:900px){.ab-docs{grid-template-columns:repeat(2,minmax(0,1fr))}.ab-steps,.ab-stats{grid-template-columns:repeat(2,minmax(0,1fr))}.ab-treat{grid-template-columns:repeat(2,minmax(0,1fr))}}
  @media(max-width:700px){.ab-hero{grid-template-columns:minmax(0,1fr)}.ab-hero h1.section-title{font-size:28px}.ab-hero figure{aspect-ratio:4/3}.ab-grid,.ab-treat{grid-template-columns:minmax(0,1fr)}}
  </style>"""


def render(lang: str) -> str:
    kk = lang == "kk"
    i = 1 if kk else 0
    pre = "/kk" if kk else ""
    h = html.escape
    T = (lambda ru, kz: kz if kk else ru)

    stats = [
        ("3", T("филиала: Алматы, Актау, Шымкент", "филиал: Алматы, Ақтау, Шымкент")),
        (str(len(DOCTORS)), T("врачей: турецкие и казахстанские офтальмологи", "дәрігер: түрік және қазақстандық офтальмологтар")),
        ("4,9", T("рейтинг в 2ГИС, 1 443 оценки в Алматы", "2ГИС рейтингі, Алматыда 1 443 баға")),
        ("20 000 ₸", T("приём турецкого врача с диагностикой и переводчиком", "түрік дәрігерінің қабылдауы, диагностика мен аудармашы")),
    ]
    stats_html = "".join(f'<div class="ab-stat"><b>{h(a)}</b><span>{h(b)}</span></div>' for a, b in stats)

    branches = ""
    for b in BRANCHES:
        r, cnt, url = b["rating"]
        city = b["kk" if kk else "ru"]
        branches += (
            f'<div class="ab-card"><div class="ab-photo"><img src="{b["photo"]}" alt="AsiaKoz {h(city)}" width="900" height="675" loading="lazy" decoding="async"></div>'
            f'<div class="ab-body"><h3><a class="link" href="{b["href"][i]}">{h(city)}</a></h3>'
            f'<p>{h(b["addr"][i])}</p>'
            f'<p>WhatsApp: <a href="https://wa.me/{b["wa"]}" target="_blank" rel="noopener" data-fixed-contact>{b["wa_show"]}</a></p>'
            f'<p>{T("Пн–Пт 09:00–17:00, Сб до 14:00", "Дс–Жм 09:00–17:00, Сб 14:00-ге дейін")}</p>'
            f'<p><a href="{url}" target="_blank" rel="noopener">2ГИС: ★ {r} · {cnt} {T("оценок", "баға")}</a></p>'
            f'<p style="color:var(--text-muted)">{h(b["what"][i])}</p></div></div>'
        )

    docs = ""
    for d in DOCTORS:
        name = d["nameKz"] if kk else d["nameRu"]
        role = d["roleKz"] if kk else d["roleRu"]
        tags = ", ".join((d["tagsKz"] if kk else d["tagsRu"])[:4]).lower()
        cities = " · ".join(CITY[c][i] for c in d.get("cities", []) if c in CITY)
        img = d["image"].rsplit(".", 1)[0] + ".webp"
        href = d.get("kkHref") if kk else d["href"]
        docs += (
            f'<li class="ab-doc"><div class="ph"><img src="{img}" alt="{h(name)}" width="768" height="1024" loading="lazy" decoding="async"></div>'
            f'<div class="tx"><a href="{href}">{h(name)}</a><br><span class="city">{h(cities)}</span><br>'
            f'{h(role)}<br><span style="color:var(--text-muted)">{h(tags)}</span></div></li>'
        )

    gallery = "".join(
        f'<figure><img src="{src}" alt="{h(ak if kk else ar)}" width="900" height="1200" loading="lazy" decoding="async"></figure>'
        for src, ar, ak in GALLERY
    )
    prices = "".join(f"<tr><td>{h(k if kk else r)}</td><td>{h(vk if kk else vr)}</td></tr>" for r, k, vr, vk in PRICES)

    steps = [
        (T("Запись", "Жазылу"), T("Пишете в WhatsApp филиала — администратор подберёт день и врача.", "Филиалдың WhatsApp-ына жазасыз — әкімші күн мен дәрігерді таңдап береді.")),
        (T("Диагностика", "Диагностика"), T("Полное обследование и приём турецкого врача с переводчиком — 20 000 ₸.", "Толық тексеру және аудармашымен түрік дәрігерінің қабылдауы — 20 000 ₸.")),
        (T("План и цена", "Жоспар мен баға"), T("Врач объясняет диагноз, варианты лечения и называет точную стоимость.", "Дәрігер диагнозды, ем түрлерін түсіндіріп, нақты бағасын айтады.")),
        (T("Лечение и контроль", "Ем және бақылау"), T("Операция или лечение в клинике, затем осмотры после лечения.", "Клиникада ота немесе ем, кейін емнен соңғы тексерулер.")),
    ]
    steps_html = "".join(f"<li><b>{h(t)}</b>{h(d)}</li>" for t, d in steps)

    treat = [
        (f"{pre}/laser/", T("Лазерная коррекция", "Лазерлік түзету"), T("ReLEx SMILE — Алматы и Актау; LASIK и PRK — Шымкент", "ReLEx SMILE — Алматы мен Ақтау; LASIK және PRK — Шымкент")),
        (f"{pre}/katarakta-almaty/", T("Катаракта", "Катаракта"), T("Замена хрусталика, линзы Alcon и Rayner", "Хрусталикті ауыстыру, Alcon және Rayner линзалары")),
        (f"{pre}/vitrektomiya-almaty/", T("Сетчатка и витрэктомия", "Тор қабық және витрэктомия"), T("Отслойка сетчатки, кровоизлияния, макула", "Тор қабықтың ажырауы, қан құйылу, макула")),
        (f"{pre}/kosoglazie/", T("Косоглазие", "Қылилық"), T("Операции у детей и взрослых", "Балалар мен ересектерге ота")),
        (f"{pre}/glaukoma-almaty/", T("Глаукома", "Глаукома"), T("Давление, капли, лазер, операция", "Қысым, тамшы, лазер, ота")),
        (f"{pre}/deti-almaty/", T("Детский офтальмолог", "Балалар офтальмологы"), T("Проверка зрения, близорукость, косоглазие", "Көру тексеру, миопия, қылилық")),
    ]
    treat_html = "".join(f'<li><a class="link" href="{u}">{h(t)}</a><br><span style="color:var(--text-muted)">{h(d)}</span></li>' for u, t, d in treat)

    title = T("О клинике AsiaKoz — глазные клиники в Алматы, Актау и Шымкенте",
              "AsiaKoz клиникасы туралы — Алматы, Ақтау және Шымкенттегі көз клиникалары")
    h1 = T("О клинике AsiaKoz", "AsiaKoz клиникасы туралы")
    desc = T("AsiaKoz (Азиякөз) — сеть глазных клиник с турецкими офтальмохирургами: 3 филиала, врачи, фото клиник, цены, рейтинг 4,9 в 2ГИС, лицензия.",
             "AsiaKoz (Азиякөз) — түрік офтальмохирургтері жұмыс істейтін көз клиникалары: 3 филиал, дәрігерлер, клиника суреттері, бағалар, лицензия.")

    body = f"""    <article class="section ab">
      <div class="ab-hero">
        <div>
          <h1 class="section-title">{h1}</h1>
          <p>{T("AsiaKoz (Азиякөз) — сеть офтальмологических клиник в Казахстане, где принимают и оперируют турецкие офтальмохирурги вместе с казахстанскими врачами. Весь путь — в одной клинике: диагностика, консультация, лазерная коррекция зрения, операции на хрусталике, сетчатке, роговице и глазных мышцах, наблюдение после лечения.",
                 "AsiaKoz (Азиякөз) — Қазақстандағы офтальмологиялық клиникалар желісі. Мұнда түрік офтальмохирургтері қазақстандық дәрігерлермен бірге қабылдап, ота жасайды. Барлық жол бір клиникада: диагностика, кеңес, лазерлік көру түзету, хрусталик, тор қабық, мөлдір қабық және көз бұлшықеттеріне ота, емнен кейінгі бақылау.")}</p>
          <p>{T("Приём турецкого врача идёт с переводчиком, поэтому знать турецкий язык не нужно. План лечения и точную цену врач называет после полной диагностики.",
                 "Түрік дәрігерінің қабылдауы аудармашымен өтеді, түрік тілін білу қажет емес. Ем жоспары мен нақты бағаны дәрігер толық диагностикадан кейін айтады.")}</p>
          <div class="ab-cta"><a class="btn" href="https://wa.me/77003600180" target="_blank" rel="noopener">{T("Записаться в WhatsApp", "WhatsApp арқылы жазылу")}</a></div>
        </div>
        <figure><img src="/images/clinic-building.webp" alt="{T("Здание клиники AsiaKoz в Алматы", "AsiaKoz клиникасының Алматыдағы ғимараты")}" width="800" height="927" fetchpriority="high"></figure>
      </div>
      <div class="ab-stats">{stats_html}</div>

      <h2 class="section-title">{T("Как проходит лечение", "Ем қалай өтеді")}</h2>
      <ol class="ab-steps">{steps_html}</ol>

      <h2 class="section-title">{T("Филиалы", "Филиалдар")}</h2>
      <div class="ab-grid">{branches}</div>

      <h2 class="section-title">{T("Врачи", "Дәрігерлер")}</h2>
      <ul class="ab-docs">{docs}</ul>
      <p style="margin-top:14px"><a class="link" href="{pre}/doctors/">{T("Все врачи и их опыт →", "Барлық дәрігерлер және тәжірибесі →")}</a></p>

      <h2 class="section-title">{T("Как выглядит клиника", "Клиника іші")}</h2>
      <div class="ab-gal">{gallery}</div>

      <h2 class="section-title">{T("Что мы лечим", "Нені емдейміз")}</h2>
      <ul class="ab-treat">{treat_html}</ul>

      <h2 class="section-title">{T("Цены", "Бағалар")}</h2>
      <table class="ab-price"><tbody>{prices}</tbody></table>
      <p style="color:var(--text-muted);font-size:15px">{T("Точная стоимость операции — после диагностики. Полный прайс:", "Отаның нақты бағасы — диагностикадан кейін. Толық баға тізімі:")} <a class="link" href="{pre}/prices/">{T("цены", "бағалар")}</a>.</p>

      <h2 class="section-title">{T("Отзывы пациентов", "Пациенттер пікірлері")}</h2>
      <p>{T("Рейтинг в 2ГИС: Алматы — 4,9 (1 443 оценки), Актау — 4,8 (521), Шымкент — 4,9 (116). Видеоотзывы пациентов собраны на странице", "2ГИС рейтингі: Алматы — 4,9 (1 443 баға), Ақтау — 4,8 (521), Шымкент — 4,9 (116). Пациенттердің видеопікірлері мына бетте:")} <a class="link" href="{pre}/otzyvy-asiakoz-almaty/">{T("отзывы", "пікірлер")}</a>.</p>

      <h2 class="section-title" id="rekvizity">{T("Лицензия и реквизиты", "Лицензия және деректемелер")}</h2>
      <div class="ab-lic"><p style="margin:0">{T("ТОО «ASIA KOZ», БИН 231040028960. Государственная лицензия на медицинскую деятельность № 23027526 от 20.12.2023, приложение 002 от 12.01.2024: офтальмология. Выдана Департаментом Комитета медицинского и фармацевтического контроля МЗ РК по городу Алматы.",
               "«ASIA KOZ» ЖШС, БСН 231040028960. Медициналық қызметке арналған мемлекеттік лицензия № 23027526, 20.12.2023, 002 қосымша, 12.01.2024: офтальмология. ҚР ДСМ Медициналық және фармацевтикалық бақылау комитетінің Алматы қаласы бойынша департаменті берген.")}
        <a class="link" href="https://elicense.kz/" target="_blank" rel="noopener">eLicense</a></p></div>
      <p style="margin-top:24px"><a class="btn" href="https://wa.me/77003600180" target="_blank" rel="noopener">{T("Записаться в WhatsApp", "WhatsApp арқылы жазылу")}</a></p>
    </article>"""

    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "AboutPage", "@id": f"{SITE}{pre}/o-klinike/#webpage", "url": f"{SITE}{pre}/o-klinike/", "name": title,
             "description": desc, "inLanguage": "kk-KZ" if kk else "ru-KZ", "about": {"@id": f"{SITE}/#organization"}},
            {"@type": "MedicalOrganization", "@id": f"{SITE}/#organization", "name": "AsiaKoz", "alternateName": "Азиякөз",
             "legalName": "ТОО «ASIA KOZ»", "url": f"{SITE}/", "logo": f"{SITE}/images/logo.png", "medicalSpecialty": "Ophthalmology",
             "department": [
                 {"@type": "MedicalClinic", "name": f"AsiaKoz {b['ru']}", "telephone": b["tel"],
                  "address": {"@type": "PostalAddress", "streetAddress": b["addr"][0], "addressLocality": b["ru"], "addressCountry": "KZ"}}
                 for b in BRANCHES]},
        ],
    }
    page = news.shell(
        lang=lang, title=title, desc=desc, canonical=f"{SITE}{pre}/o-klinike/",
        ru_url=f"{SITE}/o-klinike/", kk_url=f"{SITE}/kk/o-klinike/",
        breadcrumb=f'<nav class="breadcrumb"><a href="{pre}/">{T("Главная", "Басты бет")}</a> / {h1}</nav>',
        body=body, lang_switch=news.lang_switch_block(lang, "/o-klinike/", "/kk/o-klinike/"),
        og_image=f"{SITE}/images/clinic-building.png",
        extra_head=CSS + f'\n  <script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>',
    )
    return page


def main() -> None:
    for lang, d in (("ru", ROOT / "o-klinike"), ("kk", ROOT / "kk" / "o-klinike")):
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(render(lang), encoding="utf-8")
    print("about page: /o-klinike/ x2")


if __name__ == "__main__":
    main()
