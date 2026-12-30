---
name: youtube-agent
description: 'Estudio completo para un canal de YouTube y su versión en Instagram, de la idea a la publicación, en la voz del creador. Úsala siempre que haya que hacer cualquier parte de un video: perfil de voz desde sus grabaciones, qué funciona en el nicho, ganchos y guiones, título y miniatura, diseño en Canva, identidad visual (colores, tipografía, banner), plan de grabación con iluminación de estudio, audio y cámara, edición en Descript (muletillas, subtítulos, vertical, color), Shorts y Reels, carruseles e historias, descripción, capítulos, retención, comentarios, calendario o auditoría del canal. Actívala con frases como "guion para YouTube", "hazme un short", "diseña la miniatura", "cómo me ilumino", "edita mi grabación", "pásalo a Instagram", "por qué dejan de verme" o con cualquier comando /yt- (yt-script, yt-miniatura, yt-produccion, yt-postproduccion, yt-voz, yt-marca, yt-multiplataforma y los demás). No publica nada por sí sola.'
---

# youtube-agent

Diecisiete modos de trabajo para producir un canal de YouTube e Instagram completo: voz, guion,
diseño, rodaje, edición, distribución y análisis. Parte de
[youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill), de Jake Schincariol
(licencia MIT, ver `LICENSE`). Esta versión agrega seis modos de producción audiovisual, dos scripts
nuevos y adapta los seis scripts originales al español.

## Cómo usarla

1. Identifica la etapa en el flujo de abajo y elige el modo en la tabla.
2. Lee el `GUIDE.md` del modo completo antes de responder. Lee solo los que necesites.
3. Ejecuta los scripts desde la carpeta de su modo, sin moverlos (se buscan entre sí con rutas
   relativas; usan Python 3 sin dependencias). Con archivos de terceros, usa `python3 -I`.
4. Cuando una guía mencione `/yt-algo`, es otro modo de esta tabla.
5. Para saber qué conector o skill usar en cada tarea (Descript, Canva, Drive, Gamma,
   `motion-reel`, `canvas-design`, `marketing:content-creation`, etc.), lee
   `referencias/herramientas.md`.
6. Responde en el idioma del creador. Las guías originales están en inglés; las nuevas, en español.

## El flujo, de la idea a la publicación

```
VOZ ──> IDEA ──> GUION ──> EMPAQUE ──> RODAJE ──> EDICIÓN ──> DISTRIBUCIÓN ──> ANÁLISIS
yt-voz  yt-viral yt-script yt-package  yt-produccion yt-edit   yt-shorts       yt-retention
        yt-plan            yt-miniatura               yt-postproduccion        yt-comment
                           yt-marca                   yt-chapters  yt-seo      yt-audit
                                                                   yt-multiplataforma
```

Si el creador pide "hazme un video" sin más, recorre el flujo en orden y detente a pedir visto
bueno al cerrar guion, empaque, corte de edición y piezas finales.

## Los modos

| Modo | Para qué | Guía | Script |
| --- | --- | --- | --- |
| `/yt-voz` | Perfil de voz desde grabaciones reales | `yt-voz/GUIDE.md` | `vozcheck.py` |
| `/yt-viral` | Qué destaca en el nicho | `yt-viral/GUIDE.md` | `swipe.py` |
| `/yt-plan` | Plan semanal o mensual realista | `yt-plan/GUIDE.md` | |
| `/yt-script` | Gancho y guion completo | `yt-script/GUIDE.md` | `hookscore.py`, `vozcheck.py` |
| `/yt-package` | Título y texto de miniatura como pareja | `yt-package/GUIDE.md` | `title.py` |
| `/yt-miniatura` | Diseño de miniatura y portadas en Canva | `yt-miniatura/GUIDE.md` | `contraste.py` |
| `/yt-marca` | Identidad visual del canal | `yt-marca/GUIDE.md` | `contraste.py` |
| `/yt-produccion` | Luz, audio, cámara, plan de rodaje | `yt-produccion/GUIDE.md` | |
| `/yt-edit` | Lista de cortes desde la transcripción | `yt-edit/GUIDE.md` | `deadair.py` |
| `/yt-postproduccion` | Edición y terminación en Descript | `yt-postproduccion/GUIDE.md` | usa `deadair.py` |
| `/yt-chapters` | Capítulos válidos para YouTube | `yt-chapters/GUIDE.md` | `chapters.py` |
| `/yt-shorts` | Shorts dentro de un video largo | `yt-shorts/GUIDE.md` | usa `yt-script` |
| `/yt-multiplataforma` | Reels, carrusel, historias, LinkedIn | `yt-multiplataforma/GUIDE.md` | usa `vozcheck.py` |
| `/yt-seo` | Descripción, etiquetas y búsquedas | `yt-seo/GUIDE.md` | |
| `/yt-retention` | Dónde se va la audiencia | `yt-retention/GUIDE.md` | `retention.py` |
| `/yt-comment` | Clasificar y responder comentarios | `yt-comment/GUIDE.md` | |
| `/yt-audit` | Auditoría que termina en un solo arreglo | `yt-audit/GUIDE.md` | usa dos |

