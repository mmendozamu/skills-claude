"""Graba una app web funcionando, cuadro a cuadro, con cursor visible y un texto por escena.

    from grabar import Grabacion
    with Grabacion('carpeta_o_url', 'salida/demo', titulo='Mi app', frase='Para qué sirve') as t:
        t.di('Escribe el producto y aparece al instante.')
        t.toca('#buscar'); t.escribe('pan'); t.espera(2)

Como cada cuadro se captura por separado, el video queda fluido aunque el equipo sea lento.
"""
import functools, http.server, pathlib, shutil, sys, tempfile, threading
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import comun

CURSOR = '<div id="o"></div><svg id="c" viewBox="0 0 24 24"><path d="M4 2l15 11.5-6.8.9L16 22l-3 1.4-3.7-7.7L4 20z" fill="#111" stroke="#fff" stroke-width="1.6"/></svg>'

class Grabacion:
    def __init__(self, origen, salida, titulo='', frase='', pagina='', marca=None, quitar_animaciones=True,
                 estilo_extra='', guion_inicial='', con_gif=True, calidad=25, zona='America/Santiago', idioma='es-CL'):
        self.m = {**comun.MARCA, **(marca or {})}
        self.origen, self.salida, self.titulo, self.frase, self.pagina = str(origen), pathlib.Path(salida), titulo, frase, pagina
        self.quitar, self.extra, self.inicial, self.con_gif, self.calidad = quitar_animaciones, estilo_extra, guion_inicial, con_gif, calidad
        self.zona, self.idioma, self.lista, self.x, self.y = zona, idioma, [], 900, 560

    def __enter__(self):
        from playwright.sync_api import sync_playwright
        self.dir = pathlib.Path(tempfile.mkdtemp(prefix='demo-'))
        if self.origen.startswith(('http://', 'https://')):
            url = self.origen
        else:
            class Servidor(http.server.SimpleHTTPRequestHandler):
                def log_message(s, *a): pass
            self.srv = http.server.ThreadingHTTPServer(('localhost', 0), functools.partial(Servidor, directory=self.origen))
            threading.Thread(target=self.srv.serve_forever, daemon=True).start()
            url = f'http://localhost:{self.srv.server_port}/{self.pagina}'
        self.pw = sync_playwright().start()
        self.nav = self.pw.chromium.launch()
        cx = self.nav.new_context(locale=self.idioma, timezone_id=self.zona, viewport={'width': 1280, 'height': 800}, device_scale_factor=1.25, bypass_csp=True)
        if self.inicial: cx.add_init_script(self.inicial)
        self.g = cx.new_page(); self.g.set_default_timeout(9000)
        self.g.on('pageerror', lambda e: print('Aviso, error en la página:', str(e)[:200]))
        estudio = f'''<!DOCTYPE html><meta charset="utf-8"><style>{comun.estilo(self.m)}body{{width:1280px;height:800px}}iframe{{display:block;width:1280px;height:720px;border:0;background:#fff}}
#c{{pointer-events:none;position:fixed;left:0;top:0;width:30px;z-index:9;filter:drop-shadow(0 2px 3px rgba(0,0,0,.45))}}#o{{pointer-events:none;position:fixed;width:46px;height:46px;margin:-23px;border-radius:50%;border:4px solid {self.m['acento']};opacity:0;z-index:8}}#f{{display:none}}</style>
<iframe id="a"></iframe><div id="t"></div>{CURSOR}<div id="f"><b></b><p></p><i></i></div>'''
        # la página de grabación se sirve desde el mismo origen para poder mirar dentro del marco
        raiz = url.split('/', 3); base = '/'.join(raiz[:3]) + '/__estudio__'
        cx.route(base, lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body=estudio))
        self.g.goto(base); self.g.evaluate("u=>{document.getElementById('a').src=u}", url)
        self.f = self.g.frame_locator('#a'); self.f.locator('body').wait_for(); self.m_ = self.g.frames[1]
        self.m_.wait_for_load_state(); self.g.wait_for_timeout(1000)
        css = '::-webkit-scrollbar{display:none}html{scroll-behavior:auto!important}' + self.extra
        if self.quitar: css += '*,*::before,*::after{transition:none!important;animation:none!important;caret-color:transparent!important}'
        self.m_.add_style_tag(content=css); self._pos()
        return self

    def __exit__(self, tipo, valor, tb):
        try:
            if tipo is None:
                if self.titulo: self._cierre()
                self._arma()
        finally:
            self.nav.close(); self.pw.stop(); shutil.rmtree(self.dir, ignore_errors=True)
            if hasattr(self, 'srv'): self.srv.shutdown()

    # ---- acciones del guion ----
    def di(self, texto): self.g.evaluate("t=>{document.getElementById('t').textContent=t}", texto)
    def espera(self, seg): self.g.wait_for_timeout(120); self._cuadro(seg)
    def js(self, codigo, *a): return self.m_.evaluate(codigo, *a)
    def tapa(self, *selectores):
        """Desenfoca datos sensibles. Usa selectores CSS."""
        self.m_.add_style_tag(content=','.join(selectores) + '{filter:blur(9px)!important}')
    def ve(self, sel, seg=.5):
        l = self.f.locator(sel).first; b = l.bounding_box()
        if b['y'] < 4 or b['y'] + min(b['height'], 60) > 716:
            l.evaluate("e=>e.scrollIntoView({block:'center'})"); self.g.wait_for_timeout(80); self._cuadro(.25); b = l.bounding_box()
        x, y, x0, y0, k = b['x'] + b['width'] * .55, b['y'] + b['height'] * .55, self.x, self.y, max(6, round(seg * 25))
        for i in range(1, k + 1):
            e = self._suave(i / k); self.x, self.y = x0 + (x - x0) * e, y0 + (y - y0) * e; self._pos(); self._cuadro(.04)
        return l
    def toca(self, sel, seg=.5, luego=.6):
        l = self.ve(sel, seg)
        self.g.evaluate("([x,y])=>{const o=document.getElementById('o').style;o.left=x+'px';o.top=y+'px';o.opacity=1}", [self.x, self.y]); self._cuadro(.12)
        l.click(); self.g.evaluate("document.getElementById('o').style.opacity=0"); self.g.wait_for_timeout(180); self._cuadro(luego)
    def escribe(self, texto, paso=2, cada=.07):
        for i in range(0, len(texto), paso): self.g.keyboard.type(texto[i:i + paso]); self._cuadro(cada)
    def elige(self, sel, valor, luego=.8): self.ve(sel); self.f.locator(sel).first.select_option(valor); self.espera(luego)
    def tecla(self, nombre, luego=.4): self.g.keyboard.press(nombre); self.espera(luego)
    def baja(self, px, seg=1, dentro=None):
        """Desplaza con suavidad. `dentro` es el selector del panel que se mueve, si no es la página."""
        q = f"document.querySelector({dentro!r})" if dentro else 'document.scrollingElement'
        y0, k = self.js(f'{q}.scrollTop'), max(1, round(seg * 25))
        for i in range(1, k + 1): self.js(f'{q}.scrollTop={y0 + px * self._suave(i / k)}'); self._cuadro(.04)

    # ---- interno ----
    _suave = staticmethod(lambda t: t * t * (3 - 2 * t))
    def _pos(self): self.g.evaluate("([x,y])=>{document.getElementById('c').style.transform=`translate(${x}px,${y}px)`}", [self.x, self.y])
    def _cuadro(self, dura): r = self.dir / f'{len(self.lista):05d}.png'; self.g.screenshot(path=str(r)); self.lista.append((r, dura))
    def _cierre(self):
        self.g.evaluate("([a,b,c])=>{const f=document.getElementById('f');f.style.display='flex';f.children[0].textContent=a;f.children[1].textContent=b;f.children[2].textContent=c;document.getElementById('c').style.display='none'}", [self.titulo, self.frase, self.m['pie']])
        self.espera(3.2)
    def _arma(self):
        self.salida.parent.mkdir(parents=True, exist_ok=True); l = self.dir / 'lista.txt'
        l.write_text(''.join(f"file '{r.as_posix()}'\nduration {d}\n" for r, d in self.lista) + f"file '{self.lista[-1][0].as_posix()}'\n")
        mp4 = self.salida.with_suffix('.mp4')
        comun.ff('-f', 'concat', '-safe', 0, '-i', l, '-vf', 'fps=25,scale=1600:-2:flags=lanczos', '-crf', self.calidad, *comun.H264, mp4)
        if self.con_gif: comun.gif(mp4, self.salida.with_suffix('.gif'))
        comun.hoja(mp4, self.salida.with_name(self.salida.name + '-hoja.png'))
        print(f'{mp4}: {comun.duracion(mp4):.0f} s, {mp4.stat().st_size // 1024} KB. Mira la hoja de contacto antes de publicar.')
