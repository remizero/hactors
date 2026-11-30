# Evaluación de elementos de una RFC

## Alcance y estructura común

Estas reglas se aplican a G, REQ y AC materializados en una ejecución.
El elemento de origen debe existir, ser único y no vacío en una RFC aprobada.
La evaluación pertenece a una ejecución concreta y no modifica su especificación.

Los campos comunes son:

- `source.rfc`: identidad de la RFC de origen.
- `source.element`: identificador local del elemento en la sección correspondiente.
- `execution`: identificador local de la ejecución que contiene el artefacto.
- `source_sha256`: hash del cuerpo del elemento de origen.
- `status`: avance de la evaluación según [Lifecycle](#lifecycle).
- `assessment`: conclusión de la evaluación según [Lifecycle](#lifecycle).

El archivo, el elemento de origen y los contenedores deben corresponder entre sí.
`source`, `execution` y `source_sha256` quedan inmutables al materializarse.
La revisión aprobada completa debe identificarse una sola vez en la ejecución;
el esquema de su manifiesto sigue pendiente.

## Resolución e integridad

La descripción y los atributos de definición se resuelven desde la RFC y se
presentan con su procedencia; no se persiste una segunda definición editable,
conforme a [FUNDATIONS.md](../FUNDATIONS.md#norma-1).

El cuerpo comprende desde el final del encabezado del elemento hasta el siguiente
encabezado Markdown del mismo nivel o superior. Los encabezados dentro de
bloques de código no delimitan elementos.
Para calcular el hash se convierten CRLF y CR a LF y se eliminan solo las líneas
vacías iniciales y finales. Se conserva el resto del Markdown, espacios y Unicode,
sin normalización adicional. Se aplica SHA-256 sobre UTF-8, sin salto final,
y se almacena el resultado hexadecimal en minúsculas, de 64 caracteres.

Consulta y actualización deben comprobar la referencia y su hash. Una ausencia,
ambigüedad o divergencia es una inconsistencia: no se oculta copiando otro texto
ni recalculando el hash. Modificar fuente y hash simultáneamente requiere las
comprobaciones de [inmutabilidad de RFC](RFC.md#comprobación-de-inmutabilidad).

## Lifecycle

`status` admite `not_started`, `in_progress` y `finished`.
`assessment` admite `not_evaluated`, `inconclusive`, `satisfied` y `not_satisfied`.
Las combinaciones admitidas son:

- `not_started` / `not_evaluated`: combinación inicial, evaluación no iniciada.
- `in_progress` / `not_evaluated`: evaluación en curso sin conclusión vigente.
- `finished` / `inconclusive`: evaluación terminada sin soporte suficiente para decidir.
- `finished` / `satisfied`: cumplimiento acreditado en las condiciones examinadas.
- `finished` / `not_satisfied`: incumplimiento acreditado en esas condiciones.

El primer ciclo avanza de la combinación inicial a la evaluación en curso y de
esta a una combinación final. Los dos campos se actualizan conjuntamente.
Las actualizaciones admiten `[actor: human | agent]`, conforme a
[ACTORS.md](../ACTORS.md), con justificación y soporte.
Terminar la evaluación no exige un resultado favorable.

## Reevaluación y conservación

Dentro de una ejecución abierta puede iniciarse otra evaluación del mismo
elemento. La evaluación anterior se conserva inmutable, con su resultado y soporte,
como antecedente histórico; no se reemplaza su conclusión por el valor «histórico».
La representación de ese historial y la selección de la evaluación vigente quedan
pendientes. No se presume implementada una transición de reapertura.

El cierre de una ejecución conserva sus conclusiones. Un resultado negativo no
obliga a repetir el proceso hasta obtener uno positivo. Las intervenciones nuevas
fuera del alcance aprobado requieren otra RFC que referencie los antecedentes.

## Evaluación y autorización

Registrar una evaluación no autoriza la acción siguiente. Cuando el proceso exija
permiso de avance, el agente puede registrar lo observado sin ejecutar esa acción.
Se aplica [ACTORS.md](../ACTORS.md#elegibilidad-y-autorización), sin alterar
el [Lifecycle de RFC](RFC.md#ciclo-de-vida).
El mecanismo condicional sigue pendiente; no se presume permiso por falta de
representación de una autorización exigida.

## Soporte y relaciones

EVD registra observaciones; FND registra desviaciones. Son artefactos independientes.
Las relaciones se declaran en sus fuentes con autoridad; G, REQ y AC no mantienen
listas inversas duplicadas. La consulta inversa se obtiene como proyección derivada.
La mera existencia de una relación no acredita cumplimiento.

La ausencia de evidencia no demuestra incumplimiento. Si al terminar no hay soporte
suficiente, corresponde `inconclusive`. Una observación válida de ausencia de algo
exigido puede justificar `not_satisfied`.
El soporte debe ser aplicable a la revisión, entorno y condiciones de la evaluación.
Resultados de contextos distintos no son necesariamente contradictorios. Si una
contradicción pertinente impide decidir, corresponde `inconclusive`; una prueba
válida de incumplimiento de una condición necesaria puede justificar `not_satisfied`.
No se decide por mayoría de evidencias ni por elegir automáticamente la más reciente.

## Desarrollo pendiente

Faltan los esquemas EVD/FND, el diseño de TEST, las relaciones serializadas,
el historial con actor, fecha y justificación, las condiciones adicionales de avance
y el mecanismo de referencia a la revisión aprobada de la ejecución.
Pueden comprobarse estructura, referencias y hashes sin acreditar aún el soporte
semántico del resultado. Esta norma no implementa CLI ni viewer.
