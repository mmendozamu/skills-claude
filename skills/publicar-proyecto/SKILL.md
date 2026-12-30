---
name: "publicar-proyecto"
description: "Publica un proyecto digital en GitHub y en la página de su autor: seguridad, capturas, video, ficha con SEO y repositorio. Usar al pedir subir, publicar o mostrar un proyecto."
---

# Publicar un proyecto

Meta: que un posible cliente entienda en un minuto qué hace el proyecto, lo vea funcionando y pueda escribir. Sin exponer código ni datos que deban quedar en privado.

## 1. Decidir qué es público

- Producto para vender: el código va en un repositorio privado. En público va una vitrina con README, capturas y video.
- Herramienta o demo abierta: el código puede ser público. Confirmarlo con la persona si no lo ha dicho.
- Material de un cliente: no se publica ni se toca sin su autorización expresa.
- Una demo web en vivo entrega su código a quien la abre. Avisarlo antes de publicarla.

## 2. Blindaje de seguridad (siempre)

- Buscar claves, tokens, correos y datos personales en los archivos y en el historial antes de subir.
- Capturas y videos solo con datos inventados, y decirlo en la ficha.
- Política de contenido (CSP) en la página. GitHub Pages ignora el archivo `_headers`, así que va como etiqueta meta.
- Todo texto escrito por personas entra como texto, nunca como HTML. Las exportaciones no ejecutan fórmulas.
- Si guarda datos de clientes: respaldo cifrado, acceso por persona y prueba de restauración.
- `SECURITY.md` y `LICENSE` en el repositorio. Documentar también lo que no está cubierto.

## 3. Capturas y video

- 4 a 6 capturas de computador y 1 a 3 de celular, sin avisos encima y con una venta o tarea a medio hacer, no pantallas vacías.
- Un video de 30 a 40 segundos, sin audio, con cursor visible y una frase abajo por escena. Cada escena muestra un beneficio.
- MP4 (H.264, 1600 px de ancho, cerca de 1 MB) para la página y GIF (960 px) para el README.
- Imagen para compartir de 1200 x 630 con nombre, frase y captura.
- Para el video sirve la skill `grabar-demo`.
- Mirar cada captura y los cuadros del video antes de usarlos.

## 4. Ficha en la página

- Partir de la ficha de otro proyecto del mismo sitio, para mantener el diseño. Si no hay sitio, crear una página simple en GitHub Pages.
- Orden: qué es, video, problema y solución, cómo funciona, pantallas, lo que conviene saber, en qué está hoy, contacto.
- Decir el estado real (piloto, en desarrollo, en uso propio) y lo que todavía no hace.
- Tono cercano, español de Chile, frases cortas y texto humanizado.
- Enlazarla desde la portada, el menú o galería de proyectos, `sitemap.xml` y el README del perfil.
- Solo agregar: no borrar ni reescribir lo que ya existe.

## 5. SEO

- Título: qué es, para quién y Chile, más el nombre del autor. Hasta 70 caracteres.
- Descripción: 120 a 155 caracteres, con las palabras que usaría el cliente.
- Un solo H1, texto alternativo que describa cada imagen, enlace canónico, Open Graph con la imagen propia.
- Datos estructurados: BreadcrumbList, SoftwareApplication y VideoObject cuando corresponda. Nunca inventar notas ni reseñas.
- Repositorio: nombre con palabras de búsqueda, descripción de una línea, sitio web apuntando a la ficha y de 6 a 10 temas.

## 6. Revisar y publicar

- Comprobar que todos los enlaces internos existan.
- Abrir las páginas nuevas a 1280 y 390 px: sin desborde, sin errores, imágenes cargadas y video reproduciendo.
- Subir a `main`, esperar el despliegue y abrir la dirección pública para comprobar.
- Si desde la sesión no se pueden crear repositorios, dejar todo listo y dar a la persona el enlace `https://github.com/new?name=NOMBRE&visibility=public&description=...` para que lo cree vacío. Después, subir.

## 7. Cierre

Informar en pocas líneas: enlaces, qué quedó público y qué privado, qué no se probó y qué tiene que hacer la persona.