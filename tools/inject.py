#!/usr/bin/env python3
"""Inject the site's navigation, canonical URL and social metadata into a graph page.

Idempotent: the injected blocks are delimited by markers and replaced on every run,
so re-running sync.sh never stacks duplicates and never touches the original files
(they are copied first).

Usage: python3 tools/inject.py grafos/flujo.html
"""
from __future__ import annotations

import pathlib
import re
import sys

SITE = "https://radarempresarial.co"

META: dict[str, dict[str, str]] = {
    "flujo": {
        "title": "Flujo de ingresos · Radar Empresarial",
        "desc": (
            "Cómo se reparte el ingreso 2024 de las 1.000 empresas colombianas entre "
            "8 regiones, 22 departamentos y 6 macrosectores."
        ),
    },
    "entidades": {
        "title": "Empresa / entidad · Radar Empresarial",
        "desc": (
            "Las 1.000 empresas conectadas a sus entidades: departamento, clase CIIU, "
            "macrosector y grupo NIIF. 159 entidades y 4.000 aristas."
        ),
    },
    "bipartito": {
        "title": "Bipartito · Radar Empresarial",
        "desc": (
            "Empresas y atributos en un solo grafo: macrosector, región, departamento, "
            "ciudad, supervisor y grupo NIIF. 1.122 nodos y 6.000 aristas."
        ),
    },
    "jerarquico": {
        "title": "Jerárquico · Radar Empresarial",
        "desc": (
            "Jerarquía completa: Colombia → macrosector → región → departamento → "
            "ciudad → empresa. 1.269 nodos en 6 niveles."
        ),
    },
    "similitud": {
        "title": "Similitud · Radar Empresarial",
        "desc": (
            "Afinidad entre empresas por división CIIU, departamento, ciudad y tamaño. "
            "3.417 aristas y 34 componentes."
        ),
    },
}

HEAD = """<!-- re:head:begin -->
<meta name="description" content="{desc}">
<meta name="author" content="Daniel Amaya">
<meta name="theme-color" content="#0f1117">
<link rel="canonical" href="{url}">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Radar Empresarial">
<meta property="og:locale" content="es_CO">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{site}/assets/og/{slug}.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{site}/assets/og/{slug}.jpg">
<style id="re-nav-css">
#re-home{{position:fixed;left:14px;bottom:14px;z-index:60;display:inline-flex;align-items:center;
gap:7px;padding:7px 13px;border-radius:999px;background:rgba(24,27,38,.94);border:1px solid #2b3040;
color:#c9d2e5;font:600 12px/1.1 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
text-decoration:none;backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);box-shadow:0 6px 18px rgba(0,0,0,.35)}}
#re-home:hover{{border-color:#4361ee;color:#fff;background:rgba(27,32,48,.98)}}
#re-home:focus-visible{{outline:2px solid #4361ee;outline-offset:2px}}
#re-home svg{{width:13px;height:13px;flex:none;opacity:.85}}
@media (max-width:520px){{#re-home{{bottom:10px;left:10px;padding:6px 10px;font-size:11px}}}}
</style>
<!-- re:head:end -->
"""

PILL = """<!-- re:body:begin -->
<a id="re-home" href="/" title="Volver al inicio · Back to start">
<svg viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M10 3 5 8l5 5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>
Inicio
</a>
<!-- re:body:end -->
"""

HEAD_RE = re.compile(r"<!-- re:head:begin -->.*?<!-- re:head:end -->\n?", re.S)
BODY_RE = re.compile(r"<!-- re:body:begin -->.*?<!-- re:body:end -->\n?", re.S)


def inject(path: pathlib.Path) -> str:
    slug = path.stem
    meta = META[slug]
    html = path.read_text(encoding="utf-8")

    html = HEAD_RE.sub("", html)
    html = BODY_RE.sub("", html)

    head = HEAD.format(
        desc=meta["desc"],
        title=meta["title"],
        url=f"{SITE}/grafos/{slug}.html",
        site=SITE,
        slug=slug,
    )
    head = head.replace("<!-- re:head:end -->\n", "<!-- re:head:end -->\n")

    if "</head>" not in html:
        raise SystemExit(f"{path}: no </head> found")
    html = html.replace("</head>", head + "</head>", 1)

    idx = html.rfind("</body>")
    if idx == -1:
        raise SystemExit(f"{path}: no </body> found")
    html = html[:idx] + PILL + html[idx:]

    path.write_text(html, encoding="utf-8")
    return slug


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    for arg in argv:
        p = pathlib.Path(arg)
        if not p.exists():
            raise SystemExit(f"missing: {p}")
        print(f"injected  {inject(p)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
