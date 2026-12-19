#!/usr/bin/env python3
"""AsiaKoz technical SEO builder: sitemap, llms, hreflang, KK hubs, schema shells."""

from __future__ import annotations

import hashlib
import html as html_lib
import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from site_nav import header_nav_html  # noqa: E402
SITE = "https://asiakoz.com"
TODAY = date.today().isoformat()
LASTMOD_CACHE = ROOT / "data" / "sitemap-lastmod.json"

SKIP_DIRS = {
    "asiakoz-homepage",
    "asiakoz-admin",
    "admin",
    ".git",
    "assets",
    "node_modules",
    "dist",
    "videos",
    "scripts",
    "data",
}

with (ROOT / "data" / "branches.json").open(encoding="utf-8") as f:
    BRANCHES_DATA = json.load(f)
BRANCHES = BRANCHES_DATA["branches"]
ORG = BRANCHES_DATA["organization"]

with (ROOT / "data" / "doctors.json").open(encoding="utf-8") as f:
    DOCTORS_DATA = json.load(f)
DOCTORS = DOCTORS_DATA["doctors"]

PAGE_META = {
    "home": {
        "ru": {
            "title": "AsiaKoz — турецкая глазная клиника в Алматы, Актау и Шымкенте",
            "description": (
                "Турецкие офтальмологи в Алматы, Актау и Шымкенте: проверка зрения, катаракта, "
                "лазерная коррекция (SMILE, LASIK, PRK), детский приём. Запись в WhatsApp."
            ),
            "h1": "AsiaKoz — офтальмологические клиники",
            "lead": "Алматы, Актау и Шымкент — работают.",
        },
        "kk": {
            "title": "AsiaKoz — Алматы, Ақтау және Шымкенттегі түрік көз клиникасы",
            "description": (
                "Алматы, Ақтау және Шымкенттегі түрік офтальмологтары: көру тексеру, катаракта, "
                "лазерлік түзету (SMILE, LASIK, PRK), балалар қабылдауы. WhatsApp арқылы жазылу."
            ),
            "h1": "AsiaKoz — офтальмологиялық клиникалар",
            "lead": "Алматы, Ақтау және Шымкент — жұмыс істейді.",
        },
    },
    "almaty": {
        "ru": {
            "title": "Глазная клиника в Алматы — турецкие офтальмологи | AsiaKoz",
            "description": (
                "Глазная клиника AsiaKoz в Алматы: проверка зрения у турецких офтальмологов (окулистов), "
                "лазерная коррекция SMILE, катаракта, детский приём. Райымбека, 176А."
            ),
            "h1": "AsiaKoz Алматы",
            "lead": "Офтальмологическая клиника. Лазерная коррекция, катаракта, диагностика.",
        },
        "kk": {
            "title": "Алматыдағы көз клиникасы — түрік офтальмологтары | AsiaKoz",
            "description": (
                "AsiaKoz Алматы көз клиникасы: түрік офтальмологтарында көру тексеру, "
                "SMILE лазерлік түзету, катаракта, балалар қабылдауы. Райымбек даңғылы, 176А."
            ),
            "h1": "AsiaKoz Алматы",
            "lead": "Офтальмологиялық клиника. Лазерлік түзету, катаракта, диагностика.",
        },
    },
    "aqtau": {
        "ru": {
            "title": "Офтальмолог (окулист) в Актау — глазная клиника AsiaKoz",
            "description": (
                "Офтальмолог и детский окулист в Актау: проверка зрения, катаракта, косоглазие, "
                "лазерная коррекция SMILE. Турецкие врачи. 7А микрорайон, 11/3."
            ),
            "h1": "AsiaKoz Актау",
            "lead": "Офтальмологическая клиника. Катаракта, сетчатка, детская офтальмология.",
        },
        "kk": {
            "title": "Ақтаудағы көз дәрігері (офтальмолог) — AsiaKoz клиникасы",
            "description": (
                "Ақтаудағы көз дәрігері және балалар офтальмологы: көру тексеру, катаракта, қылилық, "
                "SMILE лазерлік түзету. Түрік дәрігерлері. 7А шағынауданы, 11/3."
            ),
            "h1": "AsiaKoz Ақтау",
            "lead": "Офтальмологиялық клиника. Катаракта, тор қабық, балалар офтальмологиясы.",
        },
    },
    "shymkent": {
        "ru": {
            "title": "Офтальмолог (окулист) в Шымкенте — глазная клиника AsiaKoz",
            "description": (
                "Офтальмолог и детский окулист в Шымкенте: проверка зрения, катаракта, LASIK и PRK. "
                "Турецкие врачи. Ул. Байтурсынова, 86/7, мкр. Туран."
            ),
            "h1": "AsiaKoz Шымкент",
            "lead": "Офтальмологическая клиника. Диагностика, катаракта, хирургия.",
        },
        "kk": {
            "title": "Шымкенттегі көз дәрігері (офтальмолог) — AsiaKoz клиникасы",
            "description": (
                "Шымкенттегі көз дәрігері және балалар офтальмологы: көру тексеру, катаракта, LASIK және PRK. "
                "Түрік дәрігерлері. Байтұрсынов көшесі, 86/7, Тұран."
            ),
            "h1": "AsiaKoz Шымкент",
            "lead": "Офтальмологиялық клиника. Диагностика, катаракта, хирургия.",
        },
    },
    "laser": {
        "ru": {
            "title": "Лазерная коррекция зрения в Алматы — SMILE 650 000 ₸ | AsiaKoz",
            "description": (
                "Лазерная коррекция зрения в Алматы у турецких офтальмохирургов. "
                "Полная диагностика, лазерная коррекция ReLEx SMILE и запись в AsiaKoz."
            ),
            "h1": "Лазерная коррекция зрения в Алматы",
            "lead": "Диагностика и лазерная коррекция у опытных хирургов.",
        },
        "kk": {
            "title": "Алматыдағы лазерлік көру түзету — AsiaKoz",
            "description": (
                "Алматыдағы лазерлік көру түзету — түрік офтальмохирургтері. "
                "Толық диагностика, ReLEx SMILE лазерлік түзету және AsiaKoz-қа жазылу."
            ),
            "h1": "Алматыдағы лазерлік көру түзету",
            "lead": "Тәжірибелі хирургтерде диагностика және лазерлік түзету.",
        },
    },
    "doctors": {
        "ru": {
            "title": "Врачи-офтальмологи AsiaKoz — Алматы, Актау и Шымкент",
            "description": (
                "Офтальмологи и офтальмохирурги клиники AsiaKoz в Алматы, Актау и Шымкенте. "
                "Выберите врача и запишитесь через WhatsApp."
            ),
            "h1": "Врачи AsiaKoz",
            "lead": "Приём в Алматы, Актау и Шымкенте.",
        },
        "kk": {
            "title": "AsiaKoz дәрігер-офтальмологтары — Алматы, Ақтау және Шымкент",
            "description": (
                "AsiaKoz клиникасының офтальмологтары мен офтальмохирургтері Алматы, Ақтау және Шымкентте. "
                "Дәрігерді таңдап, WhatsApp арқылы жазылыңыз."
            ),
            "h1": "AsiaKoz дәрігерлері",
            "lead": "Қабылдау Алматы, Ақтау және Шымкентте.",
        },
    },
    "uslugi": {
        "ru": {
            "title": "Услуги офтальмологической клиники AsiaKoz",
            "description": (
                "Диагностика, лазерная коррекция, катаракта, глаукома, витрэктомия и другие услуги AsiaKoz."
            ),
            "h1": "Услуги AsiaKoz",
            "lead": "Основные направления диагностики и лечения зрения.",
        },
        "kk": {
            "title": "AsiaKoz офтальмологиялық клиникасының қызметтері",
            "description": (
                "Диагностика, лазерлік түзету, катаракта, глаукома, витрэктомия және AsiaKoz-тың басқа қызметтері."
            ),
            "h1": "AsiaKoz қызметтері",
            "lead": "Көру диагностикасы мен емдеудің негізгі бағыттары.",
        },
    },
}


def load_lastmod() -> dict:
    if LASTMOD_CACHE.exists():
        return json.loads(LASTMOD_CACHE.read_text(encoding="utf-8"))
    return {}


def save_lastmod(data: dict) -> None:
    LASTMOD_CACHE.parent.mkdir(parents=True, exist_ok=True)
    LASTMOD_CACHE.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def content_hash(text: str) -> str:
    # Ignore volatile build ids / asset hashes in lastmod fingerprint
    cleaned = re.sub(r'asiakoz-build" content="[^"]*"', "", text)
    cleaned = re.sub(r"/assets/[^\"'\s]+", "", cleaned)
    cleaned = re.sub(r"index-[A-Za-z0-9_-]+\.(js|css)", "", cleaned)
    return hashlib.sha1(cleaned.encode("utf-8")).hexdigest()[:16]


def lastmod_for(url: str, html: str, cache: dict) -> str:
    h = content_hash(html)
    prev = cache.get(url)
    if prev and prev.get("hash") == h:
        return prev["lastmod"]
    cache[url] = {"hash": h, "lastmod": TODAY}
    return TODAY


