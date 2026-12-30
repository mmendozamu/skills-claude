---
name: licitaciones-mercado-publico
description: Método para encontrar, filtrar y evaluar licitaciones y compras ágiles de Mercado Público y fondos concursables chilenos. Úsala para cazar oportunidades B2G o decidir si conviene postular.
---
# Licitaciones y fondos (Chile)

Fuentes: mercadopublico.cl (licitaciones, compra ágil, convenio marco), API oficial de Mercado Público
(requiere ticket gratuito), Sercotec, Corfo, gobiernos regionales y municipios.

Palabras clave: pídeselas a la persona según lo que vende. Por ejemplo: asesoría, consultoría, plan de negocios, capacitación, taller, diseño gráfico,
página web, redes sociales, marketing digital, patente, resolución sanitaria, formalización, levantamiento de
procesos, diagnóstico.

Filtro go / no-go (descarta si falla un excluyente):
- Excluyentes: inscripción vigente en Registro de Proveedores si la piden; boleta de garantía que no se puede
  financiar; experiencia mínima acreditable; plazo de cierre < 3 días hábiles sin documentos listos.
- Puntaje (0-3 cada uno): calce con servicios, monto vs. esfuerzo, probabilidad (competencia, criterios de
  evaluación), relación con el organismo, plazo de pago.
- GO si suma ≥ 10 de 15 y no hay excluyentes.

Entrega por oportunidad: código, organismo, objeto, monto, cierre, criterios de evaluación con ponderación,
documentos requeridos, puntaje y veredicto. Antes de enviar la oferta, valídala con la skill
`auditoria-calidad`.
