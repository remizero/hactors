# Historial de RISK

## Alcance y estructura

Este documento define el historial de [RISK](RISK.md), sin extender su esquema
a las otras familias. Cada entrada sigue
[RISK_EVENT_TEMPLATE.yaml](../templates/RISK_EVENT_TEMPLATE.yaml).
Los eventos se anexan y quedan inmutables; no se eliminan ni reordenan.
Su posición, numerada desde uno, es su identificador secuencial local estable.
La referencia completa añade la identidad del riesgo y su proyecto.

`kind` admite `assessment`, `selection`, `state_change` y `correction`.
Todos incluyen procedencia y `reason`; `support` referencia el soporte disponible.
Una lista vacía no constituye acreditación. No se inventan referencias de soporte.
Los campos específicos de otros tipos de evento permanecen en `null`.

## Procedencia y orden

Todas las fechas de RISK incluyen fecha, hora y zona, en RFC 3339 normalizado
a UTC con sufijo `Z`; se conservan las fracciones de segundo disponibles.
No se truncan marcas precisas a días ni se inventa precisión temporal.

`recorded_at` es obligatorio e indica el momento de incorporación.
`occurred_at` indica cuándo tuvo lugar la valoración, decisión o hecho registrado;
es `null` si no puede identificarse su instante con precisión suficiente.
La limitación o reconstrucción retrospectiva se declara en `reason`.
Las revisiones de definición usan `recorded_at` para su incorporación;
no atribuyen esa fecha al antecedente indicado en `origin`.

La secuencia identifica el orden de incorporación aun con timestamps iguales
o relojes desajustados; no demuestra por sí sola el orden real ni la causalidad.
Anexar y asignar la secuencia requiere una operación atómica con control de
concurrencia; su implementación no se presume disponible.

`actor` identifica al autor de la valoración o decisión mediante `type` e `id`.
`recorded_by` identifica a quien la persiste con la misma estructura;
admite los tipos de actor y `tool`, conforme a
[ACTORS.md](../ACTORS.md#actor-y-herramienta-de-registro).
Las entradas nuevas identifican al decisor elegible de [RISK](RISK.md#actores-y-relaciones).
En reconstrucciones puede ser `null` si se desconoce, declarándolo en `reason`;
esa ausencia no autoriza a atribuirle una decisión vigente.

## Valoraciones y selección vigente

Un evento `assessment` declara `definition`, `context`, `execution` y `valuation`.
`definition` es la posición de una revisión existente de la definición.
`context` identifica mediante referencia las fuentes y revisiones que determinan
implementación, entorno y condiciones examinadas. Debe ser inequívoco y no vacío;
las diferencias pertinentes de condiciones impiden tratar dos contextos como iguales.
`execution` referencia la RFC y ejecución asociadas, o es `null` cuando no corresponda.
La pertenencia al proyecto no se sustituye por esa asociación opcional.

`valuation` sigue [RISK_VALUATION_TEMPLATE.yaml](../templates/RISK_VALUATION_TEMPLATE.yaml).
`likelihood` e `impact` contienen `scale`, referencia a una escala y revisión,
y `value`, valor admitido por esa escala. `null` en ambos campos indica desconocimiento.
`method` referencia los criterios y su revisión para asignar `level`.
Un nivel determinado exige método, entradas suficientes según ese método y soporte;
las entradas desconocidas no se interpretan como cero ni como ausencia de exposición.
`method` puede ser `null` solo con `level: undetermined`.
Se aplica la [semántica de valoración](RISK.md#valoración).

Una valoración nueva no pasa automáticamente a ser vigente.
Un evento `selection` declara `context` y `selected_assessment`, la posición
de una valoración anterior del mismo historial y contexto.
La última selección no rectificada para ese contexto determina la valoración
vigente; sin selección explícita no se declara una valoración vigente.
Se pueden consultar contextos distintos sin sustituir sus conclusiones entre sí.

Seleccionar exige comprobar la revisión de definición y la aplicabilidad actual
del contexto; cualquier divergencia relevante requiere una nueva valoración.
Una revisión nueva de definición no convierte selecciones anteriores en valoraciones
de esa revisión. Una selección no oculta contradicciones pertinentes sin resolver.
Las valoraciones retrospectivas no desplazan por su fecha de registro otra selección.
Recuperar código de una revisión anterior no genera una nueva comprobación por sí solo.

## Situación y rectificaciones

`state_change` declara `state` y cumple el [Lifecycle](RISK.md#lifecycle).
`superseded_by` identifica al sucesor solo al pasar a `superseded`;
en los demás eventos es `null`.
El nivel y la selección no cambian implícitamente al cambiar la situación.

Una entrada `correction` identifica en `corrects` la posición de un evento
anterior que no sea otra corrección, explica el error y referencia el soporte.
`context` puede identificar el ámbito de la rectificación; los demás campos
específicos son `null`. Los otros tipos dejan `corrects` en `null`.
Rectificar una selección retira su vigencia sin reactivar una selección anterior:
debe registrarse otra selección válida para volver a declarar una vigente.
Una valoración rectificada no puede seleccionarse; sus selecciones pierden
vigencia hasta una selección nueva con soporte válido.
Las rectificaciones no reescriben definiciones ni cambian la situación del riesgo;
no anulan una sustitución terminal. Se conserva el hecho y lo que lo corrige.

## Referencias y conservación

Las referencias deben identificar proyecto, fuente y revisión, además del elemento
o ejecución cuando corresponda. Se admite omitir el proyecto solo si el contenedor
lo determina inequívocamente. Una ruta o un identificador local ambiguo no basta.
La sintaxis general de esas referencias sigue pendiente; las plantillas no la fijan.
La conservación se rige por [ARTEFACTS.md](../ARTEFACTS.md#conservación).
