---
name: yt-postproduccion
description: >-
  Edición y terminación del video en Descript: importar, limpiar audio, cortar silencios,
  muletillas y retomas, subtítulos, formato vertical, recursos visuales, música, corrección de
  color y exportación para YouTube, Shorts y Reels. Úsalo para "edita mi grabación", "ponle
  subtítulos", "déjalo vertical", "mejora el audio", "corrige el color" o cuando llega una
  grabación nueva.
---

# yt-postproduccion

`yt-edit` dice **qué cortar** (lista de cortes desde la transcripción). Este modo **lo ejecuta** en
Descript y termina el video. Agent Underlord es el editor con IA de Descript: así se llama en la
app y así hay que nombrarlo ante el creador.

## Flujo

1. **Importar.** `import_media` con el enlace de Drive o subida directa, `language: "es"`, y
   `add_compositions` para que quede en la línea de tiempo. Para vertical, crea la composición en
   1080 × 1920. Muestra siempre el `project_url`.
2. **Diagnóstico.** Exporta la transcripción en SRT (`export_transcript`) y corre:

   ```bash
   python3 ../yt-edit/deadair.py transcripcion.srt
   ```

   Da silencios, retomas, muletillas sueltas y el conteo de muletillas dentro de frases.
3. **Limpieza con Agent Underlord** (`prompt_project_agent`), en una sola instrucción clara:
   - aplicar Studio Sound al audio de voz
   - quitar muletillas en español (eh, em, este, o sea, bueno, cachai) y silencios largos,
     dejando respiraciones naturales (pausas de 0.3-0.4 s)
   - quitar retomas y dejar la última toma completa de cada bloque
   - si se leyó con teleprompter, aplicar Eye Contact
   Pide que no borre pausas dramáticas marcadas en el guion.
4. **Revisión del creador.** Antes de terminar, entrega el enlace y pide visto bueno del corte.
   Lo que se cortó no se recupera sin rehacer.
5. **Terminación:**
   - **Subtítulos** quemados en Shorts y Reels (la mayoría los ve sin sonido): 1 o 2 líneas, fuente
     legible de la marca, palabra clave resaltada en el color de acento, dentro de la zona segura
     (no en el 20 % inferior en vertical). Revisa nombres propios y tildes a mano.
   - **Recursos (B-roll):** cada `[EN PANTALLA: ...]` del guion se cubre con un plano B, una gráfica
     o una captura. Descript tiene banco de imágenes y videos de stock.
   - **Gráficas:** textos en pantalla con la tipografía de marca; para ilustraciones o fondos,
     `generate-image` de Canva; para animación por código, la skill `motion-reel`.
   - **Música:** de fondo a -25 / -30 dB bajo la voz, sin letra. Usa música con licencia (Biblioteca
     de audio de YouTube o la de Descript).
   - **Color:** 1) balance de blancos (piel natural), 2) exposición (rostro bien expuesto sin quemar
     blancos), 3) contraste y saturación suaves, 4) un mismo look para todo el canal. Si la cámara
     grabó en perfil plano (log), aplica primero el LUT de conversión.
   - **Ritmo de Shorts:** un cambio visual cada 2-4 segundos (corte, zoom suave, texto, plano B).
6. **Shorts desde un video largo:** `create_social_clips` con el brief completo (plataforma,
   duración, cantidad, criterio: momentos que se entienden solos) o primero `yt-shorts` para
   elegir los momentos y reescribir la primera línea de cada uno.
7. **Exportar:** `publish_project` entrega enlaces de descarga. YouTube largo: 16:9, 1080p o 4K.
   Shorts y Reels: 9:16, 1080 × 1920, hasta 3 minutos. Para pasar la edición a otro programa
   (Premiere, DaVinci Resolve, Final Cut): `export_timeline`.

## Lo que entregas

- enlace del proyecto en Descript y, al final, enlace de descarga
- lista de lo que se hizo (cortes, segundos quitados, efectos)
- lo que queda por decidir por el creador

## La regla

No publiques en ninguna plataforma. Descript prepara el archivo; subirlo es decisión del creador.
Termina con: **¿lo dejamos así o lo cambiamos?**
