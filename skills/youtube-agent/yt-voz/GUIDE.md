---
name: yt-voz
description: >-
  Crear, actualizar o revisar el perfil de voz (voice.md) del creador a partir de sus propios
  videos, charlas o audios. Úsalo antes de escribir el primer guion, cuando el creador entrega
  grabaciones nuevas, o cuando dice "esto no suena a mí".
---

# yt-voz

Sin perfil de voz, todo lo demás suena a otra persona. Este modo lo construye con evidencia, no con
adjetivos.

## Dónde vive el perfil

1. Busca primero lo que ya exista, en este orden: instrucciones del proyecto, archivos adjuntos,
   `~/.claude/youtube/voice.md`, un documento en Google Drive llamado "Perfil de voz", Notion.
2. Si existe, léelo completo y trabaja sobre él. Nunca lo reemplaces sin mostrar qué cambia.
3. Si no existe, constrúyelo (abajo). La plantilla vacía está en `templates/voice.md`.

## Construirlo desde grabaciones

1. **Pide entre 3 y 5 muestras** y de qué tipo son. Lo ideal es mezclar registros: una con guion
   (clase, cápsula), una espontánea (live, entrevista, audio largo de WhatsApp) y una del formato
   que vamos a producir (short, reel).
2. **Transcribe** con Descript (`transcribe_audio_video` con `language: "es"`, sin etiquetas de
   hablante si habla una sola persona). Acepta enlaces de Google Drive. Si los archivos están en
   una carpeta, lista la carpeta con la herramienta de Drive y transcribe solo las muestras
   elegidas: cada minuto transcrito gasta del saldo de Descript del creador.
3. **Extrae rasgos con cita textual.** Por cada rasgo, una frase real que lo pruebe. Busca:
   - cómo abre y cómo cierra
   - estructuras que repite ("no es X, es Y", listas de tres, preguntas)
   - muletillas y expresiones propias (incluidos chilenismos o regionalismos)
   - trato (tú, usted, ustedes) y nivel de formalidad
   - de dónde saca autoridad: datos, casos, fuentes, experiencia propia
   - ritmo: largo promedio de frase, pausas, velocidad (palabras por minuto si hay tiempos)
4. **Separa registros.** Si una muestra es leída y otra espontánea, anota en qué se diferencian.
   El registro con guion suele ser más formal que el que funciona en redes.
5. **Escribe el perfil** con estas secciones: A quién le hablo · Cómo hablo de verdad · Palabras
   que nunca uso · Palabras y frases que sí uso · Lo que no voy a afirmar · Mi formato · Ajustes
   para formatos cortos. Las frases van entre comillas: `vozcheck.py` las lee de ahí.
6. **Deja las decisiones abiertas como preguntas**, no como supuestos: trato en redes, público,
   si aparece en cámara, si usa garabatos.

## Guardarlo para que no se pierda

El archivo local se borra con la sesión. Al terminar:
- guarda una copia en `~/.claude/youtube/voice.md` para esta sesión
- ofrece guardarlo como documento privado en Google Drive (`create_file` con
  `contentMimeType: text/markdown`, que lo convierte en Google Doc) y entrega el enlace
- recomienda pegarlo en las instrucciones del Proyecto de Claude donde trabaja el canal

## Revisar un guion contra el perfil

```bash
python3 ../yt-script/vozcheck.py guion.txt --formato short   # o reel, historia, largo
```

Reporta palabras prohibidas, mezcla de trato, frases de más de 20 palabras, saludo al inicio en
formato corto, cifras que necesitan fuente, duración contra el formato y frases propias presentes.

## La regla

Un perfil se actualiza con cada grabación nueva que el creador entregue. Cuando llegue una muestra
espontánea, compárala con el perfil y propone los cambios uno por uno.