def is_redirect(html: str) -> bool:
    low = html.lower()
    return 'http-equiv="refresh"' in low or "location.replace" in low


def ensure_robots(html: str, value: str) -> str:
    if re.search(r'name=["\']robots["\']', html, re.I):
        return re.sub(
            r'(<meta\s+name=["\']robots["\']\s+content=["\'])[^"\']*(["\'])',
            rf"\1{value}\2",
            html,
            count=1,
            flags=re.I,
        )
    return re.sub(
        r"(<meta[^>]*charset=[^>]*>)",
        rf'\1\n  <meta name="robots" content="{value}" />',
        html,
        count=1,
        flags=re.I,
    )


def upsert_link(html: str, rel: str, href: str, hreflang: str | None = None) -> str:
    if hreflang:
        pattern = rf'<link[^>]+hreflang=["\']{re.escape(hreflang)}["\'][^>]*>'
        tag = f'<link rel="{rel}" hreflang="{hreflang}" href="{href}" />'
    else:
        pattern = rf'<link[^>]+rel=["\']{re.escape(rel)}["\'][^>]*>'
        tag = f'<link rel="{rel}" href="{href}" />'
    if re.search(pattern, html, re.I):
        return re.sub(pattern, tag, html, count=1, flags=re.I)
    return re.sub(r"(<link rel=[\"']canonical[\"'][^>]*>)", rf"\1\n    {tag}", html, count=1, flags=re.I)


def set_canonical(html: str, url: str) -> str:
    if re.search(r'rel=["\']canonical["\']', html, re.I):
        return re.sub(
            r'(rel=["\']canonical["\']\s+href=["\'])[^"\']*(["\'])',
            rf"\1{url}\2",
            html,
            count=1,
            flags=re.I,
        )
    return re.sub(
        r"(<title>[^<]*</title>)",
        rf'\1\n  <link rel="canonical" href="{url}" />',
        html,
        count=1,
        flags=re.I,
    )


def set_lang(html: str, lang: str) -> str:
    return re.sub(r'(<html[^>]*lang=["\'])[^"\']*(["\'])', rf"\1{lang}\2", html, count=1, flags=re.I)


def set_og_locale(html: str, locale: str) -> str:
    if re.search(r'property="og:locale"', html, re.I):
        html = re.sub(
            r'(property="og:locale" content=")[^"]*(")',
            rf"\1{locale}\2",
            html,
            count=1,
            flags=re.I,
        )
    else:
        html = re.sub(
            r"(</head>)",
            f'  <meta property="og:locale" content="{locale}" />\n  \\1',
            html,
            count=1,
            flags=re.I,
        )
    return html


def doctor_profile_meta(d: dict, lang: str) -> tuple[str, str]:
    cities_ru = {"almaty": "Алматы", "aqtau": "Актау", "shymkent": "Шымкент"}
    cities_kk = {"almaty": "Алматы", "aqtau": "Ақтау", "shymkent": "Шымкент"}
    if lang == "kk":
        title = f"{d['nameKz']} — офтальмолог-дәрігер | AsiaKoz"
        where = ", ".join(cities_kk.get(c, c) for c in d.get("cities", []))
        role = d['roleKz'][:1].lower() + d['roleKz'][1:]
        head = f"{d['nameKz']} — {role}, AsiaKoz ({where}). Бағыттары: "
        tail = ". WhatsApp арқылы жазылу."
        tags = d.get("tagsKz", [])
    else:
        title = f"{d['nameRu']} — врач офтальмолог | AsiaKoz"
        where = ", ".join(cities_ru.get(c, c) for c in d.get("cities", []))
        role = d['roleRu'][:1].lower() + d['roleRu'][1:]
        head = f"{d['nameRu']} — {role}, AsiaKoz ({where}). Направления: "
        tail = ". Запись в WhatsApp."
        tags = d.get("tagsRu", [])
    picked: list[str] = []
    for t in tags:
        if len(head + ", ".join(picked + [t]).lower() + tail) > 158:
            break
        picked.append(t)
    body = ", ".join(picked).lower() if picked else ""
    desc = (head + body + tail) if body else (head.rstrip(": ").rstrip(". Направления").rstrip(". Бағыттары") + tail)
    return title, desc


def replace_title_desc(html: str, title: str, description: str) -> str:
    html = re.sub(r"<title>[^<]*</title>", f"<title>{title}</title>", html, count=1)
    html = re.sub(
        r'(name="description"\s*\n?\s*content=")[^"]*(")',
        rf"\1{description}\2",
        html,
        count=1,
        flags=re.I | re.DOTALL,
    )
    html = re.sub(
        r'(property="og:title" content=")[^"]*(")',
        rf"\1{title}\2",
        html,
        count=1,
        flags=re.I,
    )
    html = re.sub(
        r'(property="og:description"\s*\n?\s*content=")[^"]*(")',
        rf"\1{description}\2",
        html,
        count=1,
        flags=re.I | re.DOTALL,
    )
    html = re.sub(
        r'(name="twitter:title" content=")[^"]*(")',
        rf"\1{title}\2",
        html,
        count=1,
        flags=re.I,
    )
    html = re.sub(
        r'(name="twitter:description"\s*\n?\s*content=")[^"]*(")',
        rf"\1{description}\2",
        html,
        count=1,
        flags=re.I | re.DOTALL,
    )
    return html


def hreflang_block(ru_url: str, kk_url: str) -> str:
    return "\n".join(
        [
            f'    <link rel="alternate" hreflang="ru-KZ" href="{ru_url}" />',
            f'    <link rel="alternate" hreflang="kk-KZ" href="{kk_url}" />',
            f'    <link rel="alternate" hreflang="x-default" href="{ru_url}" />',
        ]
    )


def inject_hreflang(html: str, ru_url: str, kk_url: str) -> str:
    # remove old alternate hreflang
    html = re.sub(r'\s*<link[^>]+hreflang=["\'][^"\']+["\'][^>]*>', "", html, flags=re.I)
    block = hreflang_block(ru_url, kk_url)
    if re.search(r'rel=["\']canonical["\']', html, re.I):
        return re.sub(
            r'(<link[^>]+rel=["\']canonical["\'][^>]*>)',
            rf"\1\n{block}",
            html,
            count=1,
            flags=re.I,
        )
    return re.sub(r"(</head>)", rf"{block}\n  \1", html, count=1, flags=re.I)


def branch_by_id(bid: str) -> dict:
    return next(b for b in BRANCHES if b["id"] == bid)


def branch_dir_name(branch_id: str) -> str:
    return "aktau" if branch_id == "aqtau" else branch_id



def schema_organization() -> dict:
    active = [b for b in BRANCHES if b["status"] == "active"]
    return {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Organization",
                "@id": f"{SITE}/#organization",
                "name": ORG["name"],
                "alternateName": ORG["alternateName"],
                "url": f"{SITE}/",
                "logo": ORG["logo"],
                "sameAs": ORG["sameAs"],
                "contactPoint": [
                    {
                        "@type": "ContactPoint",
                        "telephone": f"+{b['phoneRaw']}",
                        "contactType": "customer service",
                        "areaServed": b["cityRu"],
                        "availableLanguage": ["ru", "kk"],
                    }
                    for b in active
                ],
                "department": [
                    {"@id": f"{SITE}{b['pageHref']}#clinic"} for b in active
                ],
            },
            {
                "@type": "WebSite",
                "@id": f"{SITE}/#website",
                "url": f"{SITE}/",
                "name": ORG["name"],
                "publisher": {"@id": f"{SITE}/#organization"},
                "inLanguage": ["ru-KZ", "kk-KZ"],
            },
        ],
    }


def schema_clinic(branch: dict, lang: str) -> dict:
    name = branch["nameRu"] if lang == "ru" else branch["nameKz"]
    address = branch["addressRu"] if lang == "ru" else branch["addressKz"]
    url = f"{SITE}{branch['pageHref']}" if lang == "ru" else f"{SITE}{branch['kkHref']}"
    node: dict = {
        "@type": ["MedicalClinic", "LocalBusiness"],
        "@id": f"{SITE}{branch['pageHref']}#clinic",
        "name": name,
        "url": url,
        "telephone": f"+{branch['phoneRaw']}",
        "image": ORG["logo"],
        "parentOrganization": {"@id": f"{SITE}/#organization"},
        "address": {
            "@type": "PostalAddress",
            "streetAddress": address,
            "addressLocality": branch["cityRu"] if lang == "ru" else branch["cityKz"],
            "addressCountry": "KZ",
        },
        "medicalSpecialty": "https://schema.org/Ophthalmology",
        "sameAs": list(
            dict.fromkeys(
                [branch["instagram"]["url"]]
                + [
                    u
                    for u in [(branch.get("gis") or {}).get("searchUrl", "")]
                    if "/firm/" in u
                ]
                + branch.get("mapProfiles", [])
            )
        ),
    }
    if branch.get("geo"):
        node["geo"] = {
            "@type": "GeoCoordinates",
            "latitude": branch["geo"]["latitude"],
            "longitude": branch["geo"]["longitude"],
        }
    hours = branch.get("hoursRu") if lang == "ru" else branch.get("hoursKz")
    if hours:
        # Keep textual hours only — structured openingHoursSpecification needs confirmed split days
        node["openingHours"] = hours
    return {
        "@context": "https://schema.org",
        "@graph": [
            node,
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "AsiaKoz", "item": f"{SITE}/"},
                    {"@type": "ListItem", "position": 2, "name": name, "item": url},
                ],
            },
        ],
    }


