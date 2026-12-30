"""Comprueba el extractor sin internet: python ejemplos/prueba.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import extractor as x

HTML = """<ul>""" + "".join(f"""<li class="ficha"><h3><a href="/f/{n}">Feria de emprendedores número {n}</a></h3>
<p class="dia">Fecha: {n} de marzo</p><p>Comuna: Talcahuano</p></li>""" for n in range(1, 5)) + """</ul>
<script id="datos" type="application/json">{"r":{"lista":[{"t":"Uno","u":"/1"},{"t":"Dos","u":"/2"},{"t":"Tres","u":"/3"}]},"nota":"relleno para que el bloque de datos supere el largo mínimo que busca el extractor en una página cualquiera, como pasa en los sitios reales"}</script>"""
FEED = """<rss><channel><item><title>Nueva &amp;lt;b&amp;gt;feria&amp;lt;/b&amp;gt;</title><link>https://a.cl/1</link></item></channel></rss>"""


class Local:
    def __init__(self, t): self.t = t
    def texto(self, url): return self.t, url


d = x.descubrir(HTML, "https://a.cl/")
assert d["bloques_repetidos"][0]["item"] == "li.ficha" and d["datos_en_la_pagina"][0]["lista"] == "r.lista"
f = x.extraer({"nombre": "h", "tipo": "html", "url": "https://a.cl/", "item": "li.ficha", "campos": {
    "titulo": "h3", "url": "h3 a@href", "fecha": {"css": ".dia", "patron": "Fecha: (.+)"}, "comuna": {"tras": "Comuna:"}}}, Local(HTML))
assert len(f) == 4 and f[0] == {"titulo": "Feria de emprendedores número 1", "url": "https://a.cl/f/1", "fecha": "1 de marzo", "comuna": "Talcahuano"}
j = x.extraer({"nombre": "j", "tipo": "json", "url": "https://a.cl/", "dentro_de": "script#datos", "lista": "r.lista", "campos": {"titulo": "t", "url": "u"}}, Local(HTML))
assert [o["url"] for o in j] == ["https://a.cl/1", "https://a.cl/2", "https://a.cl/3"]
assert x.extraer({"nombre": "f", "tipo": "feed", "url": "https://a.cl/rss"}, Local(FEED))[0]["url"] == "https://a.cl/1"
try:
    x.extraer({"nombre": "v", "tipo": "html", "url": "https://a.cl/", "item": "li.otra", "campos": {"titulo": "h3", "url": "a@href"}}, Local(HTML))
    raise SystemExit("Una página que cambió debería dar aviso")
except x.FuenteError:
    pass
print("Todo bien: descubre, lee HTML, JSON y RSS, y avisa si la página cambió.")
