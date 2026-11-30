# Actores

## Definición y alcance

Un actor es el sujeto que puede realizar una acción dentro del proceso.
Su etiqueta declara elegibilidad; no obliga a actuar ni sustituye el alcance
del encargo, las condiciones de la operación o la autorización necesaria.
Declarar un tipo de actor no acredita su identidad ni su autoridad.

## Etiquetas

- `[actor: human]`: persona; su autoridad para la operación se comprueba por separado.
- `[actor: agent]`: agente de IA que trabaja dentro de los límites autorizados.
- `[actor: ci]`: automatización que realiza comprobaciones u operaciones predefinidas,
  sin emitir por sí misma aprobaciones que requieran juicio humano.
- `[actor: ...]`: prohibición total para todos los actores; no es un marcador pendiente.

Los tipos de actor son `human`, `agent` y `ci`.
`...` expresa una prohibición y no identifica un tipo de actor registrable.
Una automatización que utiliza un agente de IA no convierte las decisiones
del agente en operaciones de tipo `ci` ni amplía sus permisos.

## Combinaciones y ámbito de aplicación

Las combinaciones usan `|`: `[actor: human | agent]` admite cualquiera de ambos.
`[actor: human | agent | ci]` admite los tres sin exigir participación simultánea.
La combinación no establece una aprobación conjunta ni un orden de intervención.
`...` solo se admite como prohibición total; no se combina con tipos de actor.
Una etiqueta desconocida o incompleta no concede elegibilidad y debe rechazarse
al interpretar permisos; no se completa por inferencia.

La etiqueta puede preceder o seguir a una acción. En tablas Markdown se escapa
el separador como `\|`. Una etiqueta puede gobernar una sección únicamente
si se declara expresamente qué operaciones comprende.
Una restricción específica no se amplía mediante una etiqueta más general.

Sin etiqueta, una definición o restricción técnica no concede permisos.
Las operaciones pueden remitir a una asignación explícita de su norma;
no es necesario repetir la etiqueta en cada referencia a la misma operación.

## Elegibilidad y autorización

La elegibilidad indica quién puede ser considerado ejecutor de una operación.
La autorización permite una intervención concreta dentro de un alcance definido.
También deben satisfacerse las precondiciones y las restricciones aplicables.

Las asignaciones concretas pertenecen a la normativa de cada artefacto y,
cuando corresponda, al flujo aplicable. Este documento no asigna operaciones
nuevas a un actor ni modifica las transiciones ya definidas por las familias.
Una prohibición aplicable no se supera por cambiar la etiqueta del ejecutor.

## Responsabilidades

La autoría identifica quién redactó un contenido.
La aprobación registra una decisión de aceptación o autorización conforme
a la norma de la operación; no equivale a su realización.
La ejecución realiza el trabajo. Son responsabilidades distintas aunque
recaigan en el mismo sujeto y deben poder distinguirse en sus registros.
Registrar una aprobación no demuestra que haya sido emitida legítimamente.

## Actor y herramienta de registro

El actor que decide o realiza una acción se distingue del medio que la solicita,
transporta o persiste. Una aprobación humana mediante CLI o viewer sigue
siendo una decisión humana; la interfaz no se convierte en aprobadora.
Una herramienta no adquiere elegibilidad por disponer de una operación técnica.

`tool` identifica una herramienta en los campos de registro que lo admitan;
no es una etiqueta de actor ni un sinónimo de `ci`.
Una automatización puede ser ejecutora de una operación expresamente habilitada
y utilizar herramientas para realizarla o registrarla.
Cada esquema distingue al registrador del ejecutor o decisor cuando corresponda.
Un actor desconocido se conserva como desconocido conforme al esquema;
no se atribuye al registrador por defecto.

## Comprobación y desarrollo pendiente

La interpretación de etiquetas debe respetar sus valores, combinaciones y ámbito.
La identidad, la autoridad y las autorizaciones requieren comprobación propia;
la etiqueta por sí sola no implementa autenticación ni control de acceso.
Los mecanismos de acreditación, delegación y permisos condicionales siguen
pendientes. Este documento no implementa validadores ni cambia CLI o viewer.
