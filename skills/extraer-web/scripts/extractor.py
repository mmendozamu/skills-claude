"""Extractor web configurable: convierte páginas, JSON y canales RSS en listas de fichas.

Cada fuente se describe con datos, no con código. Ejemplo:

    {"nombre": "ucsc", "tipo": "html", "url": "https://...", "item": "li.oferta",
     "campos": {"titulo": "h2 a", "url": "h2 a@href", "cierre": {"css": ".fecha", "patron": "Cierre: (.+)"}}}

Uso:
    python extractor.py descubrir https://sitio.cl/ofertas     propone cómo leer una página
    python extractor.py leer fuentes.json [--fuente NOMBRE] [--salida datos.csv]
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import time
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path
from urllib import robotparser
from urllib.parse import parse_qs, parse_qsl, urlencode, urljoin, urlsplit, urlunsplit

import requests
from bs4 import BeautifulSoup

AGENTE = "Mozilla/5.0 (compatible; ExtractorPersonal/1.0; uso personal, pocas consultas al dia)"
ROBOT = "ExtractorPersonal"
MAX_BYTES = 15_000_000


class FuenteError(Exception):
    """Algo impidió leer la fuente. El mensaje está escrito para una persona."""


# ---------- texto ----------
def limpio(s) -> str:
    return re.sub(r"\s+", " ", str(s if s is not None else "")).strip()


def canon(s) -> str:
    """minúsculas, sin acentos y con solo letras y números separados por un espacio"""
    s = "".join(c for c in unicodedata.normalize("NFD", str(s or "")) if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def url_canonica(u: str) -> str:
    p = urlsplit(u or "")
    q = [(k, v) for k, v in parse_qsl(p.query, keep_blank_values=True) if not re.match(r"utm_|fbclid|gclid", k)]
    return urlunsplit(("https", p.netloc.lower().removeprefix("www."), p.path.rstrip("/"), urlencode(q), ""))


def url_real(u: str) -> str:
    """Google Alerts envuelve los enlaces; aquí se recupera el verdadero."""
    p = urlsplit(u or "")
    if p.netloc.endswith("google.com") and p.path == "/url":
        q = parse_qs(p.query)
        return (q.get("url") or q.get("q") or [u])[0]
    return u


# ---------- descarga ----------
class Navegador:
    """Descarga con pausas, reintentos y respeto por robots.txt."""

    def __init__(self, pausa=1.5, intentos=3, espera=30):
        self.pausa, self.intentos, self.espera = pausa, intentos, espera
        self.sesion = requests.Session()
        self.sesion.headers.update({"User-Agent": AGENTE, "Accept-Language": "es-CL,es;q=0.9"})
        self._ultimo: dict[str, float] = {}
        self._robots: dict[str, robotparser.RobotFileParser] = {}

    def _turno(self, host):
        falta = self.pausa - (time.monotonic() - self._ultimo.get(host, -1e9))
        if falta > 0:
            time.sleep(falta)
        self._ultimo[host] = time.monotonic()

    def permitido(self, url: str) -> bool:
        p = urlsplit(url)
        base = f"{p.scheme}://{p.netloc}"
        if base not in self._robots:
            rp = robotparser.RobotFileParser()
            try:
                r = self.sesion.get(base + "/robots.txt", timeout=self.espera)
                es_texto = r.ok and "<html" not in r.text[:500].lower()
                rp.parse(r.text.splitlines() if es_texto else [])
            except requests.RequestException:
                rp.parse([])
            self._robots[base] = rp
        return self._robots[base].can_fetch(ROBOT, url)

    def texto(self, url: str) -> tuple[str, str]:
        if urlsplit(url).scheme not in ("http", "https"):
            raise FuenteError("la dirección no es válida")
        if not self.permitido(url):
            raise FuenteError("el sitio pide no leer esa página con programas (robots.txt)")
        motivo = ""
        for n in range(self.intentos):
            if n:
                time.sleep(2 ** n)
            self._turno(urlsplit(url).netloc)
            try:
                with self.sesion.get(url, timeout=self.espera, stream=True) as r:
                    if r.status_code in (429, 500, 502, 503, 504):
                        motivo = f"el sitio respondió con error {r.status_code}"
                        continue
                    if r.status_code in (401, 403):
                        raise FuenteError(f"el sitio no permite el acceso ({r.status_code})")
                    if r.status_code == 404:
                        raise FuenteError("la página ya no existe (404)")
                    if not r.ok:
                        raise FuenteError(f"el sitio respondió con error {r.status_code}")
                    datos = b""
                    for trozo in r.iter_content(65536):
                        datos += trozo
                        if len(datos) > MAX_BYTES:
                            raise FuenteError("la página pesa demasiado")
                    cod = r.encoding if "charset" in r.headers.get("content-type", "").lower() else None
                    return _decodifica(datos, cod), r.url
            except requests.exceptions.SSLError:
                raise FuenteError("el certificado de seguridad del sitio no es válido") from None
            except requests.Timeout:
                motivo = "el sitio tardó demasiado en responder"
            except requests.RequestException:
                motivo = "no se pudo conectar con el sitio"
        raise FuenteError(motivo)


def _decodifica(datos: bytes, cod: str | None) -> str:
    for c in (cod, "utf-8"):
        try:
            if c:
                return datos.decode(c)
        except (UnicodeDecodeError, LookupError):
            pass
    return datos.decode("latin-1")


# ---------- lectores ----------
def _valor_html(nodo, regla, base):
    if regla is None:
        return ""
    if isinstance(regla, str):
        regla = {"css": regla}
    if "tras" in regla:  # el texto que viene después de un rótulo, por ejemplo "Región:"
        lineas = [limpio(x) for x in nodo.stripped_strings]
        rot = canon(regla["tras"])
        for i, x in enumerate(lineas):
            if canon(x) == rot and i + 1 < len(lineas):
                return lineas[i + 1]
            if ":" in x and canon(x.split(":", 1)[0]) == rot and limpio(x.split(":", 1)[1]):
                return limpio(x.split(":", 1)[1])
        return ""
    css, _, atr = regla.get("css", "").partition("@")
    el = nodo.select_one(css) if css else nodo
    if el is None:
        return ""
    v = limpio(el.get(atr) if atr else el.get_text(" "))
    if atr in ("href", "src") and v:
        v = urljoin(base, v)
    if regla.get("patron"):
        m = re.search(regla["patron"], v, re.I)
        v = limpio(m.group(1) if m and m.groups() else m.group(0)) if m else ""
    return v


def leer_html(texto, fuente, base):
    sopa = BeautifulSoup(texto, "html.parser")
    return [{k: _valor_html(n, r, base) for k, r in fuente["campos"].items()} for n in sopa.select(fuente["item"])]


def _ruta(dato, ruta):
    for p in [x for x in (ruta or "").split(".") if x]:
        if isinstance(dato, list):
            dato = dato[int(p)] if p.isdigit() and int(p) < len(dato) else None
        else:
            dato = dato.get(p) if isinstance(dato, dict) else None
    return dato


def leer_json(texto, fuente, base):
    if fuente.get("dentro_de"):  # JSON guardado dentro de una página, por ejemplo script#datos
        el = BeautifulSoup(texto, "html.parser").select_one(fuente["dentro_de"])
        if el is None:
            raise FuenteError("la página cambió: ya no trae los datos donde estaban")
        texto = el.get_text()
    try:
        lista = _ruta(json.loads(texto), fuente.get("lista", ""))
    except ValueError:
        raise FuenteError("la respuesta no trae datos válidos; el sitio cambió") from None
    if not isinstance(lista, list):
        raise FuenteError("los datos cambiaron de forma")
    sal = []
    for x in lista:
        f = {}
        for k, r in fuente["campos"].items():
            v = _ruta(x, r)
            f[k] = ", ".join(map(limpio, v)) if isinstance(v, list) else limpio(v)
        if f.get("url"):
            f["url"] = urljoin(base, f["url"])
        sal.append(f)
    return sal


def leer_feed(texto, fuente, base):
    if "<!DOCTYPE" in texto[:2000] and "<!ENTITY" in texto:
        raise FuenteError("el canal trae contenido no permitido")
    try:
        raiz = ET.fromstring(texto.strip())
    except ET.ParseError:
        raise FuenteError("el canal RSS ya no existe o cambió de dirección") from None
    sal = []
    for n in raiz.iter():
        if n.tag.split("}")[-1] not in ("item", "entry"):
            continue
        h = defaultdict(str)
        for c in n:
            t = c.tag.split("}")[-1]
            if t == "link" and c.get("href"):
                if c.get("rel", "alternate") == "alternate":
                    h["link"] = c.get("href")
            elif not h[t]:
                h[t] = c.text or ""
        plano = lambda s: limpio(BeautifulSoup(s, "html.parser").get_text(" ")) if s else ""
        sal.append({"titulo": plano(h["title"]), "url": url_real(limpio(h["link"])),
                    "publicada": limpio(h["pubDate"] or h["published"] or h["updated"]),
                    "resumen": plano(h["description"] or h["content"] or h["summary"])[:600]})
    return sal


LECTORES = {"html": leer_html, "json": leer_json, "feed": leer_feed}


def extraer(fuente: dict, nav=None) -> list[dict]:
    """Lee una fuente completa. Lanza FuenteError si falla o si dejó de traer fichas."""
    nav = nav or Navegador()
    texto, final = nav.texto(fuente["url"])
    if re.search(r"/(login|signin|ingresar)\b", urlsplit(final).path, re.I):
        raise FuenteError("ahora pide iniciar sesión")
    if canon(fuente["url"]) != canon(final) and fuente["tipo"] == "feed" and "<html" in texto[:2000].lower():
        raise FuenteError("el canal RSS ya no existe")
    filas = LECTORES[fuente["tipo"]](texto, fuente, final)
    filas = [{**fuente.get("fijos", {}), **{k: v for k, v in f.items() if v}} for f in filas]
    filas = [f for f in filas if f.get("titulo") and f.get("url", "").startswith(("http://", "https://"))]
    if not filas and not fuente.get("puede_estar_vacia"):
        raise FuenteError("no trajo ninguna ficha; es probable que la página haya cambiado")
    return filas


def completar(fuente: dict, ficha: dict, nav) -> dict:
    """Abre la ficha y agrega los campos del bloque "detalle"."""
    texto, final = nav.texto(ficha["url"])
    sopa = BeautifulSoup(texto, "html.parser")
    zona = sopa.select_one(fuente["detalle"].get("zona", "body")) or sopa
    extra = {k: _valor_html(zona, r, final) for k, r in fuente["detalle"]["campos"].items()}
    return {**ficha, **{k: v for k, v in extra.items() if v}}


# ---------- descubrir ----------
def descubrir(texto: str, url: str) -> dict:
    """Propone caminos para leer una página, del más estable al más frágil."""
    sopa = BeautifulSoup(texto, "html.parser")
    sal = {"canales": [], "datos_en_la_pagina": [], "rutas_en_los_scripts": [], "bloques_repetidos": []}
    for l in sopa.find_all("link", type=re.compile("rss|atom")):
        if l.get("href"):
            sal["canales"].append(urljoin(url, l["href"]))
    for s in sopa.find_all("script"):
        t = s.get_text()
        if "json" in (s.get("type") or "") and len(t) > 200:
            try:
                d = json.loads(t)
            except ValueError:
                continue
            for ruta, lista in _listas(d):
                sal["datos_en_la_pagina"].append({"dentro_de": f"script#{s['id']}" if s.get("id") else f"script[type='{s['type']}']",
                                                 "lista": ruta, "cantidad": len(lista), "campos": list(lista[0])[:20]})
        else:
            sal["rutas_en_los_scripts"] += [urljoin(url, x) for x in re.findall(
                r"""(?:fetch|get|getJSON|url)\s*[(:]\s*['"`]([^'"`\s]{4,200}(?:api|json|ashx|ajax)[^'"`\s]*)""", t)]
    grupos = defaultdict(list)
    for el in sopa.find_all(["li", "article", "div", "tr", "a"]):
        cl = tuple(c for c in el.get("class", []) if not re.search(r"\d{2,}", c))[:2]
        if cl and (el.name == "a" or el.find("a", href=True)):
            grupos[el.name + "".join("." + c for c in cl)].append(el)
    cand = []
    for sel, els in grupos.items():
        if len(els) < 3 or not re.fullmatch(r"[a-z]+(\.[A-Za-z_][\w-]*)+", sel):
            continue
        hrefs = {(e if e.name == "a" else e.find("a", href=True)).get("href") for e in els}
        largo = sorted(len(limpio(e.get_text(" "))) for e in els)[len(els) // 2]
        titulo = sum(bool(e.find(["h1", "h2", "h3", "h4", "h5"])) for e in els) / len(els)
        if len(hrefs) < len(els) * 0.6 or not 25 < largo < 900:
            continue
        cand.append((min(len(els), 60) * (1 + 3 * titulo), sel, els))
    for _, sel, els in sorted(cand, key=lambda c: -c[0])[:5]:
        e = els[len(els) // 2]
        h = e.find(["h1", "h2", "h3", "h4", "h5"])
        campos = {"titulo": h.name if h else ("" if e.name == "a" else "a"), "url": "@href" if e.name == "a" else ("%s a@href" % h.name if h and h.find("a") else "a@href")}
        sal["bloques_repetidos"].append({"item": sel, "cantidad": len(els), "campos": campos,
                                        "ejemplo": limpio(e.get_text(" "))[:160]})
    sal["rutas_en_los_scripts"] = sorted(set(sal["rutas_en_los_scripts"]))[:15]
    return sal


def _listas(d, ruta="", nivel=0):
    if isinstance(d, list) and len(d) >= 3 and isinstance(d[0], dict):
        yield ruta, d
    elif isinstance(d, dict) and nivel < 6:
        for k, v in d.items():
            yield from _listas(v, f"{ruta}.{k}".strip("."), nivel + 1)


def celda(v):
    """Una hoja de cálculo no debe ejecutar un texto como fórmula."""
    v = "" if v is None else str(v)
    return "'" + v if v.lstrip()[:1] in ("=", "+", "-", "@") else v


def main():
    p = argparse.ArgumentParser(description="Lee ofertas, noticias o fichas de páginas web")
    sp = p.add_subparsers(dest="orden", required=True)
    d = sp.add_parser("descubrir"); d.add_argument("url", help="dirección web o archivo .html guardado")
    l = sp.add_parser("leer"); l.add_argument("config"); l.add_argument("--fuente"); l.add_argument("--salida")
    a = p.parse_args()
    if a.orden == "descubrir":
        if Path(a.url).is_file():
            texto, final = Path(a.url).read_text(encoding="utf-8", errors="replace"), "https://ejemplo.cl/"
        else:
            texto, final = Navegador().texto(a.url)
        print(json.dumps(descubrir(texto, final), ensure_ascii=False, indent=2))
        return
    cfg = json.loads(Path(a.config).read_text(encoding="utf-8"))
    nav, todo, malas = Navegador(), [], 0
    for f in cfg.get("fuentes", []):
        if (a.fuente and f["nombre"] != a.fuente) or not f.get("activa", True):
            continue
        try:
            filas = extraer(f, nav)
            todo += [{"fuente": f["nombre"], **x} for x in filas]
            print(f"  {f['nombre']}: {len(filas)} fichas", file=sys.stderr)
        except FuenteError as e:
            malas += 1
            print(f"  {f['nombre']}: {e}", file=sys.stderr)
    if a.salida and a.salida.endswith(".csv"):
        cols = list(dict.fromkeys(k for x in todo for k in x))
        with open(a.salida, "w", newline="", encoding="utf-8-sig") as s:
            w = csv.writer(s, delimiter=";"); w.writerow(cols)
            w.writerows([[celda(x.get(c, "")) for c in cols] for x in todo])
    else:
        t = json.dumps(todo, ensure_ascii=False, indent=2)
        Path(a.salida).write_text(t, encoding="utf-8") if a.salida else print(t)
    sys.exit(1 if malas and not todo else 0)


if __name__ == "__main__":
    main()
