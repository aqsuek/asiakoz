# -*- coding: utf-8 -*-
"""Shared photo doctor cards for static diagnosis pages (data/doctors.json)."""
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CITY = {
    "almaty": ("Алматы", "Алматы"),
    "aqtau": ("Актау", "Ақтау"),
    "shymkent": ("Шымкент", "Шымкент"),
}

CSS = (
    "<style>.dxd{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,340px),1fr));gap:14px;margin-top:14px}"
    ".dxd a.dxd-card{display:flex;gap:14px;align-items:stretch;background:#fff;border:1px solid #d7ece8;border-radius:16px;"
    "overflow:hidden;text-decoration:none;color:inherit;transition:box-shadow .2s,border-color .2s}"
    ".dxd a.dxd-card:hover{border-color:#0f9c8a;box-shadow:0 8px 22px rgba(15,156,138,.14)}"
    ".dxd-ph{flex:0 0 140px;background:#dff3ef}"
    ".dxd-ph img{width:140px;height:100%;min-height:186px;object-fit:cover;object-position:50% 12%;display:block}"
    ".dxd-b{padding:16px 16px 16px 0;display:flex;flex-direction:column;gap:4px;min-width:0}"
    ".dxd-b strong{font-size:16px;line-height:1.25;color:#10302c}"
    ".dxd-r{font-size:13px;color:#4b6460;line-height:1.35}"
    ".dxd-c{font-size:11px;font-weight:700;letter-spacing:.04em;text-transform:uppercase;color:#0f9c8a}"
    ".dxd-t{display:flex;flex-wrap:wrap;gap:4px;margin-top:2px}"
    ".dxd-t span{font-size:11.5px;background:#eef8f6;color:#24524c;border-radius:999px;padding:2px 8px}"
    ".dxd-l{margin-top:auto;font-size:13px;font-weight:600;color:#0f9c8a}</style>"
)


def _load() -> dict:
    data = json.loads((ROOT / "data" / "doctors.json").read_text(encoding="utf-8"))
    if isinstance(data, dict):
        data = data.get("doctors", data)
    return {d["slug"]: d for d in data}


def cards(slugs, lang: str, city: str = "almaty", tags: int = 3) -> str:
    """Return CSS + grid of photo cards for the given doctor slugs."""
    kk = lang == "kk"
    docs = _load()
    out = []
    for slug in slugs:
        d = docs[slug]
        name = d["nameKz"] if kk else d["nameRu"]
        role = d["roleKz"] if kk else d["roleRu"]
        href = d.get("kkHref") if kk else d.get("href")
        img = d["image"].replace(".png", ".webp")
        t = (d["tagsKz"] if kk else d["tagsRu"])[:tags]
        city_label = CITY[city][1 if kk else 0]
        out.append(
            f'<a class="dxd-card" href="{href}"><div class="dxd-ph"><img src="{img}" alt="{escape(name)}" '
            f'width="140" height="186" loading="lazy"></div><div class="dxd-b"><span class="dxd-c">AsiaKoz · {city_label}</span>'
            f'<strong>{escape(name)}</strong><span class="dxd-r">{escape(role)}</span>'
            f'<div class="dxd-t">{"".join(f"<span>{escape(x)}</span>" for x in t)}</div>'
            f'<span class="dxd-l">{"Дәрігер туралы →" if kk else "Профиль врача →"}</span></div></a>'
        )
    return CSS + '<div class="dxd">' + "".join(out) + "</div>"
