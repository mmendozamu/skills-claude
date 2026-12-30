#!/usr/bin/env python3
"""title.py - lint a YouTube title and thumbnail pairing before you publish it.

    python3 title.py --title "..." --thumb "AI RAN IT"
    python3 title.py titles.txt            # one per line, ranked
    python3 title.py --title "..." --json

The pairing is the unit, not the title. A title that repeats the thumbnail text wastes half the
click surface, and that is the single most common mistake this checks for.

Length: YouTube truncates around 60 characters on desktop search and around 40 on a mobile home
feed. Both limits are reported because they are different failures - a desktop truncation loses the
tail, a mobile one can lose the subject.
"""
import json, re, sys, os

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "comun"))
import lengua  # noqa: E402
LANG = "auto"
VAGUE_ES = {"increíble","brutal","impresionante","enorme","masivo","definitivo","mejor","poderoso",
            "secreto","revolucionario","alucinante","épico","perfecto","completo","todo","genial",
            "top","imperdible","tremendo"}
MSG_ES = {
 "length_hard": "{n} caracteres - el límite de YouTube es {HARD}",
 "length": "{n} caracteres - la búsqueda en computador corta cerca de {DESKTOP}",
 "length_ok": "{n} caracteres, dentro del corte de {DESKTOP} en computador",
 "mobile": 'en el celular se ve más o menos "{head}..." - revisa que el tema sobreviva',
 "shouting": "{c} palabras en mayúsculas - más de dos se lee como spam",
 "caps_ok": "{c} palabra en mayúsculas para énfasis",
 "vague": "{v} - cámbialo por una cifra, un nombre o una fecha",
 "nums_ok": "lleva una cifra concreta ({nums})",
 "no-number": "sin cifra, fecha ni nombre - el arreglo más confiable",
 "question_ok": "pregunta abierta en el título",
 "front-load": "las tres primeras palabras son relleno - adelanta el tema",
 "duplicate": "la miniatura repite el título en: {shared} - la miniatura debe decir lo que el título no dice",
 "thumb_ok": "miniatura y título usan palabras distintas",
 "thumb-length": "{w} palabras en la miniatura - tres es el máximo a tamaño de feed",
}

DESKTOP, MOBILE, HARD = 60, 40, 100
VAGUE = {"amazing","incredible","insane","crazy","huge","massive","ultimate","best","powerful",
         "secret","revolutionary","mindblowing","epic","perfect","complete","everything"}
STOP = {"the","a","an","of","for","to","in","on","and","or","is","are","with","your","you","my","i",
        "this","that","it","how","what","why"}

def words(t): return [w for w in lengua.words(t) if w != "%"]

def check(title, thumb=None):
    t = title.strip()
    if lengua.detect(t + " " + (thumb or ""), LANG) == "es": return check_es(t, thumb)
    n = len(t)
    issues, good = [], []
    if n > HARD: issues.append(("length", f"{n} characters - YouTube's hard limit is {HARD}"))
    elif n > DESKTOP: issues.append(("length", f"{n} characters - desktop search cuts near {DESKTOP}"))
    else: good.append(f"{n} characters, inside the {DESKTOP}-character desktop cut")
    if n > MOBILE:
        head = t[:MOBILE].rsplit(" ", 1)[0]
        issues.append(("mobile", f'a mobile feed shows about "{head}..." - check the subject survives'))
    caps = [w for w in t.split() if len(w) > 2 and w.isupper()]
    if len(caps) > 2: issues.append(("shouting", f"{len(caps)} all-caps words - two is the ceiling before it reads as spam"))
    elif caps: good.append(f"{len(caps)} all-caps word for emphasis")
    v = [w for w in words(t) if w in VAGUE]
    if v: issues.append(("vague", f"{', '.join(sorted(set(v)))} - swap for a number, a name or a date"))
    nums = re.findall(r"\d[\d,.]*%?", t)
    if nums: good.append(f"carries a concrete figure ({', '.join(nums[:3])})")
    else: issues.append(("no-number", "no number, date or name - the most reliable single fix"))
    if t.endswith("?"): good.append("open question in the title")
    front = [w for w in words(t)[:3] if w not in STOP]
    if not front: issues.append(("front-load", "the first three words are all filler - move the subject forward"))
    if thumb:
        tw, hw = set(words(t)) - STOP, set(words(thumb)) - STOP
        shared = tw & hw
        if shared:
            issues.append(("duplicate", f"thumbnail repeats the title on {', '.join(sorted(shared))} - "
                                        "the thumbnail should say what the title does not"))
        else:
            good.append("thumbnail and title carry different words")
        if len(words(thumb)) > 4:
            issues.append(("thumb-length", f"{len(words(thumb))} words on the thumbnail - three is the ceiling at feed size"))
    score = max(0, min(100, 100 - 14 * len(issues) + 4 * len(good)))
    return {"title": t, "chars": n, "score": score, "issues": issues, "good": good}

