# Estructura de una RFC

## Obligatoriedad y autoridad

La [plantilla mínima](../templates/RFC_TEMPLATE.md) contiene las secciones
obligatorias. Los [fragmentos de extensión](../templates/RFC_EXTENSIONS_TEMPLATE.md)
aportan las secciones condicionadas; se incorpora solo el bloque necesario.
Las plantillas contienen estructura, no instrucciones de cumplimentación.

Obligatorio indica presencia exigida; normativo indica una obligación declarada.
Una sección condicionada puede contener exigencias vinculantes tras la aprobación.
El contexto explica la propuesta y no establece por sí solo nuevas obligaciones.
El alcance normativo de un contenido no depende únicamente de su encabezado.

En preparación pueden existir secciones obligatorias aún sin completar.
Antes de aprobar deben expresar contenido suficiente para conducir y evaluar
la RFC; la presencia de un encabezado no demuestra esa suficiencia.
La validación estructural de la CLI no sustituye la revisión de contenido.

## Orden y condiciones de inclusión

Se conserva el siguiente orden relativo, omitiendo las secciones condicionadas
que no correspondan. Los nombres son los encabezados de segundo nivel:

- `Metadata`: obligatoria; identidad contextual y procedencia conforme a [RFC](RFC.md#metadata).
- `Contexto`: obligatoria; situación de partida y antecedentes referenciados.
- `Planteamiento del problema`: obligatoria; necesidad o pregunta que motiva la RFC.
- `Objetivos`: obligatoria; resultados o conocimiento que se pretende conseguir.
- `Fuera de alcance`: cuando deban excluirse interpretaciones razonables del objetivo.
- `Especificaciones aplicables`: obligatoria; fuentes normativas y versiones aplicables.
- `Restricciones`: cuando existan límites particulares adicionales a las normas citadas.
- `Invariantes`: cuando deban identificarse propiedades que preservar, según [INV](INVARIANT.md).
- `Requerimientos`: obligatoria; exigencias que responden a los objetivos.
- `Criterios de aceptación`: obligatoria; condiciones de aceptación de los requerimientos.
- `Propuesta`: obligatoria; enfoque o intervención planteados para responder al encargo.
- `Arquitectura propuesta`: cuando se determine o modifique la estructura del sistema.
- `Contratos e interfaces`: cuando se creen, modifiquen o deban preservarse contratos afectados.
- `Nuevos módulos`: cuando se incorporen unidades cuya responsabilidad deba delimitarse.
- `Cambios de propiedad`: cuando cambie la responsabilidad de recursos, datos o comportamientos.
- `Reglas de dependencia`: cuando se introduzcan o modifiquen dependencias relevantes.
- `Verificación requerida`: obligatoria; enfoque previsto para comprobar lo exigido.
- `Acciones`: cuando sea necesario prescribir unidades concretas de trabajo antes de aprobar.
- `Migración y compatibilidad`: cuando deba transformarse un estado previo o preservarse su uso.
- `Impacto documental`: cuando se exijan cambios en documentación.
- `Alternativas consideradas`: cuando exista una elección relevante que justificar.
- `Riesgos y consecuencias previstas`: cuando existan incertidumbres o efectos relevantes que valorar.
- `Referencias`: cuando existan fuentes adicionales a las especificaciones aplicables.

Una condición de inclusión satisfecha hace exigible su sección; no queda a
discreción omitir un impacto relevante. El tipo de RFC orienta su selección,
pero no determina por sí solo todas las secciones necesarias.
La justificación de inaplicabilidad se declara solo cuando sea necesaria para
resolver una duda relevante; no se generan encabezados vacíos por defecto.

## Contenido y no duplicación

La Propuesta puede describir una solución, un método de investigación o una
intervención documental. No exige anticipar los resultados de una investigación.
Los detalles técnicos desarrollan esa propuesta sin volver a definirla.
Contratos e interfaces puede abarcar ABI, API, protocolos, archivos, comandos
o configuración; no impone esos mecanismos a todos los proyectos.

La verificación puede usar pruebas, inspección, revisión, medición o experimentos.
Su diseño desarrolla cómo comprobar los AC; no repite ni redefine su condición,
conforme a [ACCEPTANCE_CRITERION.md](ACCEPTANCE_CRITERION.md#verificación-y-resultado).
Los resultados observados pertenecen a la ejecución, según [RFC](RFC.md#contenido).

El ámbito se declara en la metadata; Fuera de alcance solo añade exclusiones.
Las normas e invariantes existentes se referencian, no se transcriben.
Especificaciones aplicables no exige reproducir el índice normativo completo.
Referencias no repite sus entradas. La motivación o los objetivos expresan
los beneficios pertinentes, sin imponer un bloque Beneficios ni categorías de IA.
Los riesgos con seguimiento propio se referencian conforme a [RISK.md](RISK.md);
la RFC declara su intervención sobre ellos sin copiar sus definiciones.
Se aplica [FUNDATIONS.md](../FUNDATIONS.md#norma-1).

## Evolución de la estructura

Las RFC nuevas utilizan la plantilla mínima y las extensiones actuales.
La [plantilla histórica](../templates/history/RFC_TEMPLATE_v1.md) conserva
exclusivamente la estructura anterior para reconocer documentos ya existentes;
no es una alternativa de creación ni una segunda norma de contenido vigente.
Su orden y sus encabezados anteriores se reconocen sin reescribir el documento.
La actualización de una RFC anterior en `proposed` conserva ese formato.
No se realiza migración automática ni se autoriza la edición de una RFC congelada.
Se aplica el [ciclo de vida de RFC](RFC.md#ciclo-de-vida).

Las condiciones semánticas de inclusión y la suficiencia del contenido requieren
revisión; no se presumen comprobadas por reconocer los encabezados.
