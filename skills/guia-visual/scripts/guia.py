"""Ejecuta una tarea paso a paso desde una receta y muestra en pantalla qué está haciendo.

    python guia.py receta.json revisar            comprueba que todos los pasos funcionan
    python guia.py receta.json ejecutar           hace la tarea a la vista y se detiene donde decides tú
    python guia.py receta.json guiar              marca cada paso para que lo hagas tú
    python guia.py receta.json grabar salida/x    entrega video, GIF y una guía web con capturas

Opciones: --confio (no pregunta antes de ejecutar programas) y --perfil CARPETA (conserva tus sesiones iniciadas).
"""
import argparse, base64, csv, functools, html, http.server, io, json, os, pathlib, re, shutil, subprocess, sys, tempfile, threading, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import comun

ANCHO, ALTO, FRANJA, ESCALA = 1280, 720, 80, 1.25
LOCAL = re.compile(r'^http://(localhost|127\.0\.0\.1)(:\d+)?(/|$)')
PRIVADO = {'un RUN o RUT': r'\b\d{1,2}\.?\d{3}\.?\d{3}-[\dkK]\b', 'un correo': r'[\w.+-]+@[\w-]+(?:\.[\w-]+)+',
           'un teléfono': r'(?:\+?56\s?)?\b9[\s-]?\d{4}[\s-]?\d{4}\b', 'una clave o llave': r'\b(?:sk-[\w-]{16,}|ghp_\w{20,}|AIza[\w-]{30,}|AKIA[A-Z0-9]{16})\b'}
CAPA = '''(d)=>{let h=document.getElementById('__guia');if(!h){h=document.createElement('div');h.id='__guia';h.style.cssText='position:fixed;inset:0;z-index:2147483647;pointer-events:none';
const s=h.attachShadow({mode:'open'});s.innerHTML=`<style>*{box-sizing:border-box}#z{position:fixed;border:4px solid ${d.acento};border-radius:10px;box-shadow:0 0 0 4000px rgba(10,18,32,.45);display:none}
#o{position:fixed;width:46px;height:46px;margin:-23px;border-radius:50%;border:4px solid ${d.acento};opacity:0}#c{position:fixed;left:0;top:0;width:30px;filter:drop-shadow(0 2px 3px rgba(0,0,0,.45))}
#g{position:fixed;left:50%;bottom:24px;transform:translateX(-50%);width:min(720px,92vw);background:${d.fondo};color:#fff;border-radius:12px;padding:18px 22px;font:600 19px/1.4 system-ui,sans-serif;display:none;gap:18px;align-items:center;pointer-events:auto;box-shadow:0 10px 30px rgba(0,0,0,.35)}
#g p{margin:0;flex:1}#g button{font:700 17px system-ui;padding:12px 18px;border:0;border-radius:8px;background:${d.acento};color:#14263f;cursor:pointer;min-height:44px}</style>
<div id="z"></div><div id="o"></div><svg id="c" viewBox="0 0 24 24"><path d="M4 2l15 11.5-6.8.9L16 22l-3 1.4-3.7-7.7L4 20z" fill="#111" stroke="#fff" stroke-width="1.6"/></svg><div id="g" role="status"><p></p><button>Seguir</button></div>`;
s.getElementById('g').querySelector('button').addEventListener('click',e=>{if(e.isTrusted)h.dataset.sigue='si'});(document.body||document.documentElement).appendChild(h)}
const $=i=>h.shadowRoot.getElementById(i);$('c').style.display=d.cursor?'block':'none';$('c').style.transform=`translate(${d.x}px,${d.y}px)`;$('o').style.opacity=d.clic?1:0;$('o').style.left=d.x+'px';$('o').style.top=d.y+'px';
const z=$('z').style;if(d.caja){z.display='block';z.left=d.caja.x-8+'px';z.top=d.caja.y-8+'px';z.width=d.caja.width+16+'px';z.height=d.caja.height+16+'px'}else z.display='none';
const g=$('g').style,abajo=d.caja&&d.caja.y+d.caja.height/2>innerHeight/2;g.display=d.globo?'flex':'none';g.top=abajo?'24px':'auto';g.bottom=abajo?'auto':'24px';$('g').firstElementChild.textContent=d.globo||''}'''