def schema_shymkent(lang: str) -> dict:
    """Shymkent is an active branch now: same MedicalClinic schema as Almaty/Aktau."""
    return schema_clinic(branch_by_id("shymkent"), lang)


def _schema_shymkent_placeholder(lang: str) -> dict:
    b = branch_by_id("shymkent")
    name = b["nameRu"] if lang == "ru" else b["nameKz"]
    url = f"{SITE}{b['pageHref']}" if lang == "ru" else f"{SITE}{b['kkHref']}"
    return {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebPage",
                "@id": f"{url}#webpage",
                "name": name,
                "url": url,
                "description": b["statusTextRu"] if lang == "ru" else b["statusTextKz"],
                "isPartOf": {"@id": f"{SITE}/#website"},
                "about": {
                    "@type": "Place",
                    "name": name,
                    "address": {
                        "@type": "PostalAddress",
                        "streetAddress": b["addressRu"] if lang == "ru" else b["addressKz"],
                        "addressLocality": b["cityRu"],
                        "addressCountry": "KZ",
                    },
                },
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "AsiaKoz", "item": f"{SITE}/"},
                    {"@type": "ListItem", "position": 2, "name": name, "item": url},
                ],
            },
        ],
    }


def put_jsonld(html: str, data: dict) -> str:
    block = json.dumps(data, ensure_ascii=False, indent=2)
    indented = "\n".join(("      " + line if line else line) for line in block.splitlines())
    script = f'<script type="application/ld+json">\n{indented}\n    </script>'
    if re.search(r'<script type="application/ld\+json">', html, re.I):
        return re.sub(
            r'<script type="application/ld\+json">\s*[\s\S]*?</script>',
            script,
            html,
            count=1,
            flags=re.I,
        )
    return re.sub(r"(</head>)", rf"    {script}\n  \1", html, count=1, flags=re.I)


def crawlable_block(branch_id: str | None, lang: str, page_key: str) -> str:
    meta = PAGE_META[page_key][lang]
    lines = [
        f'<section class="seo-static" data-seo-static="1">',
        f"  <h1>{meta['h1']}</h1>",
        f"  <p>{meta['lead']}</p>",
    ]
    if branch_id:
        b = branch_by_id(branch_id)
        addr = b["addressRu"] if lang == "ru" else b["addressKz"]
        phone = b["phone"]
        wa = b["whatsapp"]
        status = b.get("statusTextRu" if lang == "ru" else "statusTextKz") if b["status"] != "active" else None
        if status:
            lines.append(f"  <p><strong>{status}</strong></p>")
        lines.append(f"  <p>{addr}</p>")
        lines.append(f'  <p><a href="tel:+{b["phoneRaw"]}">{phone}</a> · <a href="{wa}">WhatsApp</a></p>')
        if b.get("gis", {}).get("searchUrl"):
            map_label = "Карта" if lang == "ru" else "Карта"
            lines.append(f'  <p><a href="{b["gis"]["searchUrl"]}">{map_label}</a></p>')
        # doctors for city
        docs = [d for d in DOCTORS if branch_id in d.get("cities", [])]
        if docs:
            label = "Врачи" if lang == "ru" else "Дәрігерлер"
            lines.append(f"  <h2>{label}</h2><ul>")
            for d in docs:
                name = d["nameRu"] if lang == "ru" else d["nameKz"]
                href = d["href"] if lang == "ru" else d.get("kkHref", d["href"])
                lines.append(f'    <li><a href="{href}">{name}</a></li>')
            lines.append("  </ul>")
        elif b["status"] != "active":
            msg = (
                "Приём врачей откроется вместе с филиалом."
                if lang == "ru"
                else "Дәрігерлер қабылдауы филиал ашылғанда басталады."
            )
            lines.append(f"  <p>{msg}</p>")
    # nav
    if lang == "ru":
        lines.append(
            '  <p><a href="/almaty/">Алматы</a> · <a href="/aktau/">Актау</a> · '
            '<a href="/shymkent/">Шымкент</a> · <a href="/uslugi/">Услуги</a> · '
            '<a href="/doctors/">Врачи</a></p>'
        )
    else:
        lines.append(
            '  <p><a href="/kk/almaty/">Алматы</a> · <a href="/kk/aqtau/">Ақтау</a> · '
            '<a href="/kk/shymkent/">Шымкент</a> · <a href="/kk/uslugi/">Қызметтер</a> · '
            '<a href="/kk/doctors/">Дәрігерлер</a></p>'
        )
    lines.append("</section>")
    return "\n    ".join(lines)


def inject_seo_static(html: str, block: str) -> str:
    html = re.sub(
        r'\s*<noscript class="seo-static">[\s\S]*?</noscript>',
        "",
        html,
        flags=re.I,
    )
    html = re.sub(
        r'\s*<section class="seo-static"[^>]*>[\s\S]*?</section>',
        "",
        html,
        flags=re.I,
    )
    html = re.sub(r"\s*<noscript>\s*</noscript>", "", html, flags=re.I)
    # Prefer visible crawlable section before #root for non-JS crawlers that skip noscript quirks
    if 'id="root"' in html:
        return html.replace(
            '<div id="root"></div>',
            f'<div id="root"></div>\n    <noscript>\n    {block}\n    </noscript>',
        )
    if "<body" in html.lower():
        return re.sub(r"(<body[^>]*>)", rf"\1\n    {block}", html, count=1, flags=re.I)
    return html + block


def patch_spa_shell(path: Path, page_key: str, lang: str, branch_id: str | None, ru_url: str, kk_url: str) -> None:
    html = path.read_text(encoding="utf-8")
    meta = PAGE_META[page_key][lang]
    canonical = ru_url if lang == "ru" else kk_url
    html = set_lang(html, "ru" if lang == "ru" else "kk")
    html = ensure_robots(html, "index, follow, max-image-preview:large")
    html = replace_title_desc(html, meta["title"], meta["description"])
    html = set_canonical(html, canonical)
    html = inject_hreflang(html, ru_url, kk_url)
    html = re.sub(
        r'(property="og:url" content=")[^"]*(")',
        rf"\1{canonical}\2",
        html,
        count=1,
        flags=re.I,
    )
    if lang == "ru":
        html = set_og_locale(html, "ru_KZ")
        html = re.sub(r'\s*<meta property="og:locale:alternate"[^>]*>', "", html, flags=re.I)
    if page_key == "home":
        html = put_jsonld(html, schema_organization())
    elif page_key == "shymkent":
        html = put_jsonld(html, schema_shymkent(lang))
    elif branch_id in ("almaty", "aqtau"):
        html = put_jsonld(html, schema_clinic(branch_by_id(branch_id), lang))
    html = inject_seo_static(html, crawlable_block(branch_id, lang, page_key))
    path.write_text(html, encoding="utf-8")


