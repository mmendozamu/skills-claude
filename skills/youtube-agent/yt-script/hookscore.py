#!/usr/bin/env python3
"""hookscore.py - score a YouTube hook before you waste a take on it.

Five properties, 0-100 each, and a verdict that is 60% the mean and 40% the weakest one. The
weakest-link weighting is deliberate: a hook with four strong properties and one dead one is a hook
that leaks at the dead one, and averaging hides that.

    python3 hookscore.py hooks.txt            # one hook per line, ranked
    python3 hookscore.py --hook "one line"    # score a single hook
    python3 hookscore.py --json hooks.txt     # machine-readable
    python3 hookscore.py --lang es --hook "..."  # fuerza español (por defecto detecta el idioma)

WHAT THIS CAN AND CANNOT TELL YOU. Measured against 74 real short-form hooks (first 15 seconds of
auto-captions, top-8 and bottom-8 by views across five channels): it separates deliberately bad
hooks from real ones well, and it separates a creator's own hits from their own misses barely at
all. Treat a low score as a reason to look again, never a high score as a promise.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "comun"))
import lengua  # noqa: E402  (español / inglés compartido)
FORMULAS = json.load(open(os.path.join(HERE, "hooks.json"), encoding="utf-8"))["hooks"]
LANG = "auto"   # se fija con --lang es|en|auto

# --- Español: mismos cinco criterios, léxico propio (Chile y Latinoamérica) -------------------
FILLER_ES = {"básicamente","literalmente","realmente","muy","bueno","hola","bienvenidos",
             "bienvenidas","hoy","video","suscríbete","canal","eh","este","o","sea","onda"}
VAGUE_ES = {"increíble","brutal","impresionante","enorme","masivo","secreto","poderoso",
            "definitivo","mejor","revolucionario","alucinante","épico","genial","top","hack"}
CONCRETE_ES = re.compile(r"(\d[\d.,]*\s?(%|k|mil|millones|x)?|\$\s?\d|\b\d+\s?(segundos?|minutos?|horas?|días?|semanas?|meses|mes|años?)\b|\b(cien|mil) por ciento\b)", re.I)
YOU_ES = re.compile(r"\b(tú|tu|tus|te|ti|contigo|usted|ustedes|tienes|puedes|sabes|quieres|necesitas|haces|estás|vas|crees)\b", re.I)
STAKE_ES = re.compile(r"\b(pierdes|perder|pérdida|desperdicias|gastar|gastas|cuesta|costo|riesgo|antes|deja|nunca|fracas\w*|quiebra|error|equivoc\w*|pagar|plata|dinero)\b", re.I)
CURIOSITY_ES = re.compile(r"(\bpor qué\b|\bcómo\b|\bqué\b|\bcuál\b|\bhasta\b|\bantes\b|\bpero\b|\bnadie\b|\bcasi\b|\bexcepto\b|\brazón\b|\by si\b|\bsino\b|¿)", re.I)
CLOSED_ES = re.compile(r"\b(porque|así que|lo que significa)\b", re.I)

def L(t): return lengua.detect(t, LANG)

FILLER = {"basically","actually","literally","just","really","very","so","kind","sort","like",
          "guys","hey","welcome","today","video","subscribe","channel"}
VAGUE = {"amazing","incredible","insane","crazy","huge","massive","game","changer","secret",
         "powerful","ultimate","best","revolutionary","mind","blowing","unbelievable"}
CONCRETE = re.compile(r"\b(\d[\d,.]*\s?(%|k|m|x|s|m|h)?|\$\d|\d+\s?(second|minute|hour|day|week|month|year)s?)\b", re.I)
YOU = re.compile(r"\b(you|your|you're|youre|yourself)\b", re.I)
STAKE = re.compile(r"\b(lose|lost|wasting|waste|quit|fail|broke|cost|risk|before|stop|never|die|dying|dead)\b", re.I)
CURIOSITY = re.compile(r"\b(why|how|what|which|until|before|but|nobody|almost|except|reason|actually)\b", re.I)

def words(t): return lengua.words(t)

def specificity(t):
    w = words(t)
    if not w: return 0
    es = L(t) == "es"
    nums = len((CONCRETE_ES if es else CONCRETE).findall(t))
    vague = sum(1 for x in w if x in (VAGUE_ES if es else VAGUE))
    filler = sum(1 for x in w if x in (FILLER_ES if es else FILLER))
    s = 34 + nums * 22 - vague * 16 - filler * 5
    # proper nouns that are not sentence-initial read as named things
    s += min(18, 6 * sum(1 for x in t.split()[1:] if x[:1].isupper()))
    return max(0, min(100, s))

def address(t):
    rx = YOU_ES if L(t) == "es" else YOU
    n = len(rx.findall(t))
    first = 30 if rx.search(" ".join(t.split()[:6])) else 0
    return max(0, min(100, 26 + n * 20 + first))

def stakes(t):
    es = L(t) == "es"
    n = len((STAKE_ES if es else STAKE).findall(t))
    return max(0, min(100, 22 + n * 26 + (14 if (CONCRETE_ES if es else CONCRETE).search(t) else 0)))

def curiosity(t):
    es = L(t) == "es"
    n = len((CURIOSITY_ES if es else CURIOSITY).findall(t))
    q = 18 if t.strip().endswith("?") else 0
    # a hook that resolves itself has no gap left
    closed = -18 if (CLOSED_ES.search(t) if es else re.search(r"\b(because|so that|which means)\b", t, re.I)) else 0
    return max(0, min(100, 24 + n * 17 + q + closed))

def brevity(t):
    n = len(words(t))
    if n == 0: return 0
    # 9-24 words is the band a spoken hook lands in at ~150wpm inside 10 seconds
    if 9 <= n <= 24: return 100
    if n < 9:  return max(30, 100 - (9 - n) * 11)
    return max(10, 100 - (n - 24) * 7)

PROPS = [("SPECIFICITY", specificity), ("ADDRESS", address), ("STAKES", stakes),
         ("CURIOSITY", curiosity), ("BREVITY", brevity)]

def classify(t):
    best, hits = None, 0
    es = L(t) == "es"
    for f in FORMULAS:
        pats = f.get("match_es", []) if es else f["match"]
        n = sum(1 for p in pats if re.search(p, t, re.I))
        if n > hits: best, hits = f, n
    if not best: return ("Sin fórmula" if es else "Unclassified"), 0
    return (f'{best.get("nombre_es", best["name"])} ({best["name"]})' if es else best["name"]), hits

def score(t):
    parts = {n: fn(t) for n, fn in PROPS}
    vals = list(parts.values())
    verdict = round(0.6 * (sum(vals) / len(vals)) + 0.4 * min(vals))
    name, hits = classify(t)
    return parts, verdict, name, hits

def band(v, es=False):
    if es: return "FUERTE" if v >= 72 else "SIRVE" if v >= 55 else "DÉBIL"
    return "STRONG" if v >= 72 else "WORKABLE" if v >= 55 else "WEAK"

NAMES_ES = {"SPECIFICITY": "ESPECIFICIDAD", "ADDRESS": "TE HABLA", "STAKES": "EN JUEGO",
            "CURIOSITY": "CURIOSIDAD", "BREVITY": "BREVEDAD"}
FIX_ES = {
 "SPECIFICITY": "cambia un adjetivo por una cifra, un nombre o una fecha (real, nunca inventada)",
 "ADDRESS": "dile 'tú' o 'tu negocio' en las primeras seis palabras",
 "STAKES": "nombra lo que le cuesta seguir haciéndolo como hoy",
 "CURIOSITY": "corta la mitad de la frase que se responde sola",
 "BREVITY": "entre 9 y 24 palabras. Léelo en voz alta y corta donde se te acaba el aire",
}

def report(t, parts, verdict, name, hits):
    if L(t) == "es": return report_es(t, parts, verdict, name, hits)
    print(f"\n  {t.strip()}")
    print(f"  {'-' * min(72, max(20, len(t.strip())))}")
    for k, v in parts.items():
        print(f"    {k:<12} {v:3d}  {'#' * (v // 5)}")
    print(f"    {'VERDICT':<12} {verdict:3d}  {band(verdict)}")
    print(f"    formula      {name}" + (f"  ({hits} pattern{'s' if hits != 1 else ''} matched)" if hits else "  (no formula matched - that is usually a summary, not a hook)"))
    low = min(parts, key=parts.get)
    print(f"    weakest      {low} - {FIX[low]}")

def report_es(t, parts, verdict, name, hits):
    print(f"\n  {t.strip()}")
    print(f"  {'-' * min(72, max(20, len(t.strip())))}")
    for k, v in parts.items():
        print(f"    {NAMES_ES[k]:<14} {v:3d}  {'#' * (v // 5)}")
    print(f"    {'VEREDICTO':<14} {verdict:3d}  {band(verdict, True)}")
    print(f"    fórmula        {name}" + (f"  ({hits} {'patrones' if hits != 1 else 'patrón'})" if hits else "  (ninguna: suele ser un resumen, no un gancho)"))
    low = min(parts, key=parts.get)
    print(f"    más débil      {NAMES_ES[low]} - {FIX_ES[low]}")

FIX = {
 "SPECIFICITY": "swap one adjective for a number, a name or a date",
 "ADDRESS": "say 'you' in the first six words",
 "STAKES": "name what it costs them to keep doing it the current way",
 "CURIOSITY": "cut the half of the sentence that answers itself",
 "BREVITY": "9 to 24 words. Read it out loud and stop where you run out of breath",
}

def main():
    global LANG
    LANG, a = lengua.lang_arg(sys.argv[1:])
    as_json = "--json" in a
    a = [x for x in a if x != "--json"]
    if "--hook" in a:
        lines = [a[a.index("--hook") + 1]]
    elif a and os.path.exists(a[0]):
        lines = [l for l in open(a[0], encoding="utf-8").read().splitlines() if l.strip()]
    else:
        print(__doc__); sys.exit(1 if not a else 0)
    out = []
    for t in lines:
        parts, verdict, name, hits = score(t)
        out.append({"hook": t.strip(), "properties": parts, "verdict": verdict,
                    "band": band(verdict, L(t) == "es"), "lang": L(t), "formula": name, "matched": hits})
    out.sort(key=lambda r: -r["verdict"])
    if as_json:
        print(json.dumps([{k: v for k, v in r.items() if k != "matched"} for r in out], indent=1)); return
    for r in out:
        report(r["hook"], r["properties"], r["verdict"], r["formula"], r["matched"])
    if len(out) > 1:
        lab = "ganador" if out[0]["lang"] == "es" else "winner"
        print(f"\n  {lab}: {out[0]['hook'].strip()}  ({out[0]['verdict']}, {out[0]['band']})\n")

if __name__ == "__main__":
    main()