class Alto(Exception):
    """La receta no puede seguir. El mensaje se muestra tal cual a la persona."""


class Guia:
    def __init__(self, ruta, modo, salida=None, confio=False, perfil=None):
        self.ruta = pathlib.Path(ruta).resolve()
        try:
            self.r = json.loads(self.ruta.read_text(encoding='utf-8'))
        except ValueError as e:
            raise Alto(f'La receta tiene un error de formato: {e}') from None
        self.base, self.modo, self.salida, self.confio, self.perfil = self.ruta.parent, modo, salida, confio, perfil
        self.m = {**comun.MARCA, **self.r.get('marca', {})}
        self.ver, self.graba = modo in ('ejecutar', 'guiar'), modo == 'grabar'
        self.x, self.y, self.lista, self.fichas, self.franja = 900, 500, [], [], None
        self.dir = pathlib.Path(tempfile.mkdtemp(prefix='guia-'))
        self.pasos = self.r['pasos']
        self.total = sum(not p.get('oculto') for p in self.pasos)
        self.valida()

    # ---- antes de partir ----
    def valida(self):
        for i, p in enumerate(self.pasos, 1):
            if not p.get('oculto') and not p.get('texto'):
                raise Alto(f'Al paso {i} le falta "texto": es lo que lee la persona.')
            for a in p.get('acciones', []) + p.get('demo', []):
                if a[0] not in ACCIONES:
                    raise Alto(f'El paso {i} usa la acción "{a[0]}", que no existe. Disponibles: {", ".join(ACCIONES)}.')
        progs = [' '.join(p['programa']) for p in self.pasos if p.get('programa')]
        if progs and not self.confio:
            print('Esta receta ejecuta programas en tu computador:\n  ' + '\n  '.join(progs))
            if not sys.stdin.isatty() or input('¿Los reconoces y quieres seguir? (si/no) ').strip().lower() not in ('si', 'sí', 's'):
                raise Alto('No se ejecutó nada. Usa --confio cuando hayas leído la receta.')

    def pone(self, t):
        for k, v in {'sitio': getattr(self, 'sitio', ''), 'python': sys.executable, 'carpeta': str(self.base), **self.r.get('datos', {})}.items():
            t = t.replace('{' + k + '}', str(v))
        return t

    # ---- ejecución ----
    def corre(self):
        from playwright.sync_api import sync_playwright
        if self.r.get('carpeta'):
            raiz = self.base / self.r['carpeta']; raiz.mkdir(parents=True, exist_ok=True)
            class Servidor(http.server.SimpleHTTPRequestHandler):
                def log_message(s, *a): pass
                def end_headers(s): s.send_header('Cache-Control', 'no-store'); super().end_headers()
            srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Servidor, directory=str(raiz)))
            threading.Thread(target=srv.serve_forever, daemon=True).start(); self.sitio = f'http://localhost:{srv.server_port}'
        with sync_playwright() as self.pw:
            op = dict(locale='es-CL', timezone_id='America/Santiago', viewport={'width': ANCHO, 'height': ALTO})
            if self.ver and self.perfil:
                cx = self.pw.chromium.launch_persistent_context(str(self.perfil), headless=False, **op); nav = cx
            else:
                nav = self.pw.chromium.launch(headless=not self.ver, args=['--lang=es-CL']); cx = nav.new_context(device_scale_factor=1 if self.ver else ESCALA, **op)
            self.g = cx.pages[0] if cx.pages else cx.new_page(); self.g.set_default_timeout(9000)
            cx.on('page', self._pestana)
            if self.graba:
                self.pie = nav.new_context(viewport={'width': ANCHO, 'height': ALTO + FRANJA}, device_scale_factor=ESCALA).new_page()
                self._tarjeta(self.r['titulo'], self.r.get('frase', ''), 2.6)
            n = 0
            try:
                for i, p in enumerate(self.pasos, 1):
                    n += not p.get('oculto')
                    try:
                        self.paso(n, p)
                    except Alto:
                        raise
                    except Exception as e:
                        foto = pathlib.Path(self.salida or 'guia').with_name('paso-con-error.png'); self.g.screenshot(path=str(foto))
                        raise Alto(f'El paso {i} no funcionó: "{p.get("texto", "preparación")}".\n  Motivo: {str(e).splitlines()[0][:200]}\n  Mira cómo quedó la pantalla en {foto}') from None
                    if not p.get('oculto'): print(f'  {n}/{self.total}  {p["texto"]}')
                if self.graba:
                    c = self.r.get('cierre', {}); self._tarjeta(c.get('titulo', self.r['titulo']), c.get('frase', ''), 3.2); self._arma()
            finally:
                nav.close(); shutil.rmtree(self.dir, ignore_errors=True)
        print('Listo: todos los pasos funcionaron.')

    def paso(self, n, p):
        self.n, self.p = n, p
        if self.graba and not p.get('oculto'):
            self.pie.set_content(f'''<!DOCTYPE html><meta charset="utf-8"><style>{comun.estilo(self.m)}#t{{gap:22px;font-size:27px}}#t span{{flex:none;background:{self.m['acento']};color:{self.m['fondo']};border-radius:8px;padding:6px 14px;font-size:22px}}</style><div id="t"><span>{n} de {self.total}</span>{html.escape(p['texto'])}</div>''')
            self.pie.wait_for_timeout(120); self.franja = self._png(self.pie.screenshot(clip={'x': 0, 'y': 0, 'width': ANCHO, 'height': FRANJA}))
        if p.get('programa'): self._programa(p)
        if p.get('tabla'): self._tabla(p)
        if p.get('abre'):
            self.g.goto(self.pone(p['abre'])); self._espera(p.get('pausa', .8))
        if p.get('acciones'):
            if self.modo == 'guiar':
                for a in p['acciones']:
                    if a[0] == 'pdf': self.pdf(self.pone(a[1]))
                self._tu_turno(p, [(a[0], a[1], self.pone(str(a[2])) if len(a) > 2 else '') for a in p['acciones'] if a[0] in ('toca', 'escribe', 'elige', 'adjunta', 'marca')])
            else:
                for a in p['acciones']: ACCIONES[a[0]](self, *[self.pone(v) if isinstance(v, str) else v for v in a[1:]])
        if p.get('decide'): self._decide(p); p = {**p, 'senala': None, '_foto': self.graba}
        if p.get('senala'): self._senala(p['senala'], p.get('mira', 2.4))
        elif self.graba and not p.get('oculto'): self._espera(p.get('mira', 1.6))
        if p.get('comprueba'): self.g.locator(self.pone(p['comprueba'])).first.wait_for()
        if self.graba and not p.get('oculto') and not p.get('_foto'): self._ficha(p)
        self._capa()

    def _decide(self, p):
        """Aquí manda la persona. El programa nunca toca el botón final en un sitio real."""
        if self.ver:
            return self._tu_turno(p, [('', p['senala'], '')] if p.get('senala') else [], p['decide'])
        if p.get('senala'): self._senala(p['senala'], 2.6)
        if self.graba: self._ficha(p)
        if p.get('demo'):
            if not LOCAL.match(self.g.url): raise Alto('Los pasos "demo" solo funcionan en páginas de ejemplo de tu computador.')
            for a in p['demo']: ACCIONES[a[0]](self, *[self.pone(v) if isinstance(v, str) else v for v in a[1:]])
        else:
            raise Alto(f'Hasta aquí llega la revisión: el paso "{p["texto"]}" lo decides tú.')

    def _tu_turno(self, p, objetivos, texto=None):
        """Marca lo que hay que hacer y espera. Un enlace o botón avanza solo cuando cambia la página; lo demás, con Seguir."""
        for tipo, o, valor in objetivos or [('', p.get('senala'), '')]:
            url, sigue = self.g.url, False
            pide = texto or {'toca': 'Haz clic aquí.', 'escribe': f'Escribe: {valor}', 'elige': f'Elige: {valor}', 'marca': 'Marca esta casilla.', 'adjunta': f'Adjunta el archivo {valor}.'}.get(tipo, p['texto'])
            while not sigue:
                if self.g.is_closed(): raise Alto('Se cerró la ventana. La tarea quedó hasta aquí.')
                try:
                    if tipo == 'toca' and self.g.url != url: break
                    caja = self._caja(o) if o and self.g.locator(self.pone(o)).count() else None
                    self._capa(caja=caja, globo=pide, cursor=False)
                    sigue = self.g.evaluate("()=>{const h=document.getElementById('__guia');const s=h&&h.dataset.sigue==='si';if(s)delete h.dataset.sigue;return s}")
                except Alto: raise
                except Exception: pass  # la página está cambiando: se vuelve a mirar
                self.g.wait_for_timeout(250)

    # ---- acciones ----
    def ve(self, sel, seg=.45):
        l = self.g.locator(sel).first; l.wait_for(); b = l.bounding_box()
        if b['y'] < 4 or b['y'] + min(b['height'], 60) > ALTO - 6:
            l.evaluate("e=>e.scrollIntoView({block:'center'})"); self.g.wait_for_timeout(80); self._cuadro(.2); b = l.bounding_box()
        x, y, x0, y0 = b['x'] + b['width'] * .55, b['y'] + b['height'] * .55, self.x, self.y
        k = max(5, round(seg * 25)) if self.graba or self.ver else 1
        for i in range(1, k + 1):
            t = i / k; e = t * t * (3 - 2 * t); self.x, self.y = x0 + (x - x0) * e, y0 + (y - y0) * e; self._capa(); self._cuadro(.04)
        return l
    def toca(self, sel, luego=.6):
        l = self.ve(sel); self._capa(clic=True); self._cuadro(.12); self._capa(); l.click(); self.g.wait_for_timeout(200); self._espera(luego)
    def escribe(self, sel, texto, luego=.4):
        l = self.g.locator(sel).first
        if l.get_attribute('type') == 'password': raise Alto('Las claves las escribe la persona. Usa un paso con "decide".')
        self.ve(sel, .3); l.click(); l.fill(''); trozo = max(2, len(texto) // 34)
        for i in range(0, len(texto), trozo): self.g.keyboard.type(texto[i:i + trozo]); self._capa(); self._cuadro(.05)
        self._espera(luego)
    def elige(self, sel, valor): self.ve(sel, .3).select_option(valor); self._espera(.5)
    def marca(self, sel): self.ve(sel, .3).check(); self._espera(.4)
    def adjunta(self, sel, archivo):
        ruta = (self.base / archivo).resolve()
        if not ruta.is_file(): raise Alto(f'No encuentro el archivo {archivo}.')
        self.ve(sel, .3).set_input_files(str(ruta)); self._espera(.7)
    def baja(self, px, seg=1):
        y0, k = self.g.evaluate('scrollY'), max(1, round(seg * 25))
        for i in range(1, k + 1): t = i / k; self.g.evaluate(f'scrollTo({{top:{y0 + px * t * t * (3 - 2 * t)},behavior:"instant"}})'); self._capa(); self._cuadro(.04)
    def pdf(self, archivo):
        """Guarda la página que se está viendo como PDF, lista para adjuntar."""
        ruta = self.base / archivo; ruta.parent.mkdir(parents=True, exist_ok=True); b = self.pw.chromium.launch(); g = b.new_page(); g.goto(self.g.url); g.pdf(path=str(ruta), format='Letter', print_background=True); b.close()

    # ---- programas y tablas ----
    def _programa(self, p):
        orden = [self.pone(a) for a in p['programa']]
        try:
            r = subprocess.run(orden, cwd=self.base / p.get('en', '.'), capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=p.get('limite', 120), env={**os.environ, 'PYTHONIOENCODING': 'utf-8'})
        except FileNotFoundError: raise Alto(f'No encuentro el programa {orden[0]}.') from None
        except subprocess.TimeoutExpired: raise Alto(f'El programa del paso "{p.get("texto", "")}" tardó demasiado.') from None
        t = (r.stdout + ('\n' + r.stderr if r.returncode or p.get('con_registro') else '')).replace(str(self.base), '.').replace(str(pathlib.Path.home()), '~')
        if r.returncode: raise Alto(f'El programa del paso "{p.get("texto", "preparación")}" terminó con un error:\n{t[-600:]}')
        if p.get('contiene') and p['contiene'] not in t: raise Alto(f'El programa terminó, pero no apareció "{p["contiene"]}".')
        if p.get('oculto'): return
        lineas = t.strip().splitlines()[:p.get('lineas', 22)]; ver = p.get('muestra') or ' '.join(p['programa'])
        self.g.goto('about:blank'); self.g.set_content(f'''<!DOCTYPE html><meta charset="utf-8"><title>Programa</title><style>body{{margin:0;background:#0f1a2b;color:#dfe7f2;font:21px/1.55 ui-monospace,Consolas,"DejaVu Sans Mono",monospace;padding:34px 44px}}b{{color:{self.m['acento']};font-weight:600}}pre{{margin:18px 0 0;white-space:pre-wrap;font:inherit;font-size:19px}}</style><b id="q"></b><pre id="s"></pre>''')
        paso = max(1, len(ver) // 26)
        for i in range(paso, len(ver) + paso, paso): self.g.evaluate('t=>{q.textContent="> "+t}', ver[:i]); self._cuadro(.05, False)
        self._espera(.4, False)
        for i in range(1, len(lineas) + 1): self.g.evaluate('t=>{s.textContent=t}', '\n'.join(lineas[:i])); self._cuadro(.09, False)
        self._ultimo_cursor = False

    def _tabla(self, p):
        with open(self.base / p['tabla'], encoding='utf-8-sig', newline='') as f:
            t = f.read(); filas = list(csv.DictReader(io.StringIO(t), delimiter=max(';,\t', key=t.split('\n')[0].count)))
        cols = p.get('columnas') or list(filas[0]); e = lambda v: html.escape(str(v or ''))
        self.g.goto('about:blank'); self.g.set_content(f'''<!DOCTYPE html><html lang="es"><meta charset="utf-8"><title>Tabla</title><style>body{{margin:0;padding:40px 48px;font:18px/1.45 system-ui,sans-serif;color:#14263f;background:#fff}}h1{{font-size:27px;margin:0 0 20px}}table{{border-collapse:collapse;width:100%}}th,td{{text-align:left;padding:12px 14px 12px 0;border-bottom:1px solid #d5dde8;vertical-align:top}}th{{color:#4b5d78;font-size:16px}}</style><h1>{len(filas)} filas en {e(pathlib.Path(p['tabla']).name)}</h1><table><tr>{''.join(f'<th>{e(c).capitalize()}</th>' for c in cols)}</tr>{''.join('<tr>' + ''.join(f'<td>{e(x.get(c))}</td>' for c in cols) + '</tr>' for x in filas[:p.get('filas', 9)])}</table></html>''')
        self._espera(.4, False)

    # ---- cámara ----
    def _pestana(self, g):
        self.g = g; g.set_default_timeout(9000)
    def _caja(self, sel):
        l = self.g.locator(self.pone(sel)).first; b = l.bounding_box(timeout=4000)
        if b and (b['y'] < 0 or b['y'] + b['height'] > ALTO):
            l.evaluate("e=>e.scrollIntoView({block:'center'})"); self.g.wait_for_timeout(120); b = l.bounding_box()
        return b
    def _senala(self, sel, seg):
        c = self._caja(sel); self._capa(caja=c, cursor=False); self.g.wait_for_timeout(120)
        if self.ver: time.sleep(min(seg, 1.6))
        else: self._cuadro(seg)
    def _capa(self, caja=None, globo=None, clic=False, cursor=True):
        if self.g.url == 'about:blank' and not caja: return
        try: self.g.evaluate(CAPA, {'x': self.x, 'y': self.y, 'caja': caja, 'globo': globo, 'clic': clic, 'cursor': cursor, 'acento': self.m['acento'], 'fondo': self.m['fondo']})
        except Exception:
            if self.graba: raise
    def _espera(self, seg, capa=True):
        self.g.wait_for_load_state(); self.g.wait_for_timeout(120)
        if capa: self._capa()
        if self.ver: time.sleep(min(seg, 1.2))
        self._cuadro(seg)
    def _png(self, b):
        from PIL import Image
        return Image.open(io.BytesIO(b)).convert('RGB')
    def _cuadro(self, dura, capa=True):
        if not self.graba or self.p.get('oculto'): return
        if self.lista and self._revisado != self.g.url or dura > .2: self._vigila()
        from PIL import Image
        a = self._png(self.g.screenshot()); q = Image.new('RGB', (a.width, a.height + self.franja.height)); q.paste(a, (0, 0)); q.paste(self.franja, (0, a.height))
        r = self.dir / f'{len(self.lista):05d}.png'; q.save(r, compress_level=1); self.lista.append((r, dura)); self._ultima = a
    _revisado = None
    def _vigila(self):
        """Detiene la grabación si en pantalla aparece algo que parece un dato privado."""
        t = self.g.evaluate("()=>document.body.innerText+'\\n'+[...document.querySelectorAll('input:not([type=password]),textarea')].map(e=>e.value).join('\\n')"); self._revisado = self.g.url
        ok = [x.lower() for x in self.r.get('permitidos', [])] + ['example.com', 'example.org']
        for que, pat in PRIVADO.items():
            for x in re.finditer(pat, t):
                if not any(o in x.group(0).lower() for o in ok): raise Alto(f'Detuve la grabación: en el paso {self.n} se ve {que}. Usa datos inventados o agrégalo a "permitidos" si es público.')
    def _ficha(self, p):
        b = io.BytesIO(); self._ultima.resize((1200, 675)).save(b, 'WEBP', quality=80, method=6)
        self.fichas.append({'texto': p['texto'], 'nota': p.get('nota', ''), 'orden': (p.get('muestra') or '') if p.get('programa') else '', 'decide': p.get('decide', ''), 'foto': base64.b64encode(b.getvalue()).decode()})
    def _tarjeta(self, t, f, seg):
        self.pie.set_content(comun.panel('cierre', self.m, t, f)); self.pie.wait_for_timeout(200); r = self.dir / f'{len(self.lista):05d}.png'; self.pie.screenshot(path=str(r)); self.lista.append((r, seg))
    def _arma(self):
        s = pathlib.Path(self.salida); s.parent.mkdir(parents=True, exist_ok=True); l = self.dir / 'lista.txt'
        l.write_text(''.join(f"file '{r.as_posix()}'\nduration {d}\n" for r, d in self.lista) + f"file '{self.lista[-1][0].as_posix()}'\n")
        mp4 = s.with_suffix('.mp4'); comun.ff('-f', 'concat', '-safe', 0, '-i', l, '-vf', 'fps=25,scale=1600:-2:flags=lanczos', '-crf', 25, *comun.H264, mp4)
        if self.r.get('gif', True): comun.gif(mp4, s.with_suffix('.gif'), ancho=880, fps=8)
        comun.hoja(mp4, s.with_name(s.name + '-hoja.png'), 24); s.with_suffix('.html').write_text(pagina(self.r, self.m, self.fichas), encoding='utf-8')
        print(f'{mp4}: {comun.duracion(mp4):.0f} s, {mp4.stat().st_size // 1024} KB. La guía con capturas quedó en {s.with_suffix(".html").name}.\nMira {s.name}-hoja.png completa antes de compartir.')


def pagina(r, m, fichas):
    """La guía como página: una captura por paso, con avance que se guarda en el navegador."""
    e = html.escape; letra = base64.b64encode(comun.FUENTE.read_bytes()).decode()
    pasos = ''.join(f'''<li id="p{i}"><div class="q"><h2>{e(f['texto'])}</h2>{f"<p>{e(f['nota'])}</p>" if f['nota'] else ''}{f"<code>{e(f['orden'])}</code>" if f['orden'] else ''}{f"<p class='tu'><strong>Decides tú.</strong> {e(f['decide'])}</p>" if f['decide'] else ''}<label><input type="checkbox"> Hecho</label></div><img src="data:image/webp;base64,{f['foto']}" width="1200" height="675" alt="Pantalla del paso {i}: {e(f['texto'], True)}" loading="lazy"></li>''' for i, f in enumerate(fichas, 1))
    return f'''<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(r['titulo'])}</title><style>
@font-face{{font-family:S;src:url(data:font/woff2;base64,{letra});font-weight:200 900;font-stretch:75% 125%}}*{{box-sizing:border-box}}body{{margin:0;font:18px/1.55 S,system-ui,sans-serif;color:#14263f;background:#fff}}
header{{background:{m['fondo']};color:#fff;padding:56px 24px 44px}}header>div,main{{max-width:1080px;margin:auto}}h1{{font-size:clamp(34px,6vw,58px);line-height:1.05;letter-spacing:-.02em;margin:0;font-weight:820;text-wrap:balance}}header p{{max-width:38em;margin:18px 0 0;color:#dbe4f0}}
#avance{{height:8px;border-radius:4px;background:#ffffff2e;margin-top:30px;overflow:hidden}}#avance i{{display:block;height:100%;width:0;background:{m['acento']};transition:width .25s}}#cuenta{{margin-top:10px;font-weight:600;color:#fff}}
ol{{list-style:none;margin:0;padding:0 24px;counter-reset:p}}li{{counter-increment:p;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.7fr);gap:34px;padding:40px 0;border-bottom:1px solid #d5dde8;align-items:start}}
h2{{font-size:24px;line-height:1.25;margin:0;font-weight:720}}h2::before{{content:counter(p) ". "}}.q p{{margin:12px 0 0;color:#3d4f69}}code{{display:block;margin-top:14px;background:#0f1a2b;color:#dfe7f2;padding:12px 14px;border-radius:8px;font-size:15px;overflow-wrap:anywhere}}
.q .tu{{background:#fdf3dc;color:#14263f;padding:14px 16px;border-radius:8px}}label{{display:inline-flex;gap:10px;align-items:center;margin-top:14px;min-height:44px;font-weight:600;cursor:pointer}}input{{width:22px;height:22px;accent-color:{m['fondo']}}}:focus-visible{{outline:3px solid {m['acento']};outline-offset:3px}}
img{{width:100%;height:auto;border:1px solid #d5dde8;border-radius:10px;display:block}}li.ok img{{opacity:.45}}footer{{max-width:1080px;margin:auto;padding:30px 24px 60px;color:#4b5d78;font-size:16px}}@media(max-width:760px){{li{{grid-template-columns:1fr;gap:20px}}}}@media(prefers-reduced-motion:reduce){{*{{transition:none!important}}}}@media print{{li{{break-inside:avoid}}label,#avance,#cuenta{{display:none}}}}
</style></head><body><header><div><h1>{e(r['titulo'])}</h1><p>{e(r.get('frase', ''))}</p><div id="avance"><i></i></div><div id="cuenta" role="status"></div></div></header><main><ol>{pasos}</ol></main><footer>{e(r.get('aviso', ''))}</footer><script>
const c=[...document.querySelectorAll('input')],k='guia:'+document.title;let g=[];try{{g=JSON.parse(localStorage.getItem(k))||[]}}catch(e){{}}
function p(){{const n=c.filter(x=>x.checked).length;document.querySelector('#avance i').style.width=n/c.length*100+'%';document.getElementById('cuenta').textContent=n===c.length?'Terminaste todos los pasos':n+' de '+c.length+' pasos hechos';c.forEach(x=>x.closest('li').classList.toggle('ok',x.checked));try{{localStorage.setItem(k,JSON.stringify(c.map(x=>x.checked)))}}catch(e){{}}}}
c.forEach((x,i)=>{{x.checked=!!g[i];x.addEventListener('change',p)}});p()</script></body></html>'''


ACCIONES = {'toca': Guia.toca, 'escribe': Guia.escribe, 'elige': Guia.elige, 'marca': Guia.marca, 'adjunta': Guia.adjunta, 'baja': Guia.baja, 've': Guia.ve, 'pdf': Guia.pdf, 'espera': lambda s, seg: s._espera(seg)}

if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('receta'); a.add_argument('modo', choices=['revisar', 'ejecutar', 'guiar', 'grabar']); a.add_argument('salida', nargs='?'); a.add_argument('--confio', action='store_true'); a.add_argument('--perfil')
    o = a.parse_args()
    if o.modo == 'grabar' and not o.salida: a.error('indica dónde dejar el video, por ejemplo salida/demo')
    if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    try: Guia(o.receta, o.modo, o.salida, o.confio, o.perfil).corre()
    except Alto as e: sys.exit(f'\nMe detuve. {e}')