def write_kk_spa_shell(ru_path: Path, kk_path: Path, page_key: str, branch_id: str | None, ru_url: str, kk_url: str) -> None:
    """Copy RU SPA shell under /kk/… so Kazakh URLs load the same React app (assets stay absolute)."""
    if not ru_path.exists():
        print(f"skip kk spa (missing ru): {ru_path}")
        return
    html = ru_path.read_text(encoding="utf-8")
    if 'id="root"' not in html:
        # Fallback only if RU page is not an SPA
        write_kk_hub_from_ru(ru_path, kk_path, page_key, branch_id, ru_url, kk_url)
        return

    meta = PAGE_META[page_key]["kk"]
    html = set_lang(html, "kk")
    html = ensure_robots(html, "index, follow, max-image-preview:large")
    html = replace_title_desc(html, meta["title"], meta["description"])
    html = set_canonical(html, kk_url)
    html = inject_hreflang(html, ru_url, kk_url)
    html = re.sub(
        r'(property="og:url" content=")[^"]*(")',
        rf"\1{kk_url}\2",
        html,
        count=1,
        flags=re.I,
    )
    html = re.sub(
        r'(property="og:locale" content=")[^"]*(")',
        r"\1kk_KZ\2",
        html,
        count=1,
        flags=re.I,
    )
    if page_key == "home":
        html = put_jsonld(html, schema_organization())
    elif page_key == "shymkent":
        html = put_jsonld(html, schema_shymkent("kk"))
    elif branch_id in ("almaty", "aqtau"):
        html = put_jsonld(html, schema_clinic(branch_by_id(branch_id), "kk"))
    html = inject_seo_static(html, crawlable_block(branch_id, "kk", page_key))

    # The RU shell carries a Russian prerender snapshot; never copy it under /kk/.
    # Keep the Kazakh snapshot made by prerender.mjs, or ship an empty root until it runs
    # (found 30.11.2026: /kk/ pages showed Russian HTML to Google and Yandex).
    pr = re.compile(r'<div id="root"><!--prerender:start-->.*?<!--prerender:end--></div>', re.S)
    old = kk_path.read_text(encoding="utf-8") if kk_path.exists() else ""
    m = pr.search(old)
    keep = m.group(0) if m and len(re.findall(r"[әғқңөұүі]", m.group(0))) > 150 else '<div id="root"></div>'
    html = pr.sub(lambda _: keep, html)

    kk_path.parent.mkdir(parents=True, exist_ok=True)
    kk_path.write_text(html, encoding="utf-8")
    print(f"kk spa: {kk_path.relative_to(ROOT)}")

    # Mirror doctor SPA shells so /kk/{branch}/doctor/{id}/ keeps language
    doctors_dir = ru_path.parent / "doctor"
    if doctors_dir.is_dir():
        for doc in doctors_dir.iterdir():
            src = doc / "index.html"
            if not src.is_file():
                continue
            dest = kk_path.parent / "doctor" / doc.name / "index.html"
            dest.parent.mkdir(parents=True, exist_ok=True)
            # Doctor shells stay noindex via noindex_doctor_spa_shells(); copy SPA shell as-is for UX
            dhtml = src.read_text(encoding="utf-8")
            if 'id="root"' in dhtml:
                dest.write_text(dhtml, encoding="utf-8")


def write_kk_hub_from_ru(ru_path: Path, kk_path: Path, page_key: str, branch_id: str | None, ru_url: str, kk_url: str) -> None:
    """Legacy thin KK hub — only used if RU page is not an SPA."""
    kk_path.parent.mkdir(parents=True, exist_ok=True)
    meta = PAGE_META[page_key]["kk"]
    b = branch_by_id(branch_id) if branch_id else None
    schema = None
    if page_key == "home":
        schema = schema_organization()
    elif page_key == "shymkent":
        schema = schema_shymkent("kk")
    elif branch_id in ("almaty", "aqtau"):
        schema = schema_clinic(branch_by_id(branch_id), "kk")

    schema_html = ""
    if schema:
        block = json.dumps(schema, ensure_ascii=False, indent=2)
        schema_html = f'<script type="application/ld+json">\n{block}\n  </script>'

    wa = b["whatsapp"] if b else "https://wa.me/77003600180"
    cta = "Алдын ала жазылу" if branch_id == "shymkent" else "WhatsApp арқылы жазылу"

    html = f"""<!DOCTYPE html>
<html lang="kk">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <meta name="robots" content="index, follow, max-image-preview:large" />
  <meta name="theme-color" content="#00A9C1" />
  <title>{meta['title']}</title>
  <meta name="description" content="{meta['description']}" />
  <link rel="canonical" href="{kk_url}" />
{hreflang_block(ru_url, kk_url)}
  <meta property="og:site_name" content="AsiaKoz" />
  <meta property="og:type" content="website" />
  <meta property="og:locale" content="kk_KZ" />
  <meta property="og:title" content="{meta['title']}" />
  <meta property="og:description" content="{meta['description']}" />
  <meta property="og:url" content="{kk_url}" />
  <meta property="og:image" content="{SITE}/images/logo.png" />
  <meta name="twitter:card" content="summary" />
  <link rel="icon" href="/favicon.ico" />
  <link rel="stylesheet" href="/css/style.css?v=20261208a" />
  {schema_html}
</head>
<body>
  <div class="container">
    <header class="site-header">
      <a href="/kk/" class="logo" title="AsiaKoz"><img src="/images/logo-asiakoz.png" alt="AsiaKoz" class="logo-img" /></a>
{header_nav_html("kk")}
      <div class="header-right">
        <a href="{ru_url}" hreflang="ru" class="btn btn-outline">RU</a>
      </div>
    </header>
    <nav class="breadcrumb"><a href="/kk/">Басты бет</a> / {meta['h1']}</nav>
    <section class="spa-hero">
      <div class="spa-eyebrow">AsiaKoz</div>
      {crawlable_block(branch_id, "kk", page_key)}
    </section>
    <p><a class="btn" href="{wa}" target="_blank" rel="noopener">{cta}</a></p>
    <p><a href="{ru_url}">Орысша нұсқа / RU</a></p>
  </div>
  <script src="/js/compliance.js?v=15"></script>
</body>
</html>
"""
    kk_path.write_text(html, encoding="utf-8")
    print(f"kk hub: {kk_path.relative_to(ROOT)}")


def fix_redirect_stubs() -> None:
    for path in ROOT.rglob("*.html"):
        if any(p in SKIP_DIRS for p in path.parts):
            continue
        html = path.read_text(encoding="utf-8")
        if not is_redirect(html):
            continue
        new_html = ensure_robots(html, "noindex, follow")
        if new_html != html:
            path.write_text(new_html, encoding="utf-8")


def write_aktau_alias() -> None:
    """Soft fallback if server redirects are unavailable.
    /aqtau/ -> /aktau/ and /kk/aktau/ -> /kk/aqtau/
    """
    ru = ROOT / "aqtau" / "index.html"
    ru.parent.mkdir(parents=True, exist_ok=True)
    ru.write_text(
        """<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8" />
  <meta name="robots" content="noindex, follow" />
  <link rel="canonical" href="https://asiakoz.com/aktau/" />
  <meta http-equiv="refresh" content="0; url=/aktau/" />
  <title>Перенаправление — AsiaKoz Актау</title>
  <script>location.replace("/aktau/");</script>
</head>
<body>
  <p><a href="/aktau/">AsiaKoz Актау</a></p>
</body>
</html>
""",
        encoding="utf-8",
    )

    kk = ROOT / "kk" / "aktau" / "index.html"
    kk.parent.mkdir(parents=True, exist_ok=True)
    kk.write_text(
        """<!DOCTYPE html>
<html lang="kk">
<head>
  <meta charset="UTF-8" />
  <meta name="robots" content="noindex, follow" />
  <link rel="canonical" href="https://asiakoz.com/kk/aqtau/" />
  <meta http-equiv="refresh" content="0; url=/kk/aqtau/" />
  <title>Басқа бетке өту — AsiaKoz Ақтау</title>
  <script>location.replace("/kk/aqtau/");</script>
</head>
<body>
  <p><a href="/kk/aqtau/">AsiaKoz Ақтау</a></p>
</body>
</html>
""",
        encoding="utf-8",
    )


