---
name: bitacora-reuniones
description: Convierte notas, transcripciones o minutas de reuniones en una bitácora web con agenda, tareas, decisiones, riesgos y estado de cada proyecto. Úsala al pedir una bitácora, un seguimiento de reuniones o compromisos, o al querer ordenar varias minutas en un solo lugar.
---

# Bitácora de reuniones

Una página que responde tres preguntas: qué tengo hoy, qué debo y qué espero de otros. Se arma sobre `assets/plantilla.html`, que funciona sin instalar nada y trae datos inventados.

## Cómo armarla

1. **Reúne las fuentes** que la persona autorice: transcripciones, minutas, notas o calendario. Revisa solo los calendarios que indique; los personales quedan fuera.
2. **Extrae por reunión:** una conclusión de una o dos frases (`take`), decisiones (`dec`), aprendizajes (`ins`), tareas con responsable (`tasks`), próximos pasos (`nxt`) y riesgos (`risk`).
3. **Reemplaza el bloque "DATOS DE EJEMPLO"** de la plantilla. No cambies el resto del código.
4. **Muestra la bitácora** y pide que confirme responsables y fechas.

## Datos

| Bloque | Contenido |
|---|---|
| `ME` | Nombre con que aparecen las tareas propias |
| `PROJECTS` | `id`, `name`, `client`, `c` (color), `state`, `ideas`, `archived` |
| `MEETINGS` | `id` único, `p` (proyecto), `date` AAAA-MM-DD, `time`, `min`, `people`, `title`, `take`, `dec`, `ins`, `tasks` como `['Responsable', 'Tarea']`, `nxt`, `risk` y `url` opcional |
| `SCHEDULE` | Compromisos sin fecha |
| `AGENDA` | Eventos con fecha y hora |

La función `F(n)` del ejemplo calcula fechas a partir de hoy; con datos reales, escribe la fecha directa. No cambies el `id` de una reunión ya publicada, porque de él dependen las tareas marcadas.

## Reglas

- Escribe solo lo que está en la fuente. Si falta el responsable o la fecha, déjalo como pendiente y pregunta.
- Una tarea empieza con un verbo y se puede marcar como hecha.
- Distingue lo acordado de lo conversado. "Se habló de" no es una decisión.
- Resume los montos y datos sensibles solo si la persona los necesita ahí.

## Privacidad

Una bitácora real contiene nombres, clientes y acuerdos. Déjala privada, usa nombre e inicial del apellido y nunca la publiques. Para mostrarla en público, usa la plantilla con datos inventados.

Los cambios se guardan en el navegador de quien la abre. Si se publica como artefacto de Claude con base de datos, también se sincronizan entre sus dispositivos.
