# -*- coding: utf-8 -*-
"""Standard static-page footer (same markup/CSS classes as the other static pages)."""

CITIES = {
    "almaty": ("Алматы", "Алматы", "+77778880180", "+7 777 888 01 80", "77003600180"),
    "aqtau": ("Актау", "Ақтау", "+77758630180", "+7 775 863 01 80", "77758630180"),
    "shymkent": ("Шымкент", "Шымкент", "+77080750180", "+7 708 075 01 80", "77080750180"),
}


def std_footer(lang: str, cities=("almaty",)) -> str:
    kk = lang == "kk"
    p = "/kk" if kk else ""
    nav = [
        ("o-klinike", "Клиника туралы", "О клинике"), ("uslugi", "Қызметтер", "Услуги"),
        ("doctors", "Дәрігерлер", "Врачи"), ("otzyvy-asiakoz-almaty", "Пікірлер", "Отзывы"),
        ("news", "Жаңалықтар", "Новости"), ("kontakty", "Байланыс", "Контакты"),
        ("prices", "Бағалар", "Цены"), ("smile-lasik-prk", "SMILE, LASIK әлде PRK", "SMILE, LASIK или PRK"),
    ]
    links = "".join(f'<a href="{p}/{slug}/">{k if kk else r}</a>' for slug, k, r in nav)
    links += '<a href="/sitemap.html">' + ("Сайт картасы" if kk else "Карта сайта") + "</a>"
    names = ", ".join(CITIES[c][1 if kk else 0] for c in cities)
    contacts = "".join(
        f'<p>{CITIES[c][1 if kk else 0]}: <a href="tel:{CITIES[c][2]}" class="link">{CITIES[c][3]}</a> · '
        f'<a href="https://wa.me/{CITIES[c][4]}" class="link" target="_blank" rel="noopener">WhatsApp</a></p>'
        for c in cities
    )
    lic = ("ЖШС «ASIA KOZ» · БСН 231040028960 · Лицензия 23027526, 20.12.2023" if kk
           else "ТОО «ASIA KOZ» · БИН 231040028960 · Лицензия 23027526 от 20.12.2023")
    return (
        '<footer class="site-footer"><div class="footer-inner"><div class="footer-col"><div class="footer-logo">'
        '<img width="229" height="40" src="/images/logo-asiakoz-h80.webp" alt="AsiaKoz" class="logo-img" style="height:36px;"></div>'
        f'<p class="footer-desc">AsiaKoz · {names}</p></div>'
        '<div class="footer-col"><div class="footer-title">Навигация</div>' + links + "</div>"
        '<div class="footer-col"><div class="footer-title">' + ("Байланыс" if kk else "Контакты") + "</div>" + contacts
        + f'<p>{lic} · <a class="link" href="/glaznaya-klinika-almaty/#rekvizity">' + ("Реквизиттер" if kk else "Реквизиты") + "</a></p></div></div>"
        '<div class="footer-bottom"><p class="footer-disclaimer">'
        + ("Қарсы көрсеткіштер бар. Маман кеңесі қажет. Сайттағы ақпарат оферта емес." if kk
           else "Имеются противопоказания. Необходима консультация специалиста. Информация на сайте не является публичной офертой.")
        + '</p><p class="footer-copy">© AsiaKoz</p></div></footer>'
    )