def write_llms() -> None:
    active = [b for b in BRANCHES if b["status"] == "active"]
    shy = branch_by_id("shymkent")
    lines = [
        "# AsiaKoz",
        "",
        "> Официальный сайт офтальмологической сети AsiaKoz (Азиякөз) в Казахстане.",
        "",
        f"Сайт: {SITE}/",
        f"Sitemap: {SITE}/sitemap.xml",
        f"HTML sitemap: {SITE}/sitemap",
        f"Цены: {SITE}/prices/",
        f"Подробная справка для ИИ-ассистентов (цены, врачи, филиалы): {SITE}/ai/clinic-knowledge.md",
        f"Политика конфиденциальности: {SITE}/politika-konfidentsialnosti/",
        "",
        "## Статус филиалов",
        "",
        "- Алматы — работает",
        "- Актау — работает",
        "- Шымкент — работает",
        "",
        "## Филиалы",
        "",
    ]
    for b in active:
        lines.append(f"- {b['nameRu']}: {b['addressRu']}, тел. {b['phone']}, WhatsApp {b['whatsapp']}")
        lines.append(f"  - RU: {SITE}{b['pageHref']}")
        lines.append(f"  - KK: {SITE}{b['kkHref']}")
    lines.extend(
        [
            "",
            "## Лазерная коррекция зрения",
            "",
            "- Алматы и Актау: ReLEx SMILE.",
            "- Шымкент: LASIK и PRK (SMILE в Шымкенте не делают).",
            f"- Алматы (SMILE): {SITE}/laser/ · KK: {SITE}/kk/laser/",
            f"- Актау (SMILE): {SITE}/lazer-aktau/ · KK: {SITE}/kk/lazer-aktau/",
            f"- Шымкент (LASIK, PRK): {SITE}/lazer-shymkent/ · KK: {SITE}/kk/lazer-shymkent/",
            "- Цены за оба глаза: SMILE 650 000 ₸ (Алматы 1–25 декабря 2026 — 600 000 ₸), LASIK от 300 000 ₸, PRK от 200 000 ₸.",
            f"- Сравнение SMILE, LASIK и PRK: {SITE}/smile-lasik-prk/",
            "",
            "## Услуги",
            "",
            f"- {SITE}/uslugi/",
            f"- {SITE}/kk/uslugi/",
            f"- {SITE}/laser/",
            f"- {SITE}/lazer-shymkent/",
            f"- {SITE}/katarakta-almaty/",
            f"- {SITE}/glaukoma-almaty/",
            f"- {SITE}/vitrektomiya-almaty/",
            f"- {SITE}/kosoglazie/",
            f"- {SITE}/kosoglazie-aktau/",
            "",
            "## Врачи",
            "",
            f"- {SITE}/doctors/",
            f"- {SITE}/kk/doctors/",
        ]
    )
    for d in DOCTORS:
        cities = ", ".join(d["cities"])
        kk_href = d.get("kkHref") or f"/kk/{d['slug']}/"
        lines.append(f"- {d['nameRu']} ({cities}): {SITE}{d['href']}")
        lines.append(f"  - KK: {SITE}{kk_href}")
    lines.extend(["", "## Статьи (проверены врачом AsiaKoz)", "", f"- Все статьи: {SITE}/stati/"])
    for art in sorted((ROOT / "stati").glob("*/index.html")):
        ahtml = art.read_text(encoding="utf-8")
        if is_redirect(ahtml) or "noindex" in ahtml.lower():
            continue
        at = re.search(r"<title>([^<]*)</title>", ahtml)
        ad = re.search(r'name="description"\s+content="([^"]*)"', ahtml)
        if not at:
            continue
        title_txt = html_lib.unescape(at.group(1)).replace(" | AsiaKoz", "").strip()
        desc_txt = html_lib.unescape(ad.group(1)).strip() if ad else ""
        line = f"- [{title_txt}]({SITE}/stati/{art.parent.name}/)"
        lines.append(f"{line}: {desc_txt}" if desc_txt else line)
    lines.extend(
        [
            "",
            "## Контакты",
            "",
        ]
    )
    for b in active:
        lines.append(f"- {b['cityRu']}: {b['phone']} / {b['whatsapp']}")
        if b.get("mapProfiles"):
            lines.append(f"  - Карты и справочники: {' · '.join(b['mapProfiles'])}")
    lines.append(f"- Instagram: {ORG['sameAs'][0]}")
    lines.append("- Актау Instagram: https://www.instagram.com/asiakoz.aqtau/")
    lines.append(f"- Шымкент Instagram: {shy['instagram']['url']}")
    (ROOT / "llms.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def trim_long_titles() -> None:
    """Google cuts titles past ~65 chars; drop " | AsiaKoz" from long ones."""
    for path in ROOT.rglob("index.html"):
        if any(p in SKIP_DIRS for p in path.parts):
            continue
        html = path.read_text(encoding="utf-8")
        m = re.search(r"<title>([^<]*)</title>", html)
        if not m:
            continue
        title = m.group(1)
        if len(title) <= 65 or not title.endswith(" | AsiaKoz"):
            continue
        short = title[: -len(" | AsiaKoz")]
        new_html = html.replace(f'"{title}"', f'"{short}"').replace(
            f"<title>{title}</title>", f"<title>{short}</title>"
        )
        if new_html != html:
            path.write_text(new_html, encoding="utf-8")


def ensure_basic_schema() -> None:
    """Every indexable page gets at least WebPage JSON-LD (name, url, language, publisher)."""
    for path in ROOT.rglob("index.html"):
        if any(p in SKIP_DIRS for p in path.parts):
            continue
        html = path.read_text(encoding="utf-8")
        if "application/ld+json" in html or is_redirect(html) or "noindex" in html.lower():
            continue
        canon = re.search(r'rel="canonical"\s+href="([^"]+)"', html)
        title = re.search(r"<title>([^<]*)</title>", html)
        if not canon or not title:
            continue
        desc = re.search(r'name="description"\s+content="([^"]*)"', html)
        lang = "kk-KZ" if '<html lang="kk"' in html else "ru-KZ"
        node = {
            "@context": "https://schema.org",
            "@type": "WebPage",
            "@id": canon.group(1) + "#webpage",
            "url": canon.group(1),
            "name": html_lib.unescape(title.group(1)),
            "inLanguage": lang,
            "isPartOf": {"@id": f"{SITE}/#website"},
            "publisher": {"@id": f"{SITE}/#organization"},
        }
        if desc:
            node["description"] = html_lib.unescape(desc.group(1))
        block = f'  <script type="application/ld+json">{json.dumps(node, ensure_ascii=False)}</script>\n</head>'
        path.write_text(html.replace("</head>", block, 1), encoding="utf-8")


def collect_urls(lastmod_cache: dict) -> list[tuple[str, str, float]]:
    urls: list[tuple[str, str, float]] = []

    def add(url: str, path: Path | None, priority: float):
        html = path.read_text(encoding="utf-8") if path and path.exists() else url
        if path and path.exists():
            if is_redirect(html) or "noindex" in html.lower():
                return
        lm = lastmod_for(url, html if isinstance(html, str) else "", lastmod_cache)
        urls.append((url, lm, priority))

    add(f"{SITE}/", ROOT / "index.html", 1.0)
    add(f"{SITE}/kk/", ROOT / "kk" / "index.html", 0.95)

    for b in BRANCHES:
        add(f"{SITE}{b['pageHref']}", ROOT / branch_dir_name(b["id"]) / "index.html", 0.95)
        add(f"{SITE}{b['kkHref']}", ROOT / "kk" / b["id"] / "index.html", 0.9)

    for key in ("doctors", "uslugi"):
        add(f"{SITE}/{key}/", ROOT / key / "index.html", 0.9)
        add(f"{SITE}/kk/{key}/", ROOT / "kk" / key / "index.html", 0.85)

    for d in DOCTORS:
        ru_url = f"{SITE}/{d['slug']}/"
        kk_href = d.get("kkHref") or f"/kk/{d['slug']}/"
        kk_url = f"{SITE}{kk_href}"
        add(ru_url, ROOT / d["slug"] / "index.html", 0.85)
        kk_path = ROOT / kk_href.strip("/") / "index.html"
        if kk_path.exists():
            add(kk_url, kk_path, 0.8)

    # Static medical landings (RU)
    for path in sorted(ROOT.rglob("index.html")):
        if any(p in SKIP_DIRS for p in path.parts):
            continue
        rel = path.parent.relative_to(ROOT)
        if str(rel) == ".":
            continue
        rel_s = str(rel).replace("\\", "/")
        if rel_s.startswith("kk/"):
            continue
        if rel_s in {b["id"] for b in BRANCHES} or rel_s in {"doctors", "uslugi", "aktau", "aqtau", "laser"}:
            continue
        if any(rel_s.startswith(f"{b['id']}/") for b in BRANCHES) or rel_s.startswith("laser/"):
            continue
        html = path.read_text(encoding="utf-8")
        if is_redirect(html) or "noindex" in html.lower():
            continue
        add(f"{SITE}/{rel_s}/", path, 0.8)

    # KK static mirrors
    kk_root = ROOT / "kk"
    if kk_root.is_dir():
        for path in sorted(kk_root.rglob("index.html")):
            if any(p in SKIP_DIRS for p in path.parts):
                continue
            rel = path.parent.relative_to(ROOT)
            rel_s = str(rel).replace("\\", "/")
            if rel_s == "kk":
                continue
            if not rel_s.startswith("kk/"):
                continue
            html = path.read_text(encoding="utf-8")
            if is_redirect(html) or "noindex" in html.lower():
                continue
            if any(rel_s.startswith(f"kk/{b['id']}/doctor/") for b in BRANCHES):
                continue
            if rel_s.startswith("kk/aktau/doctor/"):
                continue
            if rel_s.startswith("kk/laser/doctor/") or rel_s.startswith("kk/almaty/doctor/"):
                continue
            add(f"{SITE}/{rel_s}/", path, 0.75)

    # laser promo
    add(f"{SITE}/laser/", ROOT / "laser" / "index.html", 0.9)
    add(f"{SITE}/kk/laser/", ROOT / "kk" / "laser" / "index.html", 0.85)

    # dedupe
    seen = set()
    out = []
    for u, lm, p in urls:
        if u in seen:
            continue
        seen.add(u)
        out.append((u, lm, p))
    return out


def write_sitemap(entries: list[tuple[str, str, float]]) -> None:
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for url, lm, pri in entries:
        freq = "weekly" if pri >= 0.9 else "monthly"
        lines.extend(
            [
                "  <url>",
                f"    <loc>{url}</loc>",
                f"    <lastmod>{lm}</lastmod>",
                f"    <changefreq>{freq}</changefreq>",
                f"    <priority>{pri:.2f}</priority>",
                "  </url>",
            ]
        )
    lines.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"sitemap: {len(entries)} urls")


