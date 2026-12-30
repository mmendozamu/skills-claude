---
name: yt-marca
description: >-
  Identidad visual del canal: paleta de colores, tipografías, estilo de miniaturas, rótulos,
  subtítulos, intro y cierre, banner, foto de perfil y kit de marca en Canva. Úsalo para "define
  la identidad de mi canal", "colores para mi marca", "qué tipografía uso", "banner de YouTube" o
  cuando las piezas se ven todas distintas entre sí.
---

# yt-marca

Una marca visual sirve para que alguien reconozca tu video en el feed antes de leer tu nombre.
Tres decisiones bien tomadas valen más que un manual de cuarenta páginas.

## Las tres decisiones

1. **Paleta:** 1 color dominante (fondos), 1 de acento (texto y detalles, el que se recuerda),
   1 neutro claro y 1 neutro oscuro. Escríbelos en hexadecimal.
   - Pruébalos con `python3 ../yt-miniatura/contraste.py --paleta ...`: el acento tiene que pasar
     4.5:1 sobre el dominante.
   - Deriva la paleta del posicionamiento, no del gusto: confianza y rigor (azules profundos,
     verdes petróleo), energía emprendedora (amarillo, naranja), territorio (colores del lugar).
2. **Tipografía:** una de impacto para miniaturas y títulos, una legible para subtítulos y textos
   largos (Inter, Montserrat, Source Sans 3). Máximo dos familias en todo el canal.
3. **Firma visual:** un elemento que se repite: una franja de color, un marco, la posición del
   rostro, un ícono propio. Se usa igual en miniaturas, portadas y rótulos.

## Piezas del canal

| Pieza | Medida | Nota |
|---|---|---|
| Banner | 2048 × 1152 mín. | lo importante dentro del área segura central de 1235 × 338 |
| Foto de perfil | 800 × 800 | se ve en círculo y muy chica: rostro cercano, fondo de color plano |
| Marca de agua | 150 × 150 | aparece en la esquina del video; un ícono simple |
| Rótulo (lower third) | 1920 × 1080 transparente | nombre + rol, en el tercio inferior izquierdo |
| Subtítulos | en el editor | fuente legible, 2 líneas máx., caja o borde para contraste |

## Cómo trabajarlo

1. Lee el perfil de voz: la identidad visual tiene que sonar igual que la voz (si la voz es serena
   y basada en evidencia, la marca no puede gritar).
2. Revisa 5 canales del nicho (`yt-viral` o `watch-video`) y anota sus colores: elige una paleta
   que se distinga de ellos.
3. Propón **dos rutas** de identidad con paleta, tipografías y un ejemplo de miniatura cada una.
4. Con la ruta elegida:
   - en Canva, revisa si existe kit de marca (`list-brand-kits`); si no, entrega los valores para
     que el creador lo cree en Canva (Marca → Kit de marca)
   - la skill `theme-factory` sirve para aplicar el mismo tema a presentaciones, documentos y
     páginas
   - genera el banner y la foto de perfil con `create-design`
5. Deja todo en una ficha de marca de una página y guárdala junto al perfil de voz (Drive).

## Intro y cierre

- Intro de marca: 2 segundos o nada. En Shorts y Reels, nunca: el gancho va primero.
- Cierre: pantalla final de 5 a 20 segundos con un video sugerido (YouTube permite elementos
  finales en esos últimos segundos). Una sola acción.
- Motion graphics (logo animado, rótulos animados, títulos cinéticos): la skill `motion-reel`
  produce animación desde código; Descript permite rótulos y animaciones simples en la edición.

## La regla

Consistencia antes que creatividad. Cambia la identidad solo con una razón medible (CTR bajo
sostenido, cambio de público), nunca porque te aburriste de verla.
