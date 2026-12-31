---
name: guia-visual
description: Convierte una tarea de varios pasos en una receta que ejecuta programas y páginas web a la vista, marca en pantalla qué hacer y entrega video y guía web. Úsala al pedir "guíame paso a paso", "automatiza esto y muéstrame", "graba cómo se hace", un manual con capturas, o un recorrido que una programas, sitios y artefactos.
---

# Guía visual

Una sola receta sirve para cuatro cosas: comprobar que la tarea funciona, ejecutarla, enseñarla y grabarla.

| Modo | Qué hace |
|---|---|
| `revisar` | Corre todo sin mostrarlo y dice en qué paso falla |
| `ejecutar` | Hace la tarea a la vista y se detiene donde decide la persona |
| `guiar` | No hace nada por ella: marca cada campo, le dice qué escribir y espera |
| `grabar` | Entrega un MP4, un GIF, una hoja de contacto y una guía web con una captura por paso |

## Reglas que no cambian

1. **La persona decide.** Ingresar con clave, pagar, enviar, publicar, aceptar condiciones o borrar van siempre en un paso `decide`. La guía nunca presiona esos botones en un sitio real.
2. **Las claves no pasan por la receta.** El motor se detiene si alguien intenta escribir en un campo de contraseña.
3. **Se graba con datos inventados.** La grabación se detiene si aparece un RUN, un correo, un teléfono o una llave. Lo que sea público se agrega a `permitidos`. Los nombres y direcciones no los detecta: revísalos tú.
4. **Una receta ejecuta programas.** Lee la de otra persona completa antes de usar `--confio`.
5. **Respeta las condiciones de cada sitio.** Si prohíbe programas, como LinkedIn, no uses `ejecutar`: prepara los textos y que la persona los pegue. No evites bloqueos ni CAPTCHA.

## Instalar y probar

Necesita Python 3.10 o superior y ffmpeg.

```bash
pip install playwright pillow requests beautifulsoup4 && playwright install chromium
python scripts/guia.py ejemplos/empleo/receta.json revisar
python scripts/guia.py ejemplos/empleo/receta.json grabar salida/demo
```

El ejemplo crea un portal de mentira, extrae sus ofertas, elige las que calzan, arma una carta y un tablero, y completa la postulación.

## 1. Entender la tarea

Pregunta solo lo que cambie la receta: qué resultado se espera, quién la va a usar y qué pasos requieren su decisión. Haz el recorrido una vez y anota cada pantalla, su dirección y lo que confirma que resultó.

## 2. Elegir la herramienta de cada paso

Usa la primera de la lista que sirva:

| El paso necesita | Usa |
|---|---|
| Datos de una app conectada (correo, calendario, Drive) | Su conector |
| Datos de páginas públicas | `extraer-web`, o un conector de extracción si es una sola lectura |
| Cálculos, documentos o archivos | Un programa corto que lea los datos de un JSON |
| Un sitio sin conector | El navegador, con la sesión de la persona |
| Algo que se consultará muchas veces | Un artefacto: tablero, calculadora, guía |

La receta ejecuta programas y páginas. Los conectores los usa Claude antes, y dejan sus datos en un archivo que la receta lee.

## 3. Escribir la receta

Parte copiando `ejemplos/empleo/receta.json`. Cada paso lleva una frase corta (`texto`) y lo que corresponda:

| Campo | Para qué |
|---|---|
| `programa` | Orden como lista: `["{python}", "calcular.py"]`. `en` cambia la carpeta, `muestra` es lo que se ve escrito y `contiene` comprueba el resultado |
| `tabla`, `columnas` | Muestra un CSV |
| `abre` | Dirección web o `{sitio}/pagina.html` si está en `carpeta` |
| `acciones` | `["toca", "#boton"]`, `["escribe", "#campo", "texto"]`, `elige`, `marca`, `adjunta`, `baja`, `pdf`, `espera` |
| `senala` | Destaca una parte y oscurece el resto |
| `decide` | Qué debe revisar y hacer la persona. `demo` son las acciones de reemplazo y solo corren en páginas de ejemplo |
| `comprueba` | Algo que debe aparecer para dar el paso por bueno |
| `nota` | Explicación extra para la guía web |
| `oculto` | Preparación que no se muestra ni se cuenta |

`datos` guarda valores que se repiten, y se usan como `{nombre}`. Así un cambio se hace una sola vez.

- Frases de hasta 60 caracteres, en segunda persona, con el beneficio o la acción.
- Entre 6 y 12 pasos. Si son más, divide la receta.
- Todo paso que cambia algo lleva `comprueba` o `contiene`.

## 4. Construir artefactos que sirvan después

- Los datos van en un JSON o CSV, y el programa arma las páginas. Nada escrito a mano en dos lugares.
- La salida de un paso es la entrada del siguiente: tabla, documento, tablero.
- Una página debe funcionar sola, en celular y sin conexión.
- La guía web que entrega `grabar` también es un artefacto: tiene avance por paso y se puede imprimir.

## 5. Revisar

1. `revisar` hasta que termine sin errores. Si falla, deja `paso-con-error.png` con la pantalla.
2. `guiar` completo, como si fueras la persona. Ahí aparecen los pasos que se entienden mal.
3. `grabar` y mirar **toda** la hoja de contacto. Control: si alguien pausa aquí, ¿ve algo privado?

Con un sitio real que pide sesión, `--perfil CARPETA` conserva el ingreso en ese computador. Esa carpeta guarda sesiones abiertas: no se copia, no se sube y no se comparte.

## Entrega

El enlace a la guía, el video, qué quedó comprobado y qué pasos decide la persona. No publiques nada sin que lo pida. Para editar una grabación que ya existe usa `grabar-demo`.