def write_html_sitemap(entries: list[tuple[str, str, float]]) -> None:
    """Crawlable HTML sitemap for users and Google discovery."""
    groups: dict[str, list[str]] = {
        "Главные": [],
        "Филиалы": [],
        "Врачи": [],
        "Услуги и диагнозы": [],
        "Новости": [],
        "Қазақша (KK)": [],
    }
    for url, _lm, _pri in entries:
        path = url.replace(SITE, "") or "/"
        if path.startswith("/kk/"):
            groups["Қазақша (KK)"].append(url)
        elif path in ("/", "/uslugi/", "/doctors/", "/laser/", "/sitemap.html"):
            groups["Главные"].append(url)
        elif path in ("/almaty/", "/aktau/", "/aqtau/", "/shymkent/"):
            groups["Филиалы"].append(url)
        elif "/doctor-" in path or path == "/doctors/":
            groups["Врачи"].append(url)
        elif "/news" in path:
            groups["Новости"].append(url)
        else:
            groups["Услуги и диагнозы"].append(url)

    sections = []
    for title, urls in groups.items():
        if not urls:
            continue
        items = "\n".join(
            f'        <li><a href="{u}">{u.replace(SITE, "") or "/"}</a></li>'
            for u in sorted(set(urls))
        )
        sections.append(f"      <h2>{title}</h2>\n      <ul>\n{items}\n      </ul>")

    html = f"""<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8" />
  <meta name="robots" content="index, follow" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Карта сайта AsiaKoz — все страницы</title>
  <meta name="description" content="Полный список страниц сайта AsiaKoz для поиска: филиалы, врачи, услуги, диагнозы, новости. RU и KK." />
  <link rel="canonical" href="{SITE}/sitemap" />
  <link rel="stylesheet" href="/css/style.css?v=20261208a" />
</head>
<body>
  <div class="container">
    <header class="site-header">
      <a href="/" class="logo" title="AsiaKoz"><img src="/images/logo-asiakoz.png" alt="AsiaKoz" class="logo-img" /></a>
      <a href="https://wa.me/77003600180" class="btn btn-header" target="_blank" rel="noopener">Записаться</a>
    </header>
    <nav class="breadcrumb"><a href="/">Главная</a> / Карта сайта</nav>
    <section class="section">
      <h1 class="section-title">Карта сайта AsiaKoz</h1>
      <p class="section-subtitle">Все индексируемые страницы сайта. XML: <a class="link" href="/sitemap.xml">sitemap.xml</a></p>
{chr(10).join(sections)}
    </section>
  </div>
  <script src="/js/conversion.js?v=3"></script>
  <script src="/js/compliance.js?v=15"></script>
</body>
</html>
"""
    (ROOT / "sitemap.html").write_text(html, encoding="utf-8")
    print(f"html sitemap: {len(entries)} urls")


def patch_static_hreflang_hubs() -> None:
    pairs = [
        ("doctors", ROOT / "doctors" / "index.html", ROOT / "kk" / "doctors" / "index.html"),
        ("uslugi", ROOT / "uslugi" / "index.html", ROOT / "kk" / "uslugi" / "index.html"),
    ]
    for key, ru_path, kk_path in pairs:
        if not ru_path.exists():
            continue
        ru_url = f"{SITE}/{key}/"
        kk_url = f"{SITE}/kk/{key}/"
        html = ru_path.read_text(encoding="utf-8")
        meta = PAGE_META[key]["ru"]
        html = set_lang(html, "ru")
        html = ensure_robots(html, "index, follow, max-image-preview:large")
        html = replace_title_desc(html, meta["title"], meta["description"])
        html = set_canonical(html, ru_url)
        html = inject_hreflang(html, ru_url, kk_url)
        # Remove legacy lone KZ link (lang switch lives in .lang-switch / SPA header)
        html = re.sub(
            r'\s*<a class="hreflang-switch"[^>]*>KZ</a>',
            "",
            html,
            flags=re.I,
        )
        ru_path.write_text(html, encoding="utf-8")
        # Full KK catalog pages are written by scripts/write-kk-catalogs.py (not thin hubs)


def write_kk_catalogs() -> None:
    import subprocess
    import sys

    script = ROOT / "scripts" / "write-kk-catalogs.py"
    if script.exists():
        subprocess.check_call([sys.executable, str(script)], cwd=str(ROOT))



def patch_doctor_profile_pages() -> None:
    """Ensure canonical indexable doctor pages with ProfilePage + Person/IndividualPhysician schema."""
    city_names = {
        "almaty": "Алматы",
        "aqtau": "Актау",
        "shymkent": "Шымкент",
    }
    service_map = {
        "orel-talip": ["https://asiakoz.com/vitrektomiya-almaty/", "https://asiakoz.com/kosoglazie/"],
        "mehmet-esat-teker": ["https://asiakoz.com/laser/", "https://asiakoz.com/katarakta-almaty/", "https://asiakoz.com/lazer-shymkent/"],
        "aliya": ["https://asiakoz.com/laser/", "https://asiakoz.com/katarakta-almaty/"],
        "musay": ["https://asiakoz.com/diagnostika-almaty/", "https://asiakoz.com/uslugi/"],
        "ali-keskin": ["https://asiakoz.com/kosoglazie-aktau/", "https://asiakoz.com/katarakta-aktau/", "https://asiakoz.com/vitrektomiya-aktau/"],
        "erol-joshkun": ["https://asiakoz.com/kosoglazie-aktau/", "https://asiakoz.com/katarakta-aktau/", "https://asiakoz.com/glaukoma-aktau/"],
        "nazgul-sagyndykova": ["https://asiakoz.com/diagnostika-aktau/", "https://asiakoz.com/deti-aktau/"],
        "kadyr-kyrboga": ["https://asiakoz.com/diagnostika-shymkent/", "https://asiakoz.com/katarakta-shymkent/", "https://asiakoz.com/lazer-shymkent/"],
    }
    for d in DOCTORS:
        path = ROOT / d["slug"] / "index.html"
        if not path.exists():
            continue
        html = path.read_text(encoding="utf-8")
        ru_url = f"{SITE}/{d['slug']}/"
        kk_href = d.get("kkHref") or f"/kk/{d['slug']}/"
        kk_url = f"{SITE}{kk_href}"
        title, desc = doctor_profile_meta(d, "ru")
        html = set_lang(html, "ru")
        html = ensure_robots(html, "index, follow, max-image-preview:large")
        html = replace_title_desc(html, title, desc)
        html = set_canonical(html, ru_url)
        html = inject_hreflang(html, ru_url, kk_url)
        html = set_og_locale(html, "ru_KZ")

        city = next((c for c in d.get("cities", []) if c in city_names), "almaty")
        city_name = city_names.get(city, "Алматы")
        schema = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "ProfilePage",
                    "@id": f"{ru_url}#profile",
                    "url": ru_url,
                    "name": d["nameRu"],
                    "inLanguage": "ru-KZ",
                    "mainEntity": {"@id": f"{ru_url}#person"},
                    "about": service_map.get(d["id"], ["https://asiakoz.com/uslugi/"]),
                    "isPartOf": {"@id": f"{SITE}/#website"},
                },
                {
                    "@type": ["Person", "IndividualPhysician"],
                    "@id": f"{ru_url}#person",
                    "name": d["nameRu"],
                    "jobTitle": d["roleRu"],
                    "description": desc,
                    "image": f"{SITE}{d['image'] if d['image'].startswith('/') else '/' + d['image']}",
                    "url": ru_url,
                    "medicalSpecialty": "https://schema.org/Ophthalmology",
                    "hasOccupation": {
                        "@type": "Occupation",
                        "name": "Офтальмолог",
                        "occupationalCategory": "2212 Medical doctors",
                    },
                    "worksFor": [
                        {"@id": f"{SITE}/{c if c != 'aqtau' else 'aktau'}/#clinic"}
                        for c in d.get("cities", [city])
                    ],
                    "affiliation": {"@id": f"{SITE}/#organization"},
                    "knowsAbout": list(dict.fromkeys(d.get("knowsAbout", []) + d.get("tagsRu", []))),
                    "knowsLanguage": ["tr", "ru"] if d.get("fromTurkey") else ["ru", "kk"],
                },
                {
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "AsiaKoz", "item": f"{SITE}/"},
                        {"@type": "ListItem", "position": 2, "name": "Врачи", "item": f"{SITE}/doctors/"},
                        {"@type": "ListItem", "position": 3, "name": d["nameRu"], "item": ru_url},
                    ],
                },
            ],
        }
        html = put_jsonld(html, schema)
        legacy = {
            "mehmet-esat-teker": "/images/doctors/mehmet-esat-teker.png",
            "orel-talip": "/images/doctors/orel-talip.png",
            "aliya": "/images/doctors/aliya.png",
            "musay": "/images/doctors/musay.png",
            "ali-keskin": "/images/doctors/ali-keskin.png",
            "erol-joshkun": "/images/doctors/erol-joshkun.png",
            "nazgul-sagyndykova": "/images/doctors/nazgul-sagyndykova.png",
            "kadyr-kyrboga": "/images/doctors/kadyr-kyrboga.png",
        }.get(d["id"], d["image"])
        rel_img = ".." + legacy if legacy.startswith("/images/") else d["image"]
        html = re.sub(
            r'(<div class="doctor-photo-wrap"><img src=")[^"]+(" alt=")[^"]*(")',
            rf'\1{rel_img}\2{d["nameRu"]}\3',
            html,
            count=1,
        )
        html = re.sub(r"<h1>[^<]+</h1>", f'<h1>{d["nameRu"]}</h1>', html, count=1)
        path.write_text(html, encoding="utf-8")


