#!/usr/bin/env python3
"""contraste.py - comprueba si el texto de una miniatura o portada se va a leer a tamaño de feed.

    python3 contraste.py "#FFFFFF" "#1B2A41"              # texto sobre fondo
    python3 contraste.py --paleta "#FFD23F" "#1B2A41" "#EE4266" "#FFFFFF"   # todas las parejas
    python3 contraste.py "#FFD23F" "#1B2A41" --json

Usa la razón de contraste de WCAG 2.x (de 1:1 a 21:1). Una miniatura se ve a unos 168 px de ancho
en el feed del celular, así que la vara es más alta que en una página web:

  7:1 o más    EXCELENTE  se lee incluso en miniatura chica y con brillo bajo
  4.5 a 7      BIEN       se lee; un borde o sombra suave lo vuelve a prueba de todo
  3 a 4.5      JUSTO      solo con letra muy gruesa y borde/contorno oscuro de 6-10 px
  bajo 3       NO         cambia el color o pon una franja sólida detrás del texto

Mide colores planos. Si el fondo es una foto, mide contra el color dominante de la zona del texto.
"""
import itertools, json, re, sys


def rgb(h):
    h = h.strip().lstrip("#")
    if len(h) == 3: h = "".join(c * 2 for c in h)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", h): raise ValueError(f"color no válido: {h}")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lum(c):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(x) for x in rgb(c))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return round((la + 0.05) / (lb + 0.05), 2)


def veredicto(r):
    if r >= 7: return "EXCELENTE", "se lee incluso en miniatura chica"
    if r >= 4.5: return "BIEN", "agrega sombra o borde suave para blindarlo"
    if r >= 3: return "JUSTO", "solo con letra extra gruesa y contorno oscuro de 6-10 px"
    return "NO", "cambia el color o pon una franja sólida detrás del texto"


def main():
    a = sys.argv[1:]
    as_json = "--json" in a; a = [x for x in a if x != "--json"]
    if "--paleta" in a:
        cols = [x for x in a if x != "--paleta"]
        pares = list(itertools.combinations(cols, 2))
    elif len(a) == 2:
        pares = [(a[0], a[1])]
    else:
        print(__doc__); sys.exit(1)
    out = []
    for t, f in pares:
        r = ratio(t, f); v, consejo = veredicto(r)
        out.append({"texto": t, "fondo": f, "razon": r, "veredicto": v, "consejo": consejo})
    out.sort(key=lambda x: -x["razon"])
    if as_json: print(json.dumps(out, indent=1, ensure_ascii=False)); return
    print()
    for o in out:
        print(f"  {o['texto']:>8} sobre {o['fondo']:<8} {o['razon']:>5}:1  {o['veredicto']:<9} {o['consejo']}")
    print()


if __name__ == "__main__":
    main()
