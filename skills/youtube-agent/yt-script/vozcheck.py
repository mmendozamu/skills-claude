#!/usr/bin/env python3
"""vozcheck.py - revisa un guion contra el perfil de voz (voice.md) antes de grabarlo.

    python3 vozcheck.py guion.txt                       # usa ~/.claude/youtube/voice.md
    python3 vozcheck.py guion.txt --voz perfil.md --formato short
    python3 vozcheck.py --texto "una línea" --trato tu
    python3 vozcheck.py guion.txt --json

Qué revisa:
  PROHIBIDA   palabras de la sección "Palabras que nunca uso" del perfil
  TRATO       mezcla de "tú" y "ustedes" según el trato del perfil (o --trato tu|ustedes)
  FRASE       oraciones de más de 20 palabras: en teleprompter se tropiezan
  INICIO      saludo o presentación en las primeras palabras (en Shorts y Reels se pierde el gancho)
  CIFRA       cada número del guion, para confirmar que tiene fuente real
  DURACIÓN    tiempo estimado a 150 palabras por minuto contra el formato (short 60 s, reel 90 s)
  FIRMA       frases propias del perfil que sí aparecen (lo bueno también se reporta)

Es una revisión mecánica: no juzga si el guion es bueno, solo si respeta lo que el perfil dice.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "comun"))
import lengua  # noqa: E402

DEFAULT_VOZ = os.path.expanduser("~/.claude/youtube/voice.md")
FORMATOS = {"short": 60, "reel": 90, "historia": 15, "largo": None}
WPM = 150

USTEDES = re.compile(r"\b(ustedes|les (propongo|invito|cuento|muestro)|miren|vean|piensen|hagan|"
                     r"pueden|tienen|quieren|saben|sus|bienvenid[oa]s)\b", re.I)
TU = re.compile(r"\b(tú|te (propongo|invito|cuento|muestro)|mira|piensa|haz|puedes|tienes|quieres|"
                r"sabes|tus?|contigo|ti)\b", re.I)
SALUDO = re.compile(r"\b(hola|bienvenid[oa]s?|soy [A-ZÁÉÍÓÚ]\w+|mi nombre es|en este video|"
                    r"hoy (vamos|les|te) )", re.I)
NUM = re.compile(r"\b\d[\d.,]*\s?%?|\b(cien|mil) por ciento\b", re.I)


def seccion(md, titulo):
    m = re.search(r"^##\s*" + titulo + r".*?$(.*?)(?=^##\s|\Z)", md, re.I | re.M | re.S)
    return m.group(1) if m else ""


def comillas(txt):
    return [q.strip() for q in re.findall(r"[\"“«]([^\"”»]{2,60})[\"”»]", txt)]


def leer_perfil(path):
    if not path or not os.path.exists(path): return None
    md = open(path, encoding="utf-8").read()
    prohib = [w for w in comillas(seccion(md, "Palabras que nunca")) if len(w.split()) <= 6]
    firma = [w.rstrip(".…") for w in comillas(seccion(md, "Palabras y frases que s")) if 2 <= len(w) <= 40]
    trato = None
    m = re.search(r"trato en redes[^\n]*?[\"“](tú|tu|ustedes)[\"”]", md, re.I)
    if m: trato = "tu" if m.group(1).lower() in ("tú", "tu") else "ustedes"
    return {"prohibidas": prohib, "firma": firma, "trato": trato, "ruta": path}


def oraciones(t):
    return [o.strip() for o in re.split(r"(?<=[.!?…])\s+|\n+", t) if o.strip()]


def revisar(texto, perfil, trato=None, formato=None):
    hall, bien = [], []
    low = texto.lower()
    p = perfil or {"prohibidas": [], "firma": [], "trato": None}
    for w in p["prohibidas"]:
        base = w.lower().rstrip(".… ")
        if base and re.search(r"(?<![\wáéíóúñ])" + re.escape(base), low):
            hall.append(("PROHIBIDA", f'"{w}" está en tu lista de palabras que nunca usas'))
    trato = trato or p.get("trato")
    if trato:
        rx = USTEDES if trato == "tu" else TU
        malas = sorted({m.group(0).lower() for m in rx.finditer(texto)})
        if malas:
            hall.append(("TRATO", f'el perfil pide "{"tú" if trato == "tu" else "ustedes"}" y aparece: {", ".join(malas)}'))
        else:
            bien.append(f'trato consistente ("{"tú" if trato == "tu" else "ustedes"}")')
    largas = [o for o in oraciones(texto) if len(lengua.words(o)) > 20]
    for o in largas:
        hall.append(("FRASE", f'{len(lengua.words(o))} palabras: "{o[:70]}..." - pártela en dos'))
    if not largas: bien.append("todas las frases bajo 20 palabras (cómodas para teleprompter)")
    inicio = " ".join(texto.split()[:12])
    if SALUDO.search(inicio) and formato in ("short", "reel", "historia"):
        hall.append(("INICIO", f'empieza con saludo o presentación ("{SALUDO.search(inicio).group(0)}"): '
                               "en formato corto abre con el dato o la pregunta"))
    cifras = sorted({m.group(0).strip() for m in NUM.finditer(texto)})
    for c in cifras:
        hall.append(("CIFRA", f'"{c}" - confirma que tiene fuente real antes de grabar'))
    n = len(lengua.words(texto)); seg = round(n / WPM * 60)
    tope = FORMATOS.get(formato)
    if tope and seg > tope:
        hall.append(("DURACIÓN", f"{n} palabras ≈ {seg} s: pasa el tope de {tope} s para {formato}"))
    else:
        bien.append(f"{n} palabras ≈ {seg} s a {WPM} palabras por minuto" + (f" (tope {tope} s)" if tope else ""))
    firma = [f for f in p["firma"] if not (trato == "tu" and USTEDES.search(f)) and not (trato == "ustedes" and TU.search(f))]
    usadas = [f for f in firma if f.lower() in low]
    if usadas: bien.append("frases propias presentes: " + ", ".join(f'"{f}"' for f in usadas[:6]))
    elif firma: hall.append(("FIRMA", "no aparece ninguna de tus frases propias: el guion puede sonar ajeno"))
    duras = [h for h in hall if h[0] not in ("CIFRA",)]
    puntaje = max(0, min(100, 100 - 12 * len(duras) - 3 * len(cifras)))
    return {"palabras": n, "segundos": seg, "puntaje": puntaje, "hallazgos": hall, "bien": bien}


def main():
    a = sys.argv[1:]
    as_json = "--json" in a; a = [x for x in a if x != "--json"]
    def opt(k, d=None):
        nonlocal a
        if k in a:
            i = a.index(k); v = a[i + 1] if i + 1 < len(a) else d; a = a[:i] + a[i + 2:]; return v
        return d
    voz = opt("--voz", DEFAULT_VOZ); trato = opt("--trato"); formato = opt("--formato"); texto = opt("--texto")
    if trato in ("tú", "tu"): trato = "tu"
    if texto is None:
        if not a or not os.path.exists(a[0]): print(__doc__); sys.exit(1)
        texto = open(a[0], encoding="utf-8").read()
    perfil = leer_perfil(voz)
    r = revisar(texto, perfil, trato, formato)
    if as_json: print(json.dumps(r, indent=1, ensure_ascii=False)); return
    print(f"\n  vozcheck   {r['palabras']} palabras ≈ {r['segundos']} s   puntaje {r['puntaje']}/100")
    print(f"  perfil: {perfil['ruta'] if perfil else 'no encontrado (solo revisión genérica)'}\n")
    for k, m in r["hallazgos"]: print(f"    x  {k:<10} {m}")
    for m in r["bien"]:          print(f"    ok            {m}")
    print()


if __name__ == "__main__":
    main()
