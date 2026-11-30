# Requerimiento en ejecución — REQ

## Definición y finalidad

REQ registra la evaluación del cumplimiento de un requerimiento de una RFC
en una ejecución concreta. La definición exigida pertenece a
[RFC.md](RFC.md#contenido), no al registro de evaluación.

## Identidad y estructura

Su identidad y ubicación se definen en
[NOMENCLATURE.md](../NOMENCLATURE.md#requerimientos-y-criterios-en-ejecución).
Su estructura es [REQ_TEMPLATE.yaml](../templates/REQ_TEMPLATE.yaml), con los
campos de [EVALUATION.md](EVALUATION.md#alcance-y-estructura-común).
El elemento de origen pertenece a la sección Requerimientos de la RFC.
La descripción y las asociaciones de definición se resuelven desde esa fuente;
no se copian en el archivo materializado ni se reinterpretan al ejecutarlo.
Se aplica [la comprobación de integridad](EVALUATION.md#resolución-e-integridad).

## Relación con G

El requerimiento debe identificar explícitamente el objetivo o los objetivos
a los que da respuesta, dentro de la RFC de origen.
La asociación se declara en el elemento REQ de la especificación; G obtiene
la relación inversa por consulta, sin mantener una segunda lista.

La relación debe permitir conocer qué parte del objetivo exige el requerimiento.
La necesidad o suficiencia de esas partes debe estar explícita en la definición
del objetivo; no se infiere que todos los REQ tengan el mismo peso o que sean
intercambiables. Bloquear el trabajo no demuestra que el objetivo sea inalcanzable.

## Criterios de aceptación

Cada REQ tiene de uno a varios AC que declaran a qué requerimiento responden,
conforme a [ACCEPTANCE_CRITERION.md](ACCEPTANCE_CRITERION.md#pertenencia-y-obligatoriedad).
REQ consulta esos criterios sin persistir una lista inversa duplicada.

La conclusión `satisfied` requiere el cumplimiento acreditado de todos sus AC
`required`. Un AC `optional` no sustituye uno obligatorio; su resultado se
conserva visible y no impide por sí solo el cumplimiento del requerimiento.
La ausencia de AC obligatorios no basta para concluir cumplimiento: debe existir
una condición efectiva de aceptación declarada, sin una aceptación vacía.

El incumplimiento demostrado de un AC obligatorio puede justificar `not_satisfied`.
Si no puede decidirse una condición obligatoria y no existe otra que demuestre
incumplimiento, la evaluación final es `inconclusive`.
No se determina el resultado por la cantidad de TEST favorables.

## Lifecycle

Se aplica [EVALUATION.md](EVALUATION.md#lifecycle), incluida la separación entre
avance y resultado. Implementar una solución no acredita por sí mismo el REQ.
Las reglas de [reevaluación](EVALUATION.md#reevaluación-y-conservación) y de
[autorización](EVALUATION.md#evaluación-y-autorización) son las comunes.
Una conclusión negativa permite finalizar la evaluación con ese resultado;
no obliga a mantener el requerimiento indefinidamente en curso.

## Trazabilidad y soporte

El recorrido de comprobación utiliza los AC que responden al REQ, los
procedimientos que los comprueban y las observaciones que sustentan su resultado.
La respuesta de una EVD al REQ puede obtenerse a través de ese recorrido;
no se añade una arista equivalente sin significado propio.
Se aplica [EVALUATION.md](EVALUATION.md#soporte-y-relaciones).

## Desarrollo pendiente

Se aplica [EVALUATION.md](EVALUATION.md#desarrollo-pendiente).
La sintaxis de declaración de las asociaciones dentro de la RFC, la expresión
de suficiencia para G y la automatización de las consultas quedan pendientes.
Esta norma no materializa REQ ni implementa sus comandos o vistas.
