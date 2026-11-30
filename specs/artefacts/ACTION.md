# Acción en ejecución — ACT

## Definición y finalidad

ACT registra la realización del trabajo previsto por una acción de la RFC
y su resultado operativo en una ejecución concreta.
La especificación pertenece a [RFC.md](RFC.md#contenido).
Completar una acción no acredita por sí solo un G, REQ o AC;
su evaluación se rige por [EVALUATION.md](EVALUATION.md).

## Identidad y estructura

La identidad y ubicación se definen en
[NOMENCLATURE.md](../NOMENCLATURE.md#acciones-en-ejecución).
La estructura es [ACT_TEMPLATE.yaml](../templates/ACT_TEMPLATE.yaml).
`source.rfc` identifica la RFC aprobada y `source.element` un ACT único,
existente y no vacío de su sección Acciones; `execution` identifica la ejecución.
Esas referencias y `source_sha256` quedan inmutables al materializarse.
La ejecución identifica una sola vez la revisión aprobada de la RFC.

El texto y las dependencias declaradas se consultan desde la fuente.
Para resolver el cuerpo, calcular y comprobar `source_sha256` se aplica
[EVALUATION.md, resolución e integridad](EVALUATION.md#resolución-e-integridad),
sin extender a ACT el esquema de evaluación ni sus estados.

## Lifecycle

`status` admite `not_started`, `in_progress`, `blocked` y `finished`.
`result` es `null` salvo cuando `status` es `finished`; entonces admite:

- `completed`: se realizó todo el trabajo declarado por la acción.
- `failed`: el trabajo intentado terminó sin completar lo declarado.
- `cancelled`: una decisión explícita puso fin al trabajo iniciado.
- `not_performed`: se decidió finalizar sin realizar el trabajo.

El estado inicial es `not_started` / `null`. Se permiten las transiciones:

- `not_started → in_progress`, `blocked` o `finished` / `not_performed`.
- `in_progress → blocked` o `finished`.
- `blocked → in_progress` o `finished`.

Desde `not_started` o un bloqueo previo al inicio solo cabe finalizar como
`not_performed`. Los demás resultados requieren trabajo iniciado.
Un bloqueo registra su causa; su salida identifica cómo se resolvió o por qué
se finalizó. `blocked` no presupone incumplimiento de la RFC.
`completed` exige justificar que se realizó el trabajo, aunque sus pruebas
arrojen resultados desfavorables. Esos resultados no se ocultan ni alteran.
No se define reapertura de un ACT finalizado ni se borran intentos fallidos.

## Historial y actualización

`history` es una secuencia de eventos según
[ACT_EVENT_TEMPLATE.yaml](../templates/ACT_EVENT_TEMPLATE.yaml).
La posición del evento, numerada desde uno, es su referencia local estable.
Los eventos se anexan; no se eliminan, reordenan ni sobrescriben.

`kind` admite `transition`, `operation` y `correction`.
Una transición registra el nuevo `status` y `result`; los otros eventos dejan
ambos campos en `null`. `description` registra el hecho concreto, sin copiar
el encargo. `reason` justifica bloqueos, salidas de bloqueo, cierres y correcciones.
`support` contiene referencias resolubles al soporte disponible, sin copiarlo;
una lista vacía no constituye evidencia ni acredita la realización.

El estado vigente procede de la última transición, o del estado inicial
si no hay ninguna. Los campos superiores `status` y `result` son su proyección:
se actualizan junto al evento, de forma atómica; no admiten edición independiente.
Una discrepancia constituye una inconsistencia que debe notificarse.

`recorded_by.type` admite los tipos de [ACTORS.md](../ACTORS.md#etiquetas)
y `tool`; `id` identifica al registrador. Se aplica la distinción entre
[actor y herramienta de registro](../ACTORS.md#actor-y-herramienta-de-registro).
Las transiciones admiten `[actor: human | agent]`.
`performed_by` identifica al ejecutor o decisor mediante `type` e `id`;
`type` es un tipo de actor, no `tool`. Es `null` si se desconoce.
Las transiciones contemporáneas deben identificar al decisor elegible.
La admisión de `ci` como registrador no autoriza otras operaciones de ACT.
Se aplica [EVALUATION.md, evaluación y autorización](EVALUATION.md#evaluación-y-autorización).

Una corrección identifica en `corrects` la posición de un evento anterior
y explica qué corrige; los demás eventos dejan `corrects` en `null`.
No cambia por sí sola el estado ni sustituye el resultado terminal.
Las rectificaciones de estado quedan pendientes de un procedimiento específico.

## Procedencia temporal

`recorded_at` indica cuándo se incorpora el evento, en UTC con formato RFC 3339.
`occurred_at` indica cuándo ocurrió el hecho, con el mismo formato,
o es `null` cuando no se conoce con precisión. No se inventan fechas.
`provenance` admite `contemporaneous` o `retrospective` según si se registra
durante la operación o se reconstruye posteriormente.

Un evento retrospectivo identifica en `support` las fuentes de reconstrucción
y declara sus límites en `reason`. Si no hay soporte, expresa esa carencia;
no se presenta como observación directa de la herramienta que lo registra.
Las transiciones reconstruidas conservan el orden lógico del trabajo y sus fechas
conocidas, sin atribuir a `recorded_at` el momento de realización.

## Relaciones y alcance

Las dependencias y los REQ atendidos se resuelven desde la especificación.
Finalizar una dependencia no autoriza automáticamente la siguiente acción;
deben comprobarse sus condiciones y los permisos exigidos antes de iniciarla.
Si una relación necesaria no está definida, no se infiere por proximidad.

EVD y FND declaran en sus propias fuentes la relación con la acción de origen.
ACT obtiene la consulta inversa sin duplicar esas listas. Una referencia de
soporte de un evento identifica su fundamento, no redefine esa relación de origen.
Una acción puede registrar varias operaciones; estas no adquieren identidad ACT.
La descomposición en acciones independientes requiere normativa posterior.
Las operaciones se registran en `in_progress`; un ACT finalizado solo admite
anexar soporte o correcciones de hechos mediante eventos `correction` justificados,
sin reabrirlo ni alterar sus eventos anteriores. Una ejecución cerrada no se edita.

## Desarrollo pendiente

Quedan por definir los esquemas EVD/FND y sus referencias, la validación de
dependencias, la autenticación, los permisos condicionales y las rectificaciones
de estado. Las plantillas no implementan controladores, CLI ni vistas.
