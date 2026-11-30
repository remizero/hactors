# Invariante — INV

## Definición y finalidad

Una INV establece una propiedad que debe preservarse mientras sean aplicables
su ámbito, sus condiciones y su vigencia. Su cumplimiento se comprueba en ese
contexto; no equivale a alcanzar un objetivo una sola vez.

La definición normativa y el registro de su evaluación en una ejecución
son información distinta. El segundo no redefine la propiedad exigida.

## Fuente y pertenencia

Las INV de HACTORS se definen en el documento normativo de `specs/`
que corresponda a la propiedad regulada.
Las INV de un proyecto se definen en sus documentos de `standards/`.
Cada definición identifica su pertenencia: HACTORS o un proyecto concreto.

La fuente propietaria conserva la propiedad exigida y sus condiciones.
Las referencias se rigen por [FUNDATIONS.md, norma 1](../FUNDATIONS.md#norma-1)
y la precedencia por [ARTEFACTS.md](../ARTEFACTS.md#autoridad).

Una RFC o una ADR puede originar la incorporación de una INV a su fuente
normativa. La referencia al origen conserva la trazabilidad sin convertirlo
en una segunda definición. Una ADR registra la decisión y su justificación;
la INV establece la propiedad que debe mantenerse.

## Catálogo común

El catálogo común permite descubrir las INV de todos los proyectos gestionados
por HACTORS y las del propio sistema mediante referencias a sus fuentes.
No almacena copias de las definiciones ni sustituye su autoridad.

La presencia en el catálogo no amplía el ámbito de una INV.
Una INV de proyecto no impone obligaciones a otros proyectos.
Consultar una INV no implica adoptarla. Las INV de HACTORS se aplican conforme
al ámbito declarado por su normativa, no por figurar en el catálogo.

## Ámbito y aplicabilidad

La definición debe permitir identificar la propiedad exigida, su pertenencia,
su origen cuando exista, el ámbito, las condiciones de aplicación y la vigencia.
No se presupone una lista cerrada de propiedades posibles.

La aplicación contextual identifica la RFC completa o los G, REQ o AC afectados.
Una INV aplicada a un AC preserva una condición de aceptación; no sustituye
la regla de aceptación definida en
[ACCEPTANCE_CRITERION.md](ACCEPTANCE_CRITERION.md#condición-de-aceptación).

Se distinguen la fuente que define la INV, los elementos a los que se aplica
y los elementos que protege. Estos últimos pueden incluir contratos definidos
por otras RFC o REQ del mismo proyecto. Deben referenciarse explícitamente;
su ubicación o proximidad en el árbol no establece una relación.

## Vigencia y ciclo de vida

La vigencia puede ser indefinida o estar limitada por una condición explícita
y verificable, como alcanzar una implementación o una versión determinada.
La definición debe permitir comprobar cuándo resulta exigible la propiedad.

Una violación no extingue la INV. Un cambio en el elemento protegido tampoco
la desactiva por sí solo. El fin de vigencia requiere acreditar la condición
de terminación declarada o una disposición normativa explícita de su fuente.

La modificación de una definición se rige por su fuente propietaria.
Las ejecuciones anteriores conservan la referencia a la revisión aplicada;
no se reinterpretan silenciosamente con una revisión posterior.
La conservación se rige por [ARTEFACTS.md](../ARTEFACTS.md#conservación).

## Aplicación y evaluación por ejecución

Cada ejecución identifica las INV aplicables, su fuente, el elemento o sección
y la versión o revisión utilizada. El texto se resuelve desde esa fuente,
sin mantener otra definición editable dentro de la ejecución.
Un hash puede comprobar integridad; por sí solo no acredita la autoridad
ni la autenticidad de la fuente.

El registro contextual relaciona la INV con el ámbito evaluado, las condiciones
de aplicación y las observaciones que respaldan la conclusión.
Debe distinguir lo observado de lo que no se ha comprobado, incluyendo
el periodo o los puntos de verificación cubiertos cuando corresponda.

Una comprobación favorable no demuestra por sí sola que la propiedad se haya
mantenido durante toda la ejecución. La ausencia de observaciones tampoco
demuestra su preservación. Corregir una violación puede restablecer la propiedad,
pero no elimina el hecho ni su contexto del historial.

La evaluación no modifica la vigencia ni la definición normativa de la INV.
El esquema de [EVALUATION.md](EVALUATION.md#alcance-y-estructura-común),
limitado a G, REQ y AC, no se extiende automáticamente a INV.

## Desarrollo pendiente

Quedan por definir la identidad de las INV, el formato y mantenimiento del
catálogo, la representación de sus referencias y el esquema del registro
contextual con sus estados, historial, actores y procedimientos de comprobación.
También queda por definir la adopción explícita entre proyectos; el catálogo
no la autoriza. Este documento no fija una plantilla ni implementa validadores.
