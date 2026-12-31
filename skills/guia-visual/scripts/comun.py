"""Piezas compartidas: textos, cierre, cuadros y armado del video con ffmpeg."""
import base64, html, os, pathlib, shutil, subprocess, sys
AQUI = pathlib.Path(__file__).resolve().parent.parent
FUENTE = AQUI / 'assets' / 'mona-sans.woff2'
MARCA = {'fondo': '#14263f', 'acento': '#dda538', 'texto': '#ffffff', 'pie': ''}

def exige(programa):
    if not shutil.which(programa):
        sys.exit(f'Falta {programa}. Revisa la sección "Instalar" del SKILL.md.')

def estilo(m):
    f = base64.b64encode(FUENTE.read_bytes()).decode()
    return f'''@font-face{{font-family:S;src:url(data:font/woff2;base64,{f});font-weight:200 900;font-stretch:75% 125%}}
*{{margin:0;box-sizing:border-box}}body{{overflow:hidden;background:{m['fondo']};color:{m['texto']};font-family:S,system-ui,sans-serif}}
#t{{height:80px;display:flex;align-items:center;padding:0 40px;font-size:29px;font-weight:700;border-top:4px solid {m['acento']};background:{m['fondo']}}}
#f{{position:fixed;inset:0;background:{m['fondo']};flex-direction:column;justify-content:center;padding:0 110px;z-index:10;border-left:22px solid {m['acento']}}}
#f b{{font-size:82px;font-weight:850;font-stretch:115%;line-height:1.02;letter-spacing:-.02em}}#f p{{font-size:34px;margin-top:26px;max-width:26em;line-height:1.35}}#f i{{font-style:normal;font-size:24px;margin-top:48px;opacity:.85}}'''

def panel(tipo, m, titulo='', frase=''):
    e = html.escape
    if tipo == 'texto':
        return f'<!DOCTYPE html><meta charset="utf-8"><style>{estilo(m)}</style><div id="t">{e(titulo)}</div>'
    return f'<!DOCTYPE html><meta charset="utf-8"><style>{estilo(m)}</style><div id="f" style="display:flex"><b>{e(titulo)}</b><p>{e(frase)}</p><i>{e(m["pie"])}</i></div>'

def ff(*a):
    exige('ffmpeg')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', *map(str, a)], check=True)

def duracion(video):
    exige('ffprobe')
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(video)], capture_output=True, text=True, check=True).stdout)

H264 = ['-c:v', 'libx264', '-preset', 'slow', '-tune', 'animation', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-map_metadata', '-1', '-an']

def hoja(video, salida, n=12):
    """Hoja de contacto: n cuadros repartidos. Hay que mirarla antes de publicar."""
    ff('-i', video, '-vf', f'fps={n}/{duracion(video)},scale=620:-1,tile=4x{-(-n // 4)}:padding=6', '-frames:v', 1, salida)

def gif(video, salida, ancho=960, fps=10, colores=128, hasta=None):
    corte = ['-t', hasta] if hasta else []
    ff(*corte, '-i', video, '-vf', f'fps={fps},scale={ancho}:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors={colores}:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle', '-loop', 0, salida)

def portada(video, segundo, salida, ancho=1200):
    ff('-ss', segundo, '-i', video, '-frames:v', 1, '-vf', f'scale={ancho}:-1:flags=lanczos', '-c:v', 'libwebp', '-quality', 82, salida)
