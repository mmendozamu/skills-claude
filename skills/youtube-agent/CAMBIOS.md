# Cambios respecto del original (youtube-agent-skill de Jake Schincariol, MIT)

## Versión 2.0 (diciembre 2026) — adaptación de Marcelo Mendoza

**Scripts adaptados al español**
- Módulo nuevo `comun/lengua.py`: detección de idioma, palabras con tilde y eñe, palabras vacías en español.
- `hookscore.py`: léxico español para las cinco propiedades, salida en español, fórmulas con nombre en español.
- `hooks.json`: `nombre_es`, `match_es` y `ejemplo_es` en las 21 fórmulas.
- `title.py`: corregido el corte de palabras con tilde; palabras vacías y vagas en español; respeta siglas (PYME, CORFO).
- `deadair.py`: muletillas en español y chilenas; conteo de muletillas dentro de frases; retomas detectadas con 4 palabras.
- `chapters.py` y `swipe.py`: palabras clave y clasificación en español.

**Scripts nuevos**
- `yt-script/vozcheck.py`: revisa un guion contra el perfil de voz.
- `yt-miniatura/contraste.py`: contraste WCAG para miniaturas, portadas y paleta.

**Modos nuevos**
- `yt-voz`, `yt-produccion`, `yt-miniatura`, `yt-marca`, `yt-postproduccion`, `yt-multiplataforma`.
- `referencias/herramientas.md`: qué conector o skill usar en cada etapa (Descript, Canva, Drive, Gamma, motion-reel, etc.).
- `templates/voice.md` en español, compatible con `vozcheck.py`.
