# Nomenclatura

## Alcance

Este documento define la escritura de nombres e identificadores de artefactos,
elementos internos e instancias. Las familias y los tipos se definen en
[ARTEFACTS.md](ARTEFACTS.md#familias-y-propiedad-de-información) y
[tipos de RFC](ARTEFACTS.md#tipos-de-rfc).

## Artefactos

El patrón general de nombre de archivo para documentos Markdown es:

```text
FAMILIA-[TIPO]nnnnn — Descripción corta.md
```

Los corchetes expresan un componente opcional y no se escriben en el nombre.
La presencia del tipo depende de las combinaciones admitidas para la familia.
La identidad comprende la familia, el tipo cuando corresponda y el correlativo.
La descripción es el título; no forma parte del identificador.

La familia y el tipo se escriben en mayúsculas, con un guion `-` entre
la familia y el componente restante de la identidad.
El tipo y el correlativo se escriben sin separación.
El identificador y la descripción se separan por ` — `: raya con un espacio
a cada lado. La extensión de los documentos Markdown es `.md`.

## Combinaciones admitidas

Las RFC llevan uno de los tipos definidos en
[ARTEFACTS.md](ARTEFACTS.md#tipos-de-rfc).
Su patrón es `RFC-TIPOnnnnn — Descripción corta.md`.
El identificador y el título se declaran en el encabezado principal de la RFC.

La existencia de un tipo para RFC no lo habilita automáticamente para otra
familia. RISK se rige por [riesgos del proyecto](#riesgos-del-proyecto);
las combinaciones restantes quedan por especificar.

## Correlativos

Los correlativos contienen exactamente cinco dígitos, con ceros a la izquierda,
desde `00001` hasta `99999`.
Cada proyecto mantiene una secuencia independiente por combinación de familia
y tipo, o por familia cuando no corresponda tipo.

Un identificador consumido no se reutiliza aunque el artefacto no llegue
a existir. La desaparición de un archivo no libera su identidad.
El mecanismo de asignación y de control de concurrencia queda por especificar.

## Instancias de ejecución

El contenedor de seguimiento de una RFC toma su identidad completa como nombre
de directorio, sin descripción ni extensión. No incorpora `instance`, `run`
ni un correlativo independiente.

Dentro de ese contenedor, cada ejecución se nombra `execution_nnnnn`.
El prefijo se escribe en minúsculas, seguido de un guion bajo y el correlativo.
La numeración es local al contenedor; se aplica el rango de
[correlativos](#correlativos).
Su ubicación y función se definen en
[HACTORS_SYSTEM.md](HACTORS_SYSTEM.md#modelo-y-ejecución).

## Registros de control RFC

El registro se aloja en `.hactors/rfcs/` dentro del proyecto y se nombra
con la identidad completa de la RFC y extensión `.json`, sin descripción.
No tiene identidad ni correlativo independientes.
Su contenido se define en [RFC.md](artefacts/RFC.md#registro-de-control).

## Elementos internos

Una referencia a un elemento interno debe identificar el artefacto que lo
define y el elemento, sin ambigüedad. Un identificador local no implica
una identidad independiente dentro de todo el proyecto.
Para G se aplican las reglas de [objetivos en ejecución](#objetivos-en-ejecución).
Para REQ y AC, las de [requerimientos y criterios](#requerimientos-y-criterios-en-ejecución).
Para ACT, las de [acciones en ejecución](#acciones-en-ejecución).
Una evaluación de G, REQ o AC se referencia mediante proyecto, RFC, ejecución y
elemento local; el identificador local por sí solo no identifica una evaluación única.
La serialización de la referencia completa y las demás familias quedan por definir.
Su propiedad dentro de una RFC se define en [RFC.md](artefacts/RFC.md#contenido).
La identidad de las INV y su catálogo queda pendiente conforme a
[INVARIANT.md](artefacts/INVARIANT.md#desarrollo-pendiente); no se les asigna aquí
un correlativo de proyecto por figurar en una RFC.

### Objetivos en ejecución

G conserva el identificador del objetivo de origen en la RFC, sin reservar
un correlativo de proyecto. Su archivo es `<identificador-local>.yaml`,
sin descripción, dentro de `goals/` de su ejecución.
Su ruta es `projects/<proyecto>/instances/<RFC>/execution_nnnnn/goals/<G>.yaml`.
El contenido se define en [GOAL.md](artefacts/GOAL.md#identidad-y-estructura).

### Requerimientos y criterios en ejecución

REQ y AC conservan el identificador de su elemento de origen en la RFC,
sin reservar correlativos del proyecto. El archivo es `<identificador-local>.yaml`,
sin descripción, dentro de `requirements/` para REQ y `acceptance_criteria/`
para AC, en la misma ejecución. Se aplican las
[referencias de elementos internos](#elementos-internos).
El contenido se define en [REQUIREMENT.md](artefacts/REQUIREMENT.md#identidad-y-estructura)
y [ACCEPTANCE_CRITERION.md](artefacts/ACCEPTANCE_CRITERION.md#identidad-y-estructura).

### Acciones en ejecución

ACT conserva el identificador de su acción de origen, sin reservar un correlativo
de proyecto. Su archivo es `<identificador-local>.yaml`, sin descripción,
dentro de `actions/` de su ejecución. La referencia completa identifica proyecto,
RFC, ejecución y ACT; el identificador local por sí solo no es único.
El contenido se define en [ACTION.md](artefacts/ACTION.md#identidad-y-estructura).

## Riesgos del proyecto

RISK se identifica como `RISK-nnnnn`, sin tipo, con correlativo del proyecto.
Su archivo es `projects/<proyecto>/risks/RISK-nnnnn.yaml`, sin descripción.
No pertenece a una instancia RFC. Se aplican los [correlativos](#correlativos).
El contenido se define en [RISK.md](artefacts/RISK.md#identidad-y-estructura).

## Descripciones

La descripción debe ser corta y expresar el objeto del documento.
Cambiarla no asigna una identidad nueva; la posibilidad de modificar un archivo
se rige por el ciclo de vida de su familia, como el de
[RFC](artefacts/RFC.md#ciclo-de-vida).
Las restricciones adicionales de caracteres y longitud quedan por especificar.
