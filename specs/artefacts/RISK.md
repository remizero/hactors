# Riesgo del proyecto — RISK

## Definición y finalidad

RISK define una situación capaz de afectar negativamente al proyecto y conserva
sus valoraciones bajo condiciones identificadas. Pertenece al proyecto;
su vigencia no termina al cerrar la RFC o ejecución que lo identificó.
Puede relacionarse con varias RFC y ejecuciones sin copiarse entre ellas.

Es propietario de la definición, aplicabilidad, situación de seguimiento e
historial de valoraciones. Las decisiones, acciones y observaciones conservan
su información en sus respectivas fuentes, según
[ARTEFACTS.md](../ARTEFACTS.md#autoridad).

## Identidad y estructura

La identidad y ubicación se definen en
[NOMENCLATURE.md](../NOMENCLATURE.md#riesgos-del-proyecto).
La estructura es [RISK_TEMPLATE.yaml](../templates/RISK_TEMPLATE.yaml).
`origin` es una referencia al antecedente que motivó el registro, o `null`
si no existe; no sustituye la definición propietaria de RISK.
`definitions` conserva revisiones de la definición; `history`, los eventos
regidos por [RISK_HISTORY.md](RISK_HISTORY.md).

## Definición y revisiones

Debe existir al menos una revisión en `definitions`. Cada revisión contiene:

- `title`: identificación breve para lectura humana.
- `description`: situación que constituye el riesgo, sin incluir su nivel vigente.
- `applicability`: condiciones que determinan a qué afecta y cuándo resulta aplicable.
- `recorded_at`, `actor` y `recorded_by`: procedencia conforme al [historial](RISK_HISTORY.md#procedencia-y-orden).
- `reason`: fundamento del registro inicial o justificación del cambio.

La posición, numerada desde uno, identifica la revisión local.
Las revisiones se anexan completas y quedan inmutables; no se eliminan ni reordenan.
La conservación histórica no constituye otra definición editable vigente.
Una valoración referencia la revisión que examinó; no sigue silenciosamente
las modificaciones posteriores. La última revisión incorporada define el riesgo
para nuevas valoraciones; las fuentes externas deben identificar la que utilizan.

Cambiar la exposición, el impacto o las condiciones observadas genera otra
valoración, sin modificar necesariamente la definición.
Si cambia la definición del mismo riesgo, se incorpora otra revisión justificada.
Si describe un riesgo sustancialmente distinto, se crea otra identidad y se
establece su relación; no se usa una revisión para reemplazar su significado.

## Lifecycle

La situación de seguimiento admite `active`, `inactive` y `superseded`.
Comienza en `active`. Se deriva de los eventos de cambio de situación;
no se mantiene un campo editable independiente.
Se permiten `active → inactive`, `inactive → active` y
`active | inactive → superseded`, mediante eventos justificados con soporte.
`superseded` es terminal e identifica un riesgo sucesor existente, distinto
y del mismo proyecto; la sustitución no puede formar un ciclo.
El sucesor no se modifica para mantener una lista inversa duplicada.

`inactive` exige justificar que el riesgo dejó de ser aplicable.
Cerrar una RFC, aplicar una medida o aceptar el riesgo no lo desactiva por sí solo.
Un riesgo materializado puede seguir siendo aplicable y ocurrir de nuevo.
La reactivación identifica las condiciones que justifican volver al seguimiento.
Un riesgo terminal conserva sus registros, pero no admite revisiones, valoraciones
ni selecciones nuevas; las rectificaciones documentales conservan el original.

## Valoración

Se separan probabilidad de ocurrencia, impacto y nivel de exposición.
El nivel admite `undetermined`, `none`, `low`, `medium` y `high`.
`undetermined` expresa soporte insuficiente; `none` exige fundamento para declarar
ausencia de exposición en el contexto examinado. Ninguno equivale a inactividad.
`inevitable` no es un nivel: la certeza de ocurrencia pertenece a la probabilidad.

Las escalas de probabilidad e impacto y los criterios para asignar el nivel
deben estar definidos en una fuente normativa identificada por su revisión.
Pueden concretarse mediante estándares del proyecto, respetando
[la precedencia normativa](../ARTEFACTS.md#autoridad).
No se presupone una fórmula universal ni se decide por contar evidencias.
Las reglas de registro y selección se definen en
[RISK_HISTORY.md](RISK_HISTORY.md#valoraciones-y-selección-vigente).

Aceptar un riesgo es una decisión de asumirlo en unas condiciones;
no reduce su nivel ni sustituye la valoración.
Una valoración no constituye autorización para ejecutar una intervención.

## Actores y relaciones

Crear el riesgo, revisar su definición, valorarlo, seleccionar una valoración
y cambiar su situación admiten `[actor: human | agent]`, con justificación
y soporte pertinente. Las rectificaciones tienen la misma elegibilidad.
Se aplica [ACTORS.md](../ACTORS.md); el registrador no adquiere autoridad decisoria.

Las RFC referencian los riesgos pertinentes y declaran qué proponen hacer
respecto de ellos. Las asociaciones deben identificar los elementos afectados.
No se exige que todos los riesgos del proyecto afecten a todas sus RFC.
La presencia en una lista no acredita evaluación ni tratamiento.

Las decisiones, medidas y observaciones se relacionan desde sus fuentes
propietarias; RISK consulta las relaciones inversas sin duplicarlas.
Las referencias de soporte del historial fundamentan una entrada concreta;
no redefinen la propiedad de las relaciones de origen.
El texto existente se referencia conforme a [FUNDATIONS.md](../FUNDATIONS.md#norma-1).

## Desarrollo pendiente

Quedan por especificar las relaciones propias de EVT, ADR, CSQ y EVD,
las escalas concretas, la serialización general de referencias y el procedimiento
para resolver valoraciones contradictorias. Sin resolución justificada no puede
presentarse una de ellas como conclusión indiscutida.
Esta norma no implementa asignación de correlativos, comandos, validadores ni vistas.
