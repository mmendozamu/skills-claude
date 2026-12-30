"""Prueba de extremo a extremo: graba una app mínima y luego edita ese mismo video. Deja todo en ./salida-prueba"""
import json, pathlib, subprocess, sys, tempfile
AQUI = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(AQUI / 'scripts'))
from grabar import Grabacion

SALIDA = pathlib.Path('salida-prueba'); SALIDA.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as d:
    pathlib.Path(d, 'index.html').write_text("""<!DOCTYPE html><html lang="es"><meta charset="utf-8"><style>body{font:26px system-ui;padding:60px}input,button{font:inherit;padding:12px}</style>
<h1>Lista de compras</h1><input id="q" placeholder="Producto"> <button id="b">Agregar</button><ul id="l"></ul><p class="dato">Cliente: Persona Inventada</p>
<script>b.onclick=()=>{const i=document.createElement('li');i.textContent=q.value;l.append(i);q.value=''}</script></html>""", encoding='utf-8')
    with Grabacion(d, SALIDA / 'demo', titulo='Lista de compras', frase='Una prueba de la skill grabar-demo.') as t:
        t.tapa('.dato'); t.di('Escribes un producto.'); t.toca('#q'); t.escribe('Pan amasado')
        t.di('Y queda en la lista.'); t.toca('#b'); t.espera(1.5)
g = SALIDA / 'guion.json'
g.write_text(json.dumps({'fuente': str(SALIDA / 'demo.mp4'), 'escenas': [{'de': .5, 'a': 3, 'recorte': [0, 0, 960, 540], 'tapar': [[60, 60, 400, 80]], 'texto': 'Edición de prueba.'}], 'cierre': {'titulo': 'Funciona'}}), encoding='utf-8')
subprocess.run([sys.executable, str(AQUI / 'scripts' / 'editar.py'), str(g), str(SALIDA / 'editado')], check=True)
print('Todo bien. Revisa la carpeta salida-prueba.')
