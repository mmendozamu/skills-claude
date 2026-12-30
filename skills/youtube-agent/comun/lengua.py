"""lengua.py - utilidades de idioma compartidas por los scripts del paquete (español / inglés).

Los scripts originales solo entendían inglés: cortaban las letras con tilde y comparaban contra
palabras vacías en inglés. Este módulo da a todos el mismo criterio para palabras, idioma y listas.
"""
import re, unicodedata

WORD = re.compile(r"[0-9a-záéíóúüñ'%$]+(?:[.,][0-9]+)?", re.I)

ES_MARK = {"de","la","el","que","y","en","los","las","un","una","por","para","con","no","es","tu",
           "te","se","del","al","lo","como","más","pero","sus","si","ya","está","son","qué","cómo",
           "porqué","también","esto","este","esta","tienes","puedes","hay"}
EN_MARK = {"the","and","you","your","to","of","is","in","it","that","for","this","with","on","are",
           "how","what","why","be","have","if","not","can","do","my","i"}

STOP_ES = {"el","la","los","las","un","una","unos","unas","de","del","al","a","en","y","o","u","e",
           "que","por","para","con","sin","es","son","se","su","sus","tu","tus","mi","mis","te","me",
           "lo","le","les","como","más","pero","si","no","ya","esto","este","esta","estos","estas",
           "eso","ese","esa","qué","cómo","por qué","cuál","muy","hay","ser","está","están","así"}
STOP_EN = {"the","a","an","of","for","to","in","on","and","or","is","are","with","your","you","my",
           "i","this","that","it","how","what","why"}

def words(t):
    return [w.strip("'.,").lower() for w in WORD.findall(t or "") if w.strip("'.,")]

def strip_accents(t):
    return "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")

def detect(t, forced=None):
    """Devuelve 'es' o 'en'. forced puede ser 'es', 'en' o None/'auto'."""
    if forced in ("es", "en"): return forced
    w = words(t)
    if re.search(r"[¿¡ñáéíóú]", t or "", re.I): return "es"
    es = sum(1 for x in w if x in ES_MARK); en = sum(1 for x in w if x in EN_MARK)
    return "es" if es > en else "en"

def stop(lang): return STOP_ES if lang == "es" else STOP_EN

def lang_arg(argv):
    """Saca --lang es|en|auto de argv y lo devuelve junto con el resto."""
    if "--lang" in argv:
        i = argv.index("--lang"); v = argv[i + 1] if i + 1 < len(argv) else "auto"
        return v, argv[:i] + argv[i + 2:]
    return "auto", argv
