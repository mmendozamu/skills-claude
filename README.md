# Skills para Claude, en español

Veintiuna skills que uso para vender, formular proyectos, preparar talleres y mostrar lo que construyo. Están escritas en español de Chile y ninguna trae datos personales ni de clientes.

Una skill es una carpeta con instrucciones: le enseña a Claude a hacer un trabajo de una forma determinada.

[Ver mis proyectos en video](https://mmendozamu.github.io/proyectos/) | [Conversemos por WhatsApp](https://wa.me/56910213406)

## Cómo instalarlas

**En la app de Claude:** descarga el archivo `.skill` que te interese y súbelo en la sección de skills de tu configuración. Necesitas un plan que permita usarlas.

**En Claude Code**, todas de una vez:

```
/plugin marketplace add mmendozamu/skills-claude
/plugin install skills-marcelo@skills-claude
```

Antes de instalar una skill de cualquier autor, lee su `SKILL.md` y sus scripts. Aquí está todo a la vista.

## Las skills

### Mostrar y publicar proyectos

| Skill | Para qué sirve | Descargar |
|---|---|---|
| [`grabar-demo`](skills/grabar-demo/SKILL.md) | Graba una app funcionando o edita una grabación de pantalla, con textos y datos privados tapados | [.skill](paquetes/grabar-demo.skill) |
| [`guia-visual`](skills/guia-visual/SKILL.md) | Ejecuta una tarea paso a paso, marca en pantalla qué hacer y entrega video y guía web | [.skill](paquetes/guia-visual.skill) |
| [`publicar-proyecto`](skills/publicar-proyecto/SKILL.md) | Lleva un proyecto a GitHub con seguridad, capturas, video y SEO | [.skill](paquetes/publicar-proyecto.skill) |
| [`trazo-vivo`](skills/trazo-vivo/SKILL.md) | Convierte un dibujo hecho a mano en cuento ilustrado y corto animado | [.skill](paquetes/trazo-vivo.skill) |
| [`youtube-agent`](skills/youtube-agent/SKILL.md) | Guiones, miniaturas, Shorts, SEO y retención para YouTube e Instagram. Adaptación al español de un proyecto de Jake Schincariol | [.skill](paquetes/youtube-agent.skill) |

### Trabajo del día a día

| Skill | Para qué sirve | Descargar |
|---|---|---|
| [`postular-empleo`](skills/postular-empleo/SKILL.md) | Analiza una oferta de trabajo y prepara CV, carta, formulario y entrevista, sin inventar nada | [.skill](paquetes/postular-empleo.skill) |
| [`extraer-web`](skills/extraer-web/SKILL.md) | Saca datos de páginas web a una tabla o vigila un sitio y avisa si hay novedades | [.skill](paquetes/extraer-web.skill) |
| [`bitacora-reuniones`](skills/bitacora-reuniones/SKILL.md) | Convierte minutas y transcripciones en una bitácora con agenda, tareas y riesgos | [.skill](paquetes/bitacora-reuniones.skill) |
| [`resumen-ejecutivo`](skills/resumen-ejecutivo/SKILL.md) | Resume documentos y reuniones con acuerdos y acciones | [.skill](paquetes/resumen-ejecutivo.skill) |
| [`auditoria-calidad`](skills/auditoria-calidad/SKILL.md) | Revisa cifras, coherencia y riesgos antes de enviar un documento | [.skill](paquetes/auditoria-calidad.skill) |
| [`diseno-taller`](skills/diseno-taller/SKILL.md) | Diseña talleres para adultos con pauta, actividades y evaluación | [.skill](paquetes/diseno-taller.skill) |

### Proyectos, fondos y precios en Chile

| Skill | Para qué sirve | Descargar |
|---|---|---|
| [`formulador-fondos-chile`](skills/formulador-fondos-chile/SKILL.md) | Formula y evalúa postulaciones a Corfo, Sercotec, FOSIS, ANID y otros | [.skill](paquetes/formulador-fondos-chile.skill) |
| [`licitaciones-mercado-publico`](skills/licitaciones-mercado-publico/SKILL.md) | Encuentra y filtra licitaciones, con un puntaje para decidir si postular | [.skill](paquetes/licitaciones-mercado-publico.skill) |
| [`precios-servicios-chile`](skills/precios-servicios-chile/SKILL.md) | Fija y defiende el precio de un servicio profesional | [.skill](paquetes/precios-servicios-chile.skill) |

### Órbita, para dirigir un negocio

| Skill | Para qué sirve | Descargar |
|---|---|---|
| [`orbita-estratega-de-negocios`](skills/orbita-estratega-de-negocios/SKILL.md) | Modelo de negocio, planificación y escalamiento | [.skill](paquetes/orbita-estratega-de-negocios.skill) |
| [`orbita-evaluador-de-negocios`](skills/orbita-evaluador-de-negocios/SKILL.md) | Decide si conviene invertir en una oportunidad | [.skill](paquetes/orbita-evaluador-de-negocios.skill) |
| [`orbita-ventas-growth`](skills/orbita-ventas-growth/SKILL.md) | Oferta, canales y crecimiento de ventas | [.skill](paquetes/orbita-ventas-growth.skill) |
| [`orbita-cierre-de-ventas`](skills/orbita-cierre-de-ventas/SKILL.md) | Objeciones y cierre | [.skill](paquetes/orbita-cierre-de-ventas.skill) |
| [`orbita-prospeccion-b2b-b2g`](skills/orbita-prospeccion-b2b-b2g/SKILL.md) | Clientes ideales y prospección a empresas y Estado | [.skill](paquetes/orbita-prospeccion-b2b-b2g.skill) |
| [`orbita-automatizacion-ia`](skills/orbita-automatizacion-ia/SKILL.md) | Procesos que conviene automatizar | [.skill](paquetes/orbita-automatizacion-ia.skill) |
| [`orbita-impacto-fundacion`](skills/orbita-impacto-fundacion/SKILL.md) | Proyectos sociales y ambientales sostenibles | [.skill](paquetes/orbita-impacto-fundacion.skill) |

## Grabar demo, por dentro

Es la herramienta con que hago los videos de mi página. Abre tu app, mueve un cursor visible, escribe una frase por escena y arma el MP4 y el GIF. También edita grabaciones de pantalla: corta, acerca y tapa lo que no debe verse.

```bash
pip install playwright && playwright install chromium
python3 skills/grabar-demo/ejemplos/prueba.py
```

## Conviene saber

- Las skills orientan a Claude, no reemplazan el criterio profesional. Revisa cifras, bases de concursos y plazos en la fuente oficial.
- `trazo-vivo` trabaja con dibujos de niños: no publiques nada sin autorización de la familia.
- No están afiliadas a Anthropic.

## Licencias

- Mis skills: [Creative Commons BY-NC 4.0](LICENSE.md). Puedes usarlas en tu trabajo y adaptarlas si me mencionas; no puedes revenderlas.
- `youtube-agent`: MIT, de Jake Schincariol. Mis cambios están en su `CAMBIOS.md`.
- Tipografía Mona Sans, incluida en `grabar-demo`: SIL Open Font License.

## Autor

Marcelo Mendoza, Región del Biobío, Chile. [Página](https://mmendozamu.github.io/) | [LinkedIn](https://www.linkedin.com/in/mendozamarcelo)