DOCTOR_SPA_CANONICAL = {
    "almaty/doctor/aliya": "https://asiakoz.com/doctor-aliya/",
    "almaty/doctor/mehmet-esat-teker": "https://asiakoz.com/doctor-mehmet-esat-teker/",
    "almaty/doctor/orel-talip": "https://asiakoz.com/doctor-orel/",
    "laser/doctor/mehmet-esat-teker": "https://asiakoz.com/doctor-mehmet-esat-teker/",
    "laser/doctor/orel-talip": "https://asiakoz.com/doctor-orel/",
    "aktau/doctor/ali-keskin": "https://asiakoz.com/doctor-ali-keskin/",
    "aktau/doctor/erol-joshkun": "https://asiakoz.com/doctor-erol/",
    "aktau/doctor/nazgul-sagyndykova": "https://asiakoz.com/doctor-nazgul/",
    "shymkent/doctor/kadyr-kyrboga": "https://asiakoz.com/doctor-kadyr-kyrboga/",
}

def sync_kk_doctor_static_pages() -> None:
    """Mirror indexable doctor profile pages under /kk/{slug}/."""
    for d in DOCTORS:
        ru_path = ROOT / d["slug"] / "index.html"
        if not ru_path.exists():
            continue
        kk_href = d.get("kkHref") or f"/kk/{d['slug']}/"
        kk_path = ROOT / kk_href.strip("/") / "index.html"
        if kk_path.exists() and "<!-- kk-handcrafted -->" in kk_path.read_text(encoding="utf-8"):
            print(f"kk doctor static (skip handcrafted): {kk_href}")
            continue
        kk_path.parent.mkdir(parents=True, exist_ok=True)
        html = ru_path.read_text(encoding="utf-8")
        html = set_lang(html, "kk")
        kk_url = f"{SITE}{kk_href}"
        ru_url = f"{SITE}/{d['slug']}/"
        title, desc = doctor_profile_meta(d, "kk")
        html = replace_title_desc(html, title, desc)
        html = set_canonical(html, kk_url)
        html = inject_hreflang(html, ru_url, kk_url)
        html = set_og_locale(html, "kk_KZ")
        html = re.sub(r"<h1>[^<]+</h1>", f"<h1>{d['nameKz']}</h1>", html, count=1)
        html = re.sub(
            r'(<div class="doctor-role">)[^<]+(</div>)',
            rf"\1{d['roleKz']}\2",
            html,
            count=1,
        )
        kk_path.write_text(html, encoding="utf-8")
        print(f"kk doctor static: {kk_href}")

def ensure_doctor_spa_shells() -> None:
    """Create missing SPA shells (and KK mirrors) from branch index.html."""
    for rel in DOCTOR_SPA_CANONICAL:
        parts = rel.split("/")
        city = parts[0]
        doc_id = parts[-1]
        src = ROOT / city / "index.html"
        if not src.exists():
            continue
        shell = src.read_text(encoding="utf-8")
        dest = ROOT / rel / "index.html"
        if not dest.exists():
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(shell, encoding="utf-8")
            print(f"doctor spa created: /{rel}/")
        if city == "aktau":
            kk_rel = f"kk/aqtau/{'/'.join(parts[1:])}"
        elif city == "laser":
            kk_rel = f"kk/{rel}"
        else:
            kk_rel = f"kk/{rel}"
        kk_dest = ROOT / kk_rel / "index.html"
        if not kk_dest.exists():
            kk_dest.parent.mkdir(parents=True, exist_ok=True)
            kk_dest.write_text(shell, encoding="utf-8")
            print(f"doctor spa created: /{kk_rel}/")

def noindex_doctor_spa_shells() -> None:
    items = list(DOCTOR_SPA_CANONICAL.items())
    for rel, canonical in list(DOCTOR_SPA_CANONICAL.items()):
        parts = rel.split("/")
        city = parts[0]
        rest = "/".join(parts[1:])
        if city == "aktau":
            items.append((f"aqtau/{rest}", canonical))  # old RU path, still served
            items.append((f"kk/aqtau/{rest}", canonical))
            items.append((f"kk/aktau/{rest}", canonical))
        elif city in ("almaty", "shymkent", "laser"):
            items.append((f"kk/{city}/{rest}", canonical))

    for rel, canonical in items:
        path = ROOT / rel / "index.html"
        if not path.exists():
            continue
        html = path.read_text(encoding="utf-8")
        html = ensure_robots(html, "noindex, follow")
        is_kk_shell = rel.startswith("kk/")
        target = canonical
        if is_kk_shell:
            parsed = canonical.replace(SITE, "").rstrip("/")
            target = f"{SITE}/kk{parsed}/"
            html = set_lang(html, "kk")
            ru_url = canonical
            kk_url = target
            html = inject_hreflang(html, ru_url, kk_url)
        html = set_canonical(html, target)
        # Title and description of the real doctor page, not of the branch shell
        # (found 30.11.2026: /aqtau/doctor/ali-keskin/ was titled «AsiaKoz Шымкент»).
        doc_page = ROOT / target.replace(SITE, "").strip("/") / "index.html"
        if doc_page.exists():
            dp = doc_page.read_text(encoding="utf-8")
            mt = re.search(r"<title>(.*?)</title>", dp, re.S)
            md = re.search(r'name="description"\s+content="([^"]*)"', dp)
            if mt:
                html = re.sub(r"<title>.*?</title>", lambda _: f"<title>{mt.group(1).strip()}</title>", html, count=1, flags=re.S)
            if md:
                if re.search(r'name="description"', html):
                    html = re.sub(r'(name="description"\s+content=")[^"]*', lambda x: x.group(1) + md.group(1), html, count=1)
                else:
                    html = html.replace("</title>", f'</title>\n  <meta name="description" content="{md.group(1)}" />', 1)
        html = re.sub(
            r'(property="og:url" content=")[^"]*(")',
            rf"\1{target}\2",
            html,
            count=1,
            flags=re.I,
        )
        path.write_text(html, encoding="utf-8")
        print(f"doctor spa noindex: /{rel}/ → {target}")


def apply_url_merges() -> None:
    """Thin micro-pages → hub soft redirects + short uslugi catalog."""
    import subprocess
    import sys

    script = ROOT / "scripts" / "apply-url-merges.py"
    if script.exists():
        subprocess.check_call([sys.executable, str(script)], cwd=str(ROOT))


def restyle_static_pages() -> None:
    import subprocess
    import sys

    script = ROOT / "scripts" / "restyle-static-pages.py"
    if script.exists():
        subprocess.check_call([sys.executable, str(script)], cwd=str(ROOT))


def normalize_og_locale() -> None:
    """Ensure og:locale matches html lang on static pages."""
    skip = {"asiakoz-homepage", "asiakoz-admin", ".git", "node_modules"}
    for path in ROOT.rglob("index.html"):
        if any(part in skip for part in path.parts):
            continue
        html = path.read_text(encoding="utf-8")
        if 'property="og:locale"' not in html:
            continue
        lang_match = re.search(r'<html[^>]*lang=["\']([^"\']+)["\']', html, re.I)
        lang = (lang_match.group(1) if lang_match else "ru").lower()
        target = "kk_KZ" if lang.startswith("kk") else "ru_KZ"
        new = set_og_locale(html, target)
        if new != html:
            path.write_text(new, encoding="utf-8")
            print(f"og:locale: {path.relative_to(ROOT)} → {target}")


def fix_branch_spa_hreflang() -> None:
    """Vite SPA shells may ship stale kk/aktau alternates — enforce branches.json."""
    for bid in ("almaty", "aqtau", "shymkent", "laser"):
        if bid == "laser":
            ru_url = f"{SITE}/laser/"
            kk_url = f"{SITE}/kk/laser/"
            path = ROOT / "laser" / "index.html"
        else:
            b = branch_by_id(bid)
            ru_url = f"{SITE}{b['pageHref']}"
            kk_url = f"{SITE}{b['kkHref']}"
            path = ROOT / branch_dir_name(bid) / "index.html"
        if not path.exists():
            continue
        html = path.read_text(encoding="utf-8")
        if 'id="root"' not in html:
            continue
        html = inject_hreflang(html, ru_url, kk_url)
        if bid != "laser":
            html = set_og_locale(html, "ru_KZ")
        path.write_text(html, encoding="utf-8")
        print(f"branch hreflang: {path.relative_to(ROOT)}")


def noindex_legacy_root_html() -> None:
    """Legacy root *.html stubs should not compete with clean URLs."""
    skip = {
        "index.html",
        "sitemap.html",
        "google9c0f5b4f3ae36021.html",
        "yandex_badee5fc204b49c5.html",
    }
    for path in ROOT.glob("*.html"):
        if path.name in skip:
            continue
        html = path.read_text(encoding="utf-8")
        if "noindex" in html.lower():
            continue
        html = ensure_robots(html, "noindex, follow")
        path.write_text(html, encoding="utf-8")
        print(f"legacy noindex: {path.name}")


