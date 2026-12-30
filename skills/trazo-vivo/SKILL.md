---
name: trazo-vivo
description: Convierte la foto de un dibujo hecho a mano (de un niño, un bosquejo, un garabato) en dibujo digital vectorial, cuento ilustrado y corto animado con música, usando los trazos originales sin redibujarlos. Úsala siempre que alguien suba un dibujo y pida digitalizarlo, colorearlo, darle vida, animarlo, hacer un cuento, un video o personajes con él, aunque no nombre la skill. También para animar bocetos o mascotas dibujadas a mano para talleres o marcas. No es para editar videos ya grabados ni para retocar fotos de personas.
---

# Trazo Vivo

Del papel al corto animado, conservando la mano de quien dibujó.

**La idea que manda:** los trazos son los originales. Se limpian, se colorean y se mueven, pero no se redibujan ni se "corrigen". Un ojo chueco o una línea abierta es justo lo que hace que la familia reconozca el dibujo. Todo lo que se agregue (fondos, lápiz, caminos) debe verse como acompañamiento.

## Qué entregar
Haz lo que pidieron, no todo siempre:
- **Digitalizar:** `dibujo_color.png` y `dibujo_trazo.svg`.
- **Cuento:** lee `references/cuento.md`.
- **Corto animado:** MP4 con música. Lee `references/guion.md` antes de escribir escenas.

Si falta saber quién es cada personaje, pregúntalo una vez. Si ya lo dijeron, empieza.

## Paso 1. Mirar antes de tocar
Observa qué hay de verdad: quién es grande o chico, quién está encerrado, qué líneas conectan, qué figuras no tienen nombre. La historia sale de ahí. Es una lectura para inventar un cuento, no una interpretación psicológica: no concluyas nada sobre el niño ni su familia. Marca como suposición lo que no puedas leer bien, sobre todo los nombres.

## Paso 2. Digitalizar
Trabaja en una carpeta del proyecto. `S` es la carpeta de esta skill.
```bash
bash $S/scripts/instalar.sh
python3 $S/scripts/digitalizar.py foto.jpg salida/                  # crea salida/mapa.png con coordenadas
python3 $S/scripts/digitalizar.py foto.jpg salida/ personajes.json  # separa personajes
```
1. Mira `salida/mapa.png` (tinta detectada en azul). Si faltan líneas, baja `umbral` (24 → 16); si hay manchas, súbelo. Si asoma la mesa, usa `recorte`. Si quedan puntos de cuaderno, sube `min_punto`.
2. Escribe `personajes.json` con un `contorno` por personaje, leído en el mapa. El contorno debe rodear los trazos y dejar fuera nombres y vecinos. El formato está al inicio de `digitalizar.py`.
3. Mira `salida/personajes.png` y ajusta contornos hasta que cada uno quede limpio. Vale la pena: los errores de aquí se repiten en todas las escenas.

`color` crea una mancha aproximada; agrega `rellenos` a mano para caras o formas cóncavas. Da a cada personaje un color propio y mantenlo siempre, porque así se le reconoce cuando aparece chiquito.

Límite conocido: cada personaje queda de un solo color de tinta (`tinta`), y "todo" usa la tinta general. Para dibujos pintados con muchos colores, dilo y ofrece recolorear.

## Paso 3. Animar
```bash
cp $S/assets/plantilla_corto.py corto.py
export TRAZO_VIVO=$S/scripts
python3 corto.py muestras   # hoja de contacto
python3 corto.py final      # MP4 con sonido
```
La plantilla corre tal cual; reemplaza sus escenas. Cada escena es `f(c, t, b)` y va en `ESC` con su duración. Lee las funciones en `scripts/motor.py`:

| Para | Usa |
|---|---|
| Personaje que se dibuja solo con el lápiz | `dibujarse` |
| Saltar, aplastar, estirar | `saltar` |
| Mecerse, girar, flotar | `poner` con `rot`, `sx`, `sy` según `math.sin(t)` |
| Caminos que avanzan y personajes que los siguen | `curva`, `linea`, `en` |
| Aparecer con rebote / movimiento suave | `pop` / `ease(lin(t,a,b))` |
| Sorpresa, clima, noche | `destello`, `lluvia`, `estrellas`, `burbuja` |
| Texto | `texto`, `frase` |

Pasa siempre `b` a los personajes, porque da el temblor de animación hecha a mano; `(b+i)%3` evita que tiemblen todos igual. Usa posiciones relativas a `W` y `H`.

**Revisa antes de renderizar.** Pon en `muestras` los momentos con más cosas en pantalla, los inicios de escena (+0,25 s) y los finales. Busca texto tapado, personajes cortados y colores que se pierden en el fondo. Al cambiar una escena ya renderizada, usa `renderizar(..., solo=[i, i+1])`, porque la transición vive en la escena siguiente.

## Paso 4. Sonido
En `sonido.py`, `Pista` crea música y efectos sincronizados con los segundos del guion. Calcula los tiempos con `inicios(ESC)`. Baja a `notas` sueltas en el momento triste y usa `acorde` en el clímax.

No uses voz sintética robótica: rompe el encanto. Ofrece que la familia grabe audios en el celular; pásalos a WAV con `ffmpeg -i audio.m4a voz.wav` y agrégalos con `p.voz('voz.wav', segundo)`, que baja la música sola.

No puedes escuchar el resultado: dilo y pide que lo revisen con volumen.

## Paso 5. Verificar y entregar
Comprueba duración y pistas con `ffprobe`, extrae unos cuadros del MP4 final y míralos. Entrega con pocas líneas: qué es, qué de la historia salió del dibujo, qué supusiste y un siguiente paso.

## Cuidado con los niños
Es material de familia. No publiques ni compartas nada sin que lo pidan, no agregues apellidos, edad, colegio ni dirección, y sugiere quitar los nombres si el video se va a subir a redes.

Si dibujaron un personaje conocido (de películas, juegos o series), digitaliza el dibujo si quieren, pero propón un personaje original para el cuento y el corto.
