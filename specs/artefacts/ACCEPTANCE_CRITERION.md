# Criterio de aceptación en ejecución — AC

## Definición y finalidad

AC establece qué resultado observable y bajo qué condiciones permite aceptar
un requerimiento. Su definición pertenece a [RFC.md](RFC.md#contenido).
El AC materializado registra la evaluación de esa condición en una ejecución;
el criterio por sí solo no demuestra un resultado favorable.

## Identidad y estructura

Se aplica [NOMENCLATURE.md](../NOMENCLATURE.md#requerimientos-y-criterios-en-ejecución).
La estructura es [AC_TEMPLATE.yaml](../templates/AC_TEMPLATE.yaml), con los campos
de [EVALUATION.md](EVALUATION.md#alcance-y-estructura-común).
El origen se resuelve en Criterios de aceptación de la RFC; se aplica
[la integridad común](EVALUATION.md#resolución-e-integridad).

## Pertenencia y obligatoriedad

La definición de cada AC debe declarar estos atributos antes de aprobar la RFC:

- `requirement`: identificador del único REQ al que responde, en la misma RFC.
- `obligation`: `required` u `optional`; si no se declara una excepción, es `required`.
- `acceptance`: condición verificable que determina el resultado del propio AC.

Un REQ puede tener varios AC; la asociación se declara en AC y se consulta
desde REQ. `requirement` identifica al elemento de origen, no al actor autor.
La obligatoriedad no expresa prioridad ni importancia; su efecto sobre REQ
se define en [REQUIREMENT.md](REQUIREMENT.md#criterios-de-aceptación).

Estos atributos se obtienen de la especificación al consultar el AC; no se
mantiene una segunda definición editable dentro del YAML de ejecución.
La representación Markdown exacta de esos atributos sigue pendiente.

## Condición de aceptación

`acceptance` define resultados observables, condiciones y valores de referencia
necesarios para decidir. No puede redefinirse después de conocer las observaciones.
La formulación debe ser verificable, no una orden abierta de interpretación.

Cuando combine condiciones, admite:

- `operator: all`: deben acreditarse todas las condiciones.
- `operator: any`: basta acreditar una de las alternativas declaradas suficientes.
- `operator: at_least`: deben acreditarse al menos `minimum` condiciones.

`conditions` identifica y define las condiciones exigidas dentro del AC de origen.
La lista debe ser no vacía, con identificadores locales únicos. `minimum` solo
se admite con `at_least` y debe ser entero entre uno y el número de condiciones.
Una condición simple puede expresarse con `all` sobre una sola condición.
La sintaxis de serialización de esta estructura dentro del Markdown sigue pendiente.

Los operadores combinan condiciones exigidas, no una cantidad de TEST elegida
por conveniencia. No se fija de antemano cuántos TEST deberán implementarse,
salvo que una cantidad o repetición sea parte expresa de la exigencia.
Una condición imprescindible no se convierte implícitamente en intercambiable.
Texto y estructura deben ser coherentes; una contradicción se resuelve antes
de ejecutar, sin elegir silenciosamente la interpretación más conveniente.

## Verificación y resultado

El diseño de verificación decide qué procedimientos comprueban cada condición.
Un TEST puede cubrir varios AC y un AC puede necesitar varias comprobaciones.
Las asociaciones se declaran desde el diseño de verificación; el AC aprobado
no se modifica para añadir los TEST que se diseñen después.
EVD registra qué ocurrió al comprobar; no tiene que producir éxito para ser válida.

Con `all`, una condición incumplida demuestra el incumplimiento del AC.
Con `any`, el incumplimiento requiere demostrar que fallan todas las alternativas.
Con `at_least`, se satisface al alcanzar el mínimo y se incumple cuando ni
las condiciones aún indeterminadas permitirían alcanzarlo.
Los demás casos sin soporte suficiente para decidir son inconclusos.
Se aplica [EVALUATION.md](EVALUATION.md#soporte-y-relaciones).

## Lifecycle y cierre

Se aplica [EVALUATION.md](EVALUATION.md#lifecycle) y su
[conservación de evaluaciones](EVALUATION.md#reevaluación-y-conservación).
Una comprobación fallida, no realizada o inaplicable debe distinguirse en el
soporte: no se convierte automáticamente en éxito ni en fallo.
La inaplicabilidad necesita una condición declarada en la especificación;
no equivale por sí sola a `satisfied` ni crea otro valor de `assessment`.
La evaluación puede terminar favorable, desfavorable o inconclusa.
No se confunde su finalización con una autorización de avance; se aplica
[EVALUATION.md](EVALUATION.md#evaluación-y-autorización).

## Desarrollo pendiente

Se aplica [EVALUATION.md](EVALUATION.md#desarrollo-pendiente).
Faltan el formato de definición estructurada dentro de la RFC, los contratos
de verificación y el registro del soporte de cada condición. No se implementa
un evaluador automático ni operaciones CLI o viewer con esta norma.
