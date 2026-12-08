#!/usr/bin/env python3
"""Static checks that run in CI (and locally): python3 tools/check_links.py

- every root-relative href/src points to a file that exists
- every graph page carries the injected navigation + canonical + OG image
- every page has a title, meta description and <html lang>

Exit code 1 lists every problem found.
"""
from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
GRAPHS = ["flujo", "entidades", "bipartito", "jerarquico", "similitud"]
problems: list[str] = []


def check_refs(page: pathlib.Path) -> None:
    html = page.read_text(encoding="utf-8")
    for m in re.finditer(r'(?:href|src)="(/[^"#?]*)"', html):
        ref = m.group(1)
        if ref.startswith("//"):
            continue
        rel = ref.strip("/")
        target = ROOT / ("index.html" if rel == "" else rel)
        # Cloudflare Pages serves /grafos/entidades for grafos/entidades.html
        if not target.exists() and not (ROOT / f"{rel}.html").exists():
            problems.append(f"{page.relative_to(ROOT)}: broken reference {ref}")


def check_basics(page: pathlib.Path) -> None:
    html = page.read_text(encoding="utf-8")
    name = page.relative_to(ROOT)
    if "<title>" not in html:
        problems.append(f"{name}: missing <title>")
    if 'name="description"' not in html:
        problems.append(f"{name}: missing meta description")
    if not re.search(r"<html[^>]+lang=", html):
        problems.append(f"{name}: missing <html lang>")


def check_graphs() -> None:
    for slug in GRAPHS:
        page = ROOT / "grafos" / f"{slug}.html"
        if not page.exists():
            problems.append(f"grafos/{slug}.html: missing (run ./sync.sh)")
            continue
        html = page.read_text(encoding="utf-8")
        for needle, label in (
            ('id="re-home"', "navigation pill"),
            (f'rel="canonical" href="https://radarempresarial.co/grafos/{slug}"', "canonical"),
            (f'assets/og/{slug}.jpg', "og:image"),
        ):
            if needle not in html:
                problems.append(f"grafos/{slug}.html: missing {label} (run ./sync.sh)")
        if not (ROOT / "assets" / "previews" / f"{slug}.webp").exists():
            problems.append(f"assets/previews/{slug}.webp: missing (run ./sync.sh)")
        if not (ROOT / "assets" / "og" / f"{slug}.jpg").exists():
            problems.append(f"assets/og/{slug}.jpg: missing (run ./sync.sh)")


def main() -> int:
    pages = sorted(ROOT.glob("*.html")) + sorted((ROOT / "grafos").glob("*.html"))
    for page in pages:
        check_refs(page)
        check_basics(page)
    check_graphs()

    if problems:
        print(f"✗ {len(problems)} problem(s):")
        for p in problems:
            print("  -", p)
        return 1

    print(f"✓ {len(pages)} pages, {len(GRAPHS)} graphs, all references and metadata OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
