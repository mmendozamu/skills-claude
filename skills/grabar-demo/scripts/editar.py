"""Edita una grabación de pantalla según un guion JSON: corta, acerca, tapa datos y pone textos.

    python3 editar.py guion.json salida/demo
    python3 editar.py --mirar grabacion.mp4 hoja.png 6     # un cuadro cada 6 segundos, con su tiempo

Escena: {"de": 18, "a": 21, "recorte": [x, y, ancho, alto], "tapar": [[x, y, ancho, alto]], "texto": "..."}
Las medidas van en píxeles del video original. El audio siempre se elimina.
"""
import json, pathlib, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import comun

def mirar(video, salida, cada=6):
    n = max(1, int(comun.duracion(video) // cada)); alto = -(-n // 5)
    comun.ff('-i', video, '-vf', f"fps=1/{cada}:round=down,scale=560:-1,drawtext=text='%{{pts\\:hms}}':x=8:y=8:fontsize=26:fontcolor=red:box=1,tile=5x{alto + 1}:padding=4", '-frames:v', 1, salida)

def editar(guion, salida):
    from playwright.sync_api import sync_playwright
    g = json.loads(pathlib.Path(guion).read_text(encoding='utf-8')); m = {**comun.MARCA, **g.get('marca', {})}
    salida = pathlib.Path(salida); salida.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); partes = []
        with sync_playwright() as p:
            n = p.chromium.launch(); pg = n.new_page(viewport={'width': 1280, 'height': 80}, device_scale_factor=1.25)
            for i, e in enumerate(g['escenas']):
                pg.set_content(comun.panel('texto', m, e.get('texto', ''))); pg.evaluate('document.fonts.ready'); pg.screenshot(path=str(t / f'{i}.png'))
            pg.set_viewport_size({'width': 1280, 'height': 800}); c = g.get('cierre')
            if c: pg.set_content(comun.panel('cierre', m, c['titulo'], c.get('frase', ''))); pg.evaluate('document.fonts.ready'); pg.screenshot(path=str(t / 'cierre.png'))
            n.close()
        for i, e in enumerate(g['escenas']):
            if e['a'] <= e['de']: sys.exit(f'Escena {i + 1}: "a" debe ser mayor que "de".')
            f, v = '', '0:v'
            for j, (x, y, w, h) in enumerate(e.get('tapar', [])):
                f += f'[{v}]split[u{j}][w{j}];[w{j}]crop={w}:{h}:{x}:{y},gblur=sigma=22:steps=3[b{j}];[u{j}][b{j}]overlay={x}:{y}[v{j}];'; v = f'v{j}'
            r = 'crop={2}:{3}:{0}:{1},'.format(*e['recorte']) if e.get('recorte') else ''
            f += f"[{v}]{r}scale=1600:900:force_original_aspect_ratio=decrease:flags=lanczos,pad=1600:900:(ow-iw)/2:(oh-ih)/2:color={m['fondo']},setsar=1,fps=25,pad=1600:1000[q];[q][1:v]overlay=0:900,setpts=PTS/{e.get('velocidad', 1)}[z]"
            s = t / f'p{i}.mp4'; partes.append(s)
            comun.ff('-ss', e['de'], '-t', e['a'] - e['de'], '-i', g['fuente'], '-i', t / f'{i}.png', '-filter_complex', f, '-map', '[z]', '-crf', 14, *comun.H264, s)
        if c:
            s = t / 'c.mp4'; partes.append(s); comun.ff('-loop', 1, '-t', 3.2, '-i', t / 'cierre.png', '-vf', 'scale=1600:1000,setsar=1,fps=25', '-crf', 14, *comun.H264, s)
        (t / 'l.txt').write_text(''.join(f"file '{s.as_posix()}'\n" for s in partes)); mp4 = salida.with_suffix('.mp4')
        comun.ff('-f', 'concat', '-safe', 0, '-i', t / 'l.txt', '-crf', g.get('calidad', 25), *comun.H264, mp4)
    if g.get('gif', False): comun.gif(mp4, salida.with_suffix('.gif'))
    comun.hoja(mp4, salida.with_name(salida.name + '-hoja.png'), 2 * len(g['escenas']) + 2)
    print(f'{mp4}: {comun.duracion(mp4):.0f} s, {mp4.stat().st_size // 1024} KB. Mira la hoja de contacto antes de publicar.')

if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) >= 3 and a[0] == '--mirar': mirar(a[1], a[2], float(a[3]) if len(a) > 3 else 6)
    elif len(a) == 2: editar(*a)
    else: sys.exit(__doc__)
