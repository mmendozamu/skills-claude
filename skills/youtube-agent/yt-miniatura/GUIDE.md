---
name: yt-miniatura
description: >-
  Diseñar la miniatura de YouTube y la portada de Shorts y Reels: composición, rostro y emoción,
  texto, tipografía, color y contraste, y producción en Canva. Úsalo para "hazme la miniatura",
  "portada del reel", "diseña el thumbnail", "mi miniatura no llama la atención" o después de
  cerrar título y texto con yt-package.
---

# yt-miniatura

`yt-package` decide **qué dicen** el título y la miniatura juntos. Este modo decide **cómo se ve**
la miniatura y la produce.

## Antes de diseñar

1. Ten cerrada la pareja título + texto de miniatura (`yt-package`, `title.py`). La miniatura dice
   lo que el título no dice.
2. Lee la identidad visual (`yt-marca`): paleta, tipografías, kit de marca en Canva. Si no existe,
   usa una propuesta provisional y avísalo.
3. Pide una foto real del creador si va rostro (expresión acorde a la idea). No generes con IA la
   cara de una persona real.

## Composición (en este orden de importancia)

1. **Un solo foco.** Una cara, un objeto o un contraste antes/después. Si hay que explicarla, falla.
2. **Rostro con emoción legible** que ocupe un tercio del cuadro, mirando al texto o a cámara.
3. **Texto de 1 a 3 palabras**, nunca el título repetido. Grande: que se lea con la miniatura al
   tamaño de una uña.
4. **Contraste de valor** (claro sobre oscuro o al revés) antes que contraste de color.
5. **Zona libre abajo a la derecha:** ahí YouTube pone la duración del video.
6. **Regla de tercios:** cara en un tercio, texto en el opuesto.
7. Prueba de los 3 segundos: mírala chica entre otras miniaturas del nicho. ¿Se entiende y se
   distingue?

## Tipografía

- Una familia para miniaturas, gruesa y condensada o geométrica: Anton, Bebas Neue, Montserrat
  Black/ExtraBold, Archivo Black, Poppins Black (todas gratuitas en Google Fonts y disponibles en
  Canva).
- Máximo dos pesos. Mayúsculas para 1 a 3 palabras.
- Borde o sombra paralela (6-10 px a 1280 px de ancho) cuando el fondo es foto.
- Español: revisa que la fuente tenga tildes y eñe bien dibujadas antes de elegirla.

## Color

- Regla 60-30-10: 60 % fondo, 30 % sujeto, 10 % acento (el texto o un detalle).
- Un acento de la paleta de marca repetido en todas las miniaturas crea reconocimiento en el feed.
- Revisa cada pareja texto/fondo:

```bash
python3 contraste.py "#FFD23F" "#1B2A41"           # una pareja
python3 contraste.py --paleta "#FFD23F" "#1B2A41" "#EE4266" "#FFFFFF"
```

  Bajo 4.5:1, cambia el color o agrega una franja sólida detrás del texto.

## Medidas

| Pieza | Tamaño | Notas |
|---|---|---|
| Miniatura YouTube | 1280 × 720 (16:9) | JPG o PNG; revisa en YouTube Studio el límite de peso vigente |
| Portada Short | 1080 × 1920 (9:16) | se elige un cuadro del video o se sube imagen según disponibilidad |
| Portada Reel | 1080 × 1920 | la grilla del perfil recorta al centro en 3:4: texto dentro de ese centro |
| Publicación feed IG | 1080 × 1350 (4:5) | |

## Producir en Canva

1. `list-brand-kits` para encontrar el kit de marca y usar su `brand_kit_id`.
2. Si hay foto del creador, súbela (`create-upload-url`) y pásala como referencia.
3. `create-design` con un brief completo: formato ("YouTube Thumbnail"), texto exacto, posición
   de rostro y texto, colores en hexadecimal, tipografía, emoción, zona libre abajo a la derecha.
4. Para fondos o ilustraciones sin persona real: `generate-image` con relación `LANDSCAPE_16_9`.
5. Pide **dos o tres variantes distintas de verdad** (otro foco, otra emoción, otro color), no tres
   tonos del mismo diseño. YouTube Studio permite probar varias miniaturas y elige la que logra más
   tiempo de visualización ("Probar y comparar", donde esté disponible).
6. `export-design` en PNG y entrega el enlace.

Alternativas sin Canva: la skill `canvas-design` (composición en PNG/PDF) o `algorithmic-art`
(fondos generativos con identidad propia).

## Lo que entregas

- 2 o 3 variantes con una línea de por qué cada una es distinta
- el contraste medido de cada pareja de colores
- el enlace a Canva o el PNG exportado

Nada se publica desde aquí. Termina con: **¿la dejamos así o la cambiamos?**
