---
name: yt-multiplataforma
description: >-
  Convertir una pieza de YouTube en contenido para Instagram (Reels, carrusel, publicación e
  historias) y otras redes, con la misma voz. Úsalo para "pásalo a Instagram", "hazme el reel",
  "texto para el post", "carrusel", "historias", "reutiliza este video" o al terminar cualquier
  video de YouTube.
---

# yt-multiplataforma

Se graba una vez y se publica en varias partes. Cada plataforma pide su propio formato, pero la voz
es una sola: lee siempre el perfil de voz antes de escribir.

## La cascada

Un video largo de YouTube produce:
1. **2 a 4 Shorts/Reels** (`yt-shorts` para elegir momentos, `create_social_clips` de Descript
   para cortarlos). El mismo archivo vertical sirve en YouTube Shorts e Instagram Reels.
2. **1 carrusel** de Instagram con la idea central en 6 a 8 láminas.
3. **1 secuencia de historias** de 3 a 5 pantallas que lleve al Reel o al video.
4. **1 publicación de texto** para LinkedIn si el tema es profesional.

## Reels (Instagram)

- Mismo guion que el Short; hasta 3 minutos, pero lo que retiene está bajo 60 segundos.
- Portada: 1080 × 1920 con el texto dentro del centro 3:4 (así se ve en la grilla del perfil).
- **Texto de la publicación:** la primera línea es el gancho (lo que se ve antes de "más"),
  después 2 o 3 líneas de valor y una sola pregunta o acción. 3 a 5 hashtags específicos del
  tema y del lugar, no genéricos.
- Subtítulos quemados siempre.

## Carrusel

- Lámina 1: el gancho (misma lógica que la miniatura: 1 idea, pocas palabras, alto contraste).
- Láminas 2 a 7: un paso o una idea por lámina, frase corta y grande.
- Última: resumen + una acción (guardar, comentar, compartir).
- 1080 × 1350 (4:5). Producción en Canva con `create-design` ("Instagram Post (Portrait)") y el kit
  de marca; texto con la tipografía de la marca.

## Historias

- 3 a 5 pantallas, 1080 × 1920; deja libres unos 250 px arriba y abajo (ahí van los controles).
- Estructura: pregunta o encuesta → dato o idea → adelanto del Reel → enlace o "ve el último post".
- Usa stickers de interacción (encuesta, pregunta, cuestionario): dan señales y respuestas reales
  para el próximo guion.

## Herramientas

- Textos de redes: la skill `marketing:content-creation` (o `marketing:draft-content`) con el
  perfil de voz como contexto obligatorio; revisa el resultado con
  `python3 ../yt-script/vozcheck.py --texto "..." --formato reel`.
- `humanizer` para quitar el tono de texto generado por IA de cualquier copia.
- `marketing:brand-review` para revisar contra la marca antes de entregar.
- Diseño: Canva (`create-design`, `generate-image`) o `canvas-design`.
- Calendario: `yt-plan` arma la semana; puede quedar como base de datos en Notion o eventos en
  Google Calendar si el creador lo pide.

## La regla

Nada se publica desde aquí. Si hay un conector de Instagram conectado, sirve para leer y responder
mensajes y comentarios, y cada envío lo aprueba el creador. Entrega cada pieza en un bloque listo para
copiar y termina con: **¿lo dejamos así o lo cambiamos?**
