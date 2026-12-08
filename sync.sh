#!/usr/bin/env bash
# Re-import the interactive graphs from the analysis pipeline into the site.
#
#   ./sync.sh                 # default source path
#   OUT=/other/path ./sync.sh # custom source
#
# What it does (idempotent — safe to run on every data refresh):
#   1. copies grafos/*.html from the pipeline output (originals are never edited)
#   2. renders a 16:10 card image (WebP) and a 1200x630 social image (JPEG)
#   3. injects the "Inicio" pill, canonical URL and Open Graph/Twitter tags
set -euo pipefail
cd "$(dirname "$0")"

OUT="${OUT:-$HOME/proyectos/Obsidian-Vaults/Colombia/Empresas/graphs/output}"
GRAPHS=(flujo entidades bipartito jerarquico similitud)

[ -d "$OUT" ] || { echo "error: pipeline output not found: $OUT" >&2; exit 1; }

command -v cwebp >/dev/null || { echo "error: cwebp not found (brew install webp)" >&2; exit 1; }

mkdir -p grafos assets/previews assets/og
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

echo "source: $OUT"
echo

for g in "${GRAPHS[@]}"; do
  [ -f "$OUT/$g.html" ] || { echo "  skip $g.html (missing)"; continue; }

  # 1. interactive page
  cp "$OUT/$g.html" "grafos/$g.html"

  # 2. card image 1400x875 + social image 1200x630.
  #    Two graphs need a hand-tuned frame: flujo has a caption at the top edge,
  #    jerarquico is 3200x26374 (a middle crop would land in empty space).
  case "$g" in
    flujo)      VF_CARD="scale=1400:-2,crop=1400:875:0:92"
                VF_OG="scale=1200:-2,crop=1200:630:0:74" ;;
    jerarquico) VF_CARD="crop=3200:2400:0:0,scale=1400:-2,crop=1400:875"
                VF_OG="crop=3200:2400:0:0,scale=1200:-2,crop=1200:630" ;;
    *)          VF_CARD="scale=1400:875:force_original_aspect_ratio=increase,crop=1400:875"
                VF_OG="scale=1200:630:force_original_aspect_ratio=increase,crop=1200:630" ;;
  esac

  if [ -f "$OUT/render/$g.png" ]; then
    ffmpeg -hide_banner -loglevel error -y -i "$OUT/render/$g.png" \
      -vf "$VF_CARD" -frames:v 1 "$TMP/$g-card.png"
    cwebp -quiet -q 74 -m 6 "$TMP/$g-card.png" -o "assets/previews/$g.webp"

    ffmpeg -hide_banner -loglevel error -y -i "$OUT/render/$g.png" \
      -vf "$VF_OG" -frames:v 1 "$TMP/$g-og.png"
    sips -s format jpeg -s formatOptions 72 "$TMP/$g-og.png" --out "$TMP/$g-og.jpg" >/dev/null
    cp "$TMP/$g-og.jpg" "assets/og/$g.jpg"
  else
    echo "  warn: no render/$g.png (card image skipped)"
  fi

  k() { stat -f '%z' "$1" 2>/dev/null | awk '{printf "%dK", $1/1024}'; }
  printf "  ok  %-11s %6s  %6s  %6s\n" \
    "$g" \
    "$(k "grafos/$g.html")" \
    "$(k "assets/previews/$g.webp")" \
    "$(k "assets/og/$g.jpg")"
done

# hub social image: reuse the flow view (most legible as a still frame)
cp assets/og/flujo.jpg assets/og/site.jpg 2>/dev/null || true

echo
python3 tools/inject.py "${GRAPHS[@]/#/grafos/}" 2>/dev/null || \
  python3 tools/inject.py $(for g in "${GRAPHS[@]}"; do echo "grafos/$g.html"; done)

echo
echo "size: $(du -sh . | cut -f1) total · $(du -sh grafos | cut -f1) graphs · $(du -sh assets | cut -f1) assets"
echo "done. preview: python3 -m http.server 8000"