## Los scripts en español

Los scripts detectan el idioma solos (fuerza con `--lang es`). Hablan español, leen tildes y eñes,
y usan palabras vacías y léxico en español:

- **`hookscore.py`**: puntúa en español las cinco propiedades (especificidad, te habla, lo que está
  en juego, curiosidad, brevedad) y clasifica con los nombres en español de las 21 fórmulas
  (`hooks.json` trae `nombre_es`, `match_es` y `ejemplo_es`). Es una señal para revisar, no una
  predicción. Los ejemplos de `hooks.json` son ilustrativos: nunca copies sus cifras.
- **`vozcheck.py`** (nuevo): revisa un guion contra el perfil de voz: palabras prohibidas, mezcla
  de tú y ustedes, frases largas, saludo al inicio en formato corto, cifras sin fuente, duración y
  frases propias. Córrelo sobre todo guion antes de entregarlo.
- **`title.py`**: en español no confunde "no", "es", "de" con palabras repetidas y respeta siglas
  como PYME o CORFO.
- **`deadair.py`**: reconoce muletillas en español, incluidas las chilenas (eh, este, o sea, bueno,
  igual, cachai, po), y cuenta las que van dentro de frases para quitarlas en Descript.
- **`chapters.py`**: palabras clave en español; los títulos siguen siendo un borrador a reescribir.
- **`swipe.py`**: clasifica títulos en español con las fórmulas en español.
- **`contraste.py`** (nuevo): contraste WCAG de los colores de miniaturas, portadas y marca.
- **`retention.py`**: funciona igual en cualquier idioma.

## La voz del creador

Ningún texto se escribe sin el perfil de voz.

1. Búscalo en este orden: instrucciones del proyecto, adjuntos, `~/.claude/youtube/voice.md`,
   Google Drive (documento "Perfil de voz"), Notion.
2. Si existe en Drive o en el proyecto y no en `~/.claude/youtube/voice.md`, copia su texto ahí
   para que lo lean los scripts.
3. Si no existe, usa `/yt-voz`. Si el creador no quiere hacerlo ahora, avanza y avisa que el tono
   es una aproximación.
4. En formatos cortos aplica la sección "Ajustes para formatos cortos" del perfil.

## Reglas

- **No inventes cifras, resultados, casos ni fuentes.** Pide el dato o escribe la línea sin él.
  `vozcheck.py` lista cada cifra para confirmarla.
- **Un puntaje es una señal para revisar**, nunca una promesa de vistas.
- **No generes con IA el rostro ni la voz de una persona real.** Usa fotos y grabaciones del creador.
- **Solo datos públicos de YouTube.** Nunca pidas contraseñas ni entres a la cuenta.
- **Avisa antes de gastar saldo** (minutos de Descript, créditos de Canva, Firecrawl o Apify) en
  procesos grandes.
- **Entrega siempre los enlaces** de los proyectos de Descript y diseños de Canva.
- **No publiques ni envíes nada.** Termina con un bloque listo para copiar y la pregunta:
  ¿lo dejamos así o lo cambiamos?