def inject_conversion_js() -> None:
    """Add conversion.js before compliance.js on static pages missing UTM capture."""
    tag = '<script src="/js/conversion.js?v=3"></script>'
    n = 0
    for path in ROOT.rglob("index.html"):
        if any(p in SKIP_DIRS for p in path.parts):
            continue
        html = path.read_text(encoding="utf-8")
        if 'id="root"' in html or "conversion.js" in html or "compliance.js" not in html:
            continue
        if is_redirect(html):
            continue
        new_html = html.replace(
            '<script src="/js/compliance.js?v=15"></script>',
            f"{tag}\n  <script src=\"/js/compliance.js?v=15\"></script>",
            1,
        )
        if new_html != html:
            path.write_text(new_html, encoding="utf-8")
            n += 1
    print(f"conversion.js injected on {n} pages")


def generate_city_diagnosis_pages() -> None:
    import subprocess
    import sys

    script = ROOT / "scripts" / "generate-city-diagnosis-pages.py"
    if script.exists():
        subprocess.check_call([sys.executable, str(script)], cwd=str(ROOT))


def main() -> None:
    print("=== AsiaKoz SEO build ===")
    lastmod_cache = load_lastmod()
    apply_url_merges()
    import subprocess
    import sys

    sync_script = ROOT / "scripts" / "sync-doctors.py"
    if sync_script.exists():
        subprocess.check_call([sys.executable, str(sync_script)], cwd=str(ROOT))
    generate_city_diagnosis_pages()
    fix_redirect_stubs()
    write_aktau_alias()
    ensure_doctor_spa_shells()
    noindex_doctor_spa_shells()
    patch_doctor_profile_pages()

    mirror_script = ROOT / "scripts" / "sync-kk-static-mirrors.py"
    if mirror_script.exists():
        subprocess.check_call([sys.executable, str(mirror_script)], cwd=str(ROOT))

    news_script = ROOT / "scripts" / "render-news-pages.py"
    if news_script.exists():
        subprocess.check_call([sys.executable, str(news_script)], cwd=str(ROOT))
    compare_script = ROOT / "scripts" / "render-laser-compare.py"
    if compare_script.exists():
        subprocess.check_call([sys.executable, str(compare_script)], cwd=str(ROOT))
    for extra in ("render-prices-page.py",):
        extra_script = ROOT / "scripts" / extra
        if extra_script.exists():
            subprocess.check_call([sys.executable, str(extra_script)], cwd=str(ROOT))

    kk_doctor_script = ROOT / "scripts" / "render-doctor-kk-pages.py"
    if kk_doctor_script.exists():
        subprocess.check_call([sys.executable, str(kk_doctor_script)], cwd=str(ROOT))

    # RU SPA shells
    patch_spa_shell(ROOT / "index.html", "home", "ru", None, f"{SITE}/", f"{SITE}/kk/")
    for bid in ("almaty", "aqtau", "shymkent"):
        b = branch_by_id(bid)
        patch_spa_shell(
            ROOT / branch_dir_name(bid) / "index.html",
            bid,
            "ru",
            bid,
            f"{SITE}{b['pageHref']}",
            f"{SITE}{b['kkHref']}",
        )
    patch_spa_shell(
        ROOT / "laser" / "index.html",
        "laser",
        "ru",
        "almaty",
        f"{SITE}/laser/",
        f"{SITE}/kk/laser/",
    )

    # KK SPA shells (same React app as RU, Kazakh URL + lang detection)
    write_kk_spa_shell(ROOT / "index.html", ROOT / "kk" / "index.html", "home", None, f"{SITE}/", f"{SITE}/kk/")
    for bid in ("almaty", "aqtau", "shymkent"):
        b = branch_by_id(bid)
        write_kk_spa_shell(
            ROOT / branch_dir_name(bid) / "index.html",
            ROOT / "kk" / bid / "index.html",
            bid,
            bid,
            f"{SITE}{b['pageHref']}",
            f"{SITE}{b['kkHref']}",
        )
    write_kk_spa_shell(
        ROOT / "laser" / "index.html",
        ROOT / "kk" / "laser" / "index.html",
        "laser",
        "almaty",
        f"{SITE}/laser/",
        f"{SITE}/kk/laser/",
    )

    # Doctor SPA shells under /kk/… created above — apply noindex after copy
    noindex_doctor_spa_shells()

    patch_static_hreflang_hubs()
    write_kk_catalogs()
    import subprocess
    import sys

    mirror_script = ROOT / "scripts" / "sync-kk-static-mirrors.py"
    if mirror_script.exists():
        subprocess.check_call([sys.executable, str(mirror_script)], cwd=str(ROOT))

    lang_script = ROOT / "scripts" / "lang_switch.py"
    if lang_script.exists():
        import importlib.util

        spec = importlib.util.spec_from_file_location("lang_switch", lang_script)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.patch_all_lang_switches()

    restyle_static_pages()
    normalize_og_locale()
    noindex_legacy_root_html()
    fix_branch_spa_hreflang()
    inject_conversion_js()
    subprocess.check_call([sys.executable, str(ROOT / "scripts" / "add-almaty-license.py")], cwd=str(ROOT))
    subprocess.check_call([sys.executable, str(ROOT / "scripts" / "install-favicons.py")], cwd=str(ROOT))
    # Diagnosis-specific retina pages must follow generic generators and styling.
    from retina_diagnoses import build as build_retina_diagnoses
    build_retina_diagnoses()
    from cataract_diagnoses import build as build_cataract_diagnoses
    build_cataract_diagnoses()
    subprocess.check_call([sys.executable, str(ROOT / "scripts" / "install-lead-forms.py")], cwd=str(ROOT))
    extras_script = ROOT / "scripts" / "render-doctor-extras.py"
    if extras_script.exists():
        subprocess.check_call([sys.executable, str(extras_script)], cwd=str(ROOT))
    catalog_script = ROOT / "scripts" / "render-catalog-extras.py"
    if catalog_script.exists():
        subprocess.check_call([sys.executable, str(catalog_script)], cwd=str(ROOT))
    videos_script = ROOT / "scripts" / "render-review-videos.py"
    if videos_script.exists():
        subprocess.check_call([sys.executable, str(videos_script)], cwd=str(ROOT))
    articles_script = ROOT / "scripts" / "render-articles.py"
    if articles_script.exists():
        subprocess.check_call([sys.executable, str(articles_script)], cwd=str(ROOT))
    topic_faq_script = ROOT / "scripts" / "render-topic-faq.py"
    if topic_faq_script.exists():
        subprocess.check_call([sys.executable, str(topic_faq_script)], cwd=str(ROOT))
    about_script = ROOT / "scripts" / "render-about.py"
    if about_script.exists():
        subprocess.check_call([sys.executable, str(about_script)], cwd=str(ROOT))
    contacts_script = ROOT / "scripts" / "render-contacts.py"
    if contacts_script.exists():
        subprocess.check_call([sys.executable, str(contacts_script)], cwd=str(ROOT))
    labels_script = ROOT / "scripts" / "render-table-labels.py"
    if labels_script.exists():
        subprocess.check_call([sys.executable, str(labels_script)], cwd=str(ROOT))
    sizes_script = ROOT / "scripts" / "render-img-sizes.py"
    if sizes_script.exists():
        subprocess.check_call([sys.executable, str(sizes_script)], cwd=str(ROOT))
    page404_script = ROOT / "scripts" / "render-404.py"
    if page404_script.exists():
        subprocess.check_call([sys.executable, str(page404_script)], cwd=str(ROOT))
    polish_script = ROOT / "scripts" / "render-polish.py"
    if polish_script.exists():
        subprocess.check_call([sys.executable, str(polish_script)], cwd=str(ROOT))
    links_script = ROOT / "scripts" / "render-footer-links.py"
    if links_script.exists():
        subprocess.check_call([sys.executable, str(links_script)], cwd=str(ROOT))
    overrides_script = ROOT / "scripts" / "render-seo-overrides.py"
    if overrides_script.exists():
        subprocess.check_call([sys.executable, str(overrides_script)], cwd=str(ROOT))
    faq_aeo_script = ROOT / "scripts" / "render-faq-aeo.py"
    if faq_aeo_script.exists():
        subprocess.check_call([sys.executable, str(faq_aeo_script)], cwd=str(ROOT))
    trim_long_titles()
    ensure_basic_schema()
    write_llms()
    entries = collect_urls(lastmod_cache)
    # Always include HTML sitemap itself
    entries.append((f"{SITE}/sitemap", TODAY, 0.7))
    # dedupe again after append
    seen = set()
    deduped = []
    for u, lm, p in entries:
        if u in seen:
            continue
        seen.add(u)
        deduped.append((u, lm, p))
    entries = deduped
    write_sitemap(entries)
    write_html_sitemap(entries)
    save_lastmod(lastmod_cache)
    print("done")


if __name__ == "__main__":
    main()
