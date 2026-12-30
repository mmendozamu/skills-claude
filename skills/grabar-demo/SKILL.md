---
name: grabar-demo
description: Graba una app web funcionando o edita una grabación de pantalla para mostrarla en público, con textos por escena, acercamientos y datos privados tapados. Úsala al pedir un video demo, un GIF para GitHub, "capturas en movimiento" o al recibir una grabación de pantalla que hay que cortar, resumir o proteger.
---

# Grabar demo

Convierte una app en un video corto que cualquiera entienda sin sonido. Tiene dos caminos:

| Tienes | Usa |
|---|---|
| Una app web que puedes abrir (carpeta, localhost o dirección pública) | `scripts/grabar.py` |
| Una grabación de pantalla ya hecha | `scripts/editar.py` |

Los dos entregan un MP4 de 1600 px sin audio, un GIF opcional y una hoja de contacto para revisar.

## Instalar

Necesita Python 3.9 o superior, ffmpeg y Playwright. Pruébalo con `python3 ejemplos/prueba.py`.

```bash
pip install playwright && playwright install chromium
# ffmpeg: en Windows "winget install Gyan.FFmpeg", en Mac "brew install ffmpeg", en Linux "apt install ffmpeg"
```

## Antes de grabar

1. **Usa datos inventados.** Personas, empresas, RUT, correos y montos. Si la app trae datos reales, haz una copia y reemplázalos; difuminar es el último recurso.
2. **Escribe el guion:** 4 a 6 escenas, cada una con un beneficio y una frase de hasta 60 caracteres. Total: 25 a 40 segundos.
3. **Graba solo lo que funciona.** Si es una demostración simplificada o una recreación, dilo en el texto.

## Grabar una app

```python
import sys; sys.path.insert(0, 'RUTA_DE_ESTA_SKILL/scripts')
from grabar import Grabacion

marca = {'fondo': '#14263f', 'acento': '#dda538', 'pie': 'mipagina.cl'}
with Grabacion('mi-app/', 'salida/mi-app', titulo='Mi app', frase='Para qué sirve.', marca=marca) as t:
    t.di('Busca un producto y lo encuentra al instante.')
    t.toca('#buscar'); t.escribe('pan'); t.espera(2)
    t.baja(400)
```

| Acción | Qué hace |
|---|---|
| `di(texto)` | Cambia la frase de abajo |
| `toca(selector)` / `ve(selector)` | Lleva el cursor y hace clic / solo lo lleva |
| `escribe(texto)`, `tecla('Enter')`, `elige(selector, valor)` | Teclado y listas |
| `baja(px, seg, dentro=selector)` | Desplaza la página o un panel |
| `tapa(selector, ...)` | Desenfoca datos |
| `espera(seg)`, `js(codigo)` | Pausa / ejecuta algo dentro de la app |

`guion_inicial` ejecuta JavaScript antes de cargar, útil para dejar datos de ejemplo en `localStorage`. Los juegos o animaciones deben avanzar cuadro a cuadro desde `js(...)`, porque la captura no es en tiempo real.

## Editar una grabación

1. Mírala completa: `python3 scripts/editar.py --mirar video.mp4 hoja.png 6` (un cuadro cada 6 segundos, con su tiempo).
2. Anota **qué no puede salir**: claves y PIN, nombres, RUT, correos, teléfonos, direcciones, carpetas personales, pestañas del navegador, notificaciones, errores y rutas con el nombre de usuario.
3. Prefiere **cortar** el tramo o **acercar** la imagen para dejarlo fuera. Usa `tapar` cuando el dato comparte cuadro con lo que quieres mostrar.
4. Escribe el guion y ejecútalo: `python3 scripts/editar.py guion.json salida/demo`. Hay uno en `ejemplos/guion.json`.

`recorte` y `tapar` son `[x, y, ancho, alto]` en píxeles del original. Con ancho/alto de 16:9 el recorte llena la pantalla.

## Revisar, siempre

Abre la hoja de contacto y mira **todos** los cuadros a buen tamaño. Pregunta de control: si un cliente pausa aquí, ¿ve algo que no debía? Si hay un `tapar`, revisa también el inicio y el final de esa escena, porque el contenido pudo moverse.

No publiques el video ni lo subas a ninguna parte sin que la persona lo pida.
