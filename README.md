# Radar Empresarial

Sitio público de las cinco visualizaciones interactivas de las **1.000 empresas
colombianas con estados financieros 2024**: flujo de ingresos, empresa/entidad,
bipartito, jerárquico y similitud.

**Producción:** https://radarempresarial.co
**Hosting:** Cloudflare Pages (estático, sin build)
**Idiomas:** hub en español e inglés; las visualizaciones están en español
porque sus etiquetas provienen directamente de los datos.

---

## Estructura

```
.
├── index.html            hub bilingüe (ES/EN), tarjetas, composición, glosario, fuente
├── 404.html              página de error con marca
├── grafos/               GENERADO — las 5 páginas interactivas
├── assets/
│   ├── previews/         GENERADO — tarjetas 1400×875 (WebP)
│   ├── og/               GENERADO — imágenes sociales 1200×630 (JPEG)
│   └── favicon.svg
├── tools/inject.py       inyecta nav «Inicio», canonical y Open Graph
├── sync.sh               reimporta datos del pipeline
├── _headers              caché y cabeceras de seguridad (Cloudflare Pages)
├── _redirects            enlaces cortos: /flujo, /entidades, …
├── robots.txt  sitemap.xml
└── LICENSE  CONTENT-LICENSE.md
```

`grafos/` y `assets/previews|og/` son **artefactos generados**: no se editan a
mano. Los originales viven en el vault de Obsidian
(`Obsidian-Vaults/Colombia/Empresas/graphs/output`) y se copian con `sync.sh`.

## Desarrollo local

```bash
python3 -m http.server 8000     # → http://localhost:8000
```

No hay dependencias de Node ni proceso de build. Todo es HTML/CSS/JS estático.

## Actualizar los datos

```bash
./sync.sh                       # usa la ruta del vault por defecto
OUT=/ruta/al/output ./sync.sh   # o una ruta alternativa
```

El script es idempotente:

1. copia `grafos/*.html` desde el pipeline (sin tocar los originales);
2. recorta una tarjeta 16:10 y una imagen social de cada render;
3. inyecta la píldora «Inicio», el canonical y las etiquetas Open Graph.

Después: `git commit -am "data: actualizar visualizaciones" && git push`.
Cloudflare Pages reconstruye en ~30 s.

## Publicar en Cloudflare Pages

1. Repo en GitHub (`DaniAmaya/radar-empresarial`, público).
2. Dashboard → **Workers & Pages → Create → Pages → Connect to Git**.
3. Preset **None**, comando de build **vacío**, directorio de salida **`/`**.
4. **Custom domains** → `radarempresarial.co` (y `www`) → *Always Use HTTPS*.

Dominio registrado en Cloudflare Registrar, así que la zona DNS se crea sola.

## Verificación después de desplegar

```bash
for u in / /grafos/flujo.html /grafos/entidades.html /grafos/bipartito.html \
         /grafos/jerarquico.html /grafos/similitud.html /sitemap.xml \
         /assets/previews/flujo.webp /grafos/no-existe; do
  printf '%-34s %s\n' "$u" "$(curl -s -o /dev/null -w '%{http_code}' https://radarempresarial.co$u)"
done
```

Esperado: 200 en todo y 404 en la última. Revisa además la vista previa social
en WhatsApp/LinkedIn y que `_redirects` funcione (`/flujo` → `/grafos/flujo.html`).

## Datos y límites

- Universo: 1.000 empresas con estados financieros 2024.
- Ingresos agregados: COP 1.183,6 billones; 22 departamentos, 8 regiones,
  6 macrosectores.
- Fuente: reportes a la Superintendencia de Sociedades (824 de 1.000) y otras
  superintendencias.
- Visualización informativa: no es asesoría financiera ni de inversión.
- Tamaño del repo: ~12 MB (las páginas interactivas pesan 1,9–2,8 MB cada una,
  por los ~1.000 nodos que dibujan). Por eso no se versionan los PNG/SVG de
  alta resolución del pipeline.

## Licencias

- Código: MIT (`LICENSE`).
- Texto y visualizaciones: CC BY 4.0 (`CONTENT-LICENSE.md`).

Hecho por [Daniel Amaya](https://github.com/DaniAmaya).