def check_es(t, thumb=None):
    n = len(t); issues, good = [], []
    st = lengua.STOP_ES
    if n > HARD: issues.append(("largo", MSG_ES["length_hard"].format(n=n, HARD=HARD)))
    elif n > DESKTOP: issues.append(("largo", MSG_ES["length"].format(n=n, DESKTOP=DESKTOP)))
    else: good.append(MSG_ES["length_ok"].format(n=n, DESKTOP=DESKTOP))
    if n > MOBILE:
        head = t[:MOBILE].rsplit(" ", 1)[0]
        issues.append(("celular", MSG_ES["mobile"].format(head=head)))
    caps = [w for w in t.split() if len(w) > 2 and w.isupper() and w not in ("PYME","PYMES","CORFO","SII","IA","CFT")]
    if len(caps) > 2: issues.append(("gritos", MSG_ES["shouting"].format(c=len(caps))))
    elif caps: good.append(MSG_ES["caps_ok"].format(c=len(caps)))
    v = [w for w in words(t) if w in VAGUE_ES]
    if v: issues.append(("vago", MSG_ES["vague"].format(v=", ".join(sorted(set(v))))))
    nums = re.findall(r"\d[\d,.]*%?", t)
    if nums: good.append(MSG_ES["nums_ok"].format(nums=", ".join(nums[:3])))
    else: issues.append(("sin-cifra", MSG_ES["no-number"]))
    if t.endswith("?"): good.append(MSG_ES["question_ok"])
    front = [w for w in words(t)[:3] if w not in st]
    if not front: issues.append(("inicio", MSG_ES["front-load"]))
    if thumb:
        tw = {lengua.strip_accents(w) for w in words(t) if w not in st}
        hw = {lengua.strip_accents(w) for w in words(thumb) if w not in st}
        shared = tw & hw
        if shared: issues.append(("repetida", MSG_ES["duplicate"].format(shared=", ".join(sorted(shared)))))
        else: good.append(MSG_ES["thumb_ok"])
        if len(words(thumb)) > 4: issues.append(("miniatura", MSG_ES["thumb-length"].format(w=len(words(thumb)))))
    score = max(0, min(100, 100 - 14 * len(issues) + 4 * len(good)))
    return {"title": t, "chars": n, "score": score, "issues": issues, "good": good, "lang": "es"}

def show(r):
    if r.get("lang") == "es":
        print(f'\n  "{r["title"]}"')
        print(f"  {r['chars']} caracteres   puntaje {r['score']}/100")
        for k, m in r["issues"]: print(f"    x  {k:<12} {m}")
        for m in r["good"]:      print(f"    ok              {m}")
        return
    print(f'\n  "{r["title"]}"')
    print(f"  {r['chars']} chars   score {r['score']}/100")
    for k, m in r["issues"]: print(f"    x  {k:<12} {m}")
    for m in r["good"]:      print(f"    ok              {m}")

def main():
    global LANG
    LANG, a = lengua.lang_arg(sys.argv[1:])
    as_json = "--json" in a; a = [x for x in a if x != "--json"]
    thumb = a[a.index("--thumb") + 1] if "--thumb" in a else None
    if "--title" in a:
        rows = [check(a[a.index("--title") + 1], thumb)]
    elif a and os.path.exists(a[0]):
        rows = [check(l, thumb) for l in open(a[0], encoding="utf-8").read().splitlines() if l.strip()]
    else:
        print(__doc__); sys.exit(1)
    rows.sort(key=lambda r: -r["score"])
    if as_json: print(json.dumps(rows, indent=1, ensure_ascii=False)); return
    for r in rows: show(r)
    print()

if __name__ == "__main__":
    main()
