#!/bin/bash
# Instala lo que falte y deja dos tipografías infantiles como GrandstanderFilm y AndikaFilm.
set -e
python3 -c "import cv2,numpy,scipy,skimage,cairosvg,cairocffi,fontTools,potrace,brotli" 2>/dev/null || \
  pip install --break-system-packages -q opencv-python-headless numpy scipy scikit-image cairosvg cairocffi fonttools potracer brotli
command -v ffmpeg >/dev/null || echo "AVISO: falta ffmpeg"
if ! fc-list | grep -q AndikaFilm; then
  T=$(mktemp -d); (cd "$T" && npm i --silent @fontsource/grandstander @fontsource/andika >/dev/null 2>&1) || true
  mkdir -p ~/.fonts
  python3 - "$T" <<'P' || echo "AVISO: sin tipografías; motor.texto usará la fuente del sistema"
import sys,os
from fontTools.ttLib import TTFont
for f,w in (('grandstander','800'),('andika','700')):
    b=f'{sys.argv[1]}/node_modules/@fontsource/{f}/files/{f}-latin-{w}-normal.woff'   # los paquetes nuevos traen solo woff2
    t=TTFont(b if os.path.exists(b) else b+'2');t.flavor=None;n=f.capitalize()+'Film'
    for r in t['name'].names:
        if r.nameID in(1,4,6,16):r.string=n
        if r.nameID in(2,17):r.string='Regular'
    t['OS/2'].usWeightClass=400;t['OS/2'].fsSelection=64;t['head'].macStyle=0
    t.save(os.path.expanduser(f'~/.fonts/{n}.ttf'))
P
  fc-cache -f; rm -rf "$T"
fi
echo listo
