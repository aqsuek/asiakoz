#!/usr/bin/env python3
"""Give each cell of .iol-table a data-label with its column header.

Why: on phones css/style.css turns these comparison tables into stacked cards and shows
the header above each value (::before { content: attr(data-label) }). Before 30.11.2026
the 4-column tables were cut off on the right on a 375px screen. Runs from build-seo.py.
"""
from __future__ import annotations

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TABLE = re.compile(r'(<table class="iol-table">)(.*?)(</table>)', re.S)


def label_table(m: re.Match) -> str:
    inner = m.group(2)
    head = re.search(r"<thead>(.*?)</thead>", inner, re.S)
    if not head:
        return m.group(0)
    names = [html.unescape(re.sub(r"<[^>]+>", "", h)).strip() for h in re.findall(r"<th[^>]*>(.*?)</th>", head.group(1), re.S)]

    def row(r: re.Match) -> str:
        i = 0

        def cell(c: re.Match) -> str:
            nonlocal i
            tag, attrs = c.group(1), re.sub(r'\s*data-label="[^"]*"', "", c.group(2))
            label = names[i] if i < len(names) else ""
            i += 1
            return f'<{tag}{attrs} data-label="{html.escape(label, quote=True)}">'

        return re.sub(r"<(td|th)(\b[^>]*)>", cell, r.group(0))

    body = re.sub(r"<tbody>.*?</tbody>", lambda b: re.sub(r"<tr\b[^>]*>.*?</tr>", row, b.group(0), flags=re.S), inner, flags=re.S)
    return m.group(1) + body + m.group(3)


def main() -> None:
    n = 0
    for f in ROOT.glob("**/index.html"):
        if any(p in f.parts for p in ("node_modules", "asiakoz-homepage", ".git")):
            continue
        t = f.read_text(encoding="utf-8")
        if 'class="iol-table"' not in t:
            continue
        new = TABLE.sub(label_table, t)
        if new != t:
            f.write_text(new, encoding="utf-8")
            n += 1
    print(f"table labels: {n} pages")


if __name__ == "__main__":
    main()
