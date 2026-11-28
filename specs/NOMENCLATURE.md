# Nomenclatura

## Alcance

Este documento define la escritura de nombres e identificadores de artefactos,
elementos internos e instancias. Las familias y los tipos se definen en
[ARTIFACTS.md](ARTIFACTS.md#familias-y-propiedad-de-información) y
[tipos de RFC](ARTIFACTS.md#tipos-de-rfc).

## Artefactos

El patrón general de nombre de archivo es:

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
[ARTIFACTS.md](ARTIFACTS.md#tipos-de-rfc).
Su patrón es `RFC-TIPOnnnnn — Descripción corta.md`.
El identificador y el título se declaran en el encabezado principal de la RFC.

La existencia de un tipo para RFC no lo habilita automáticamente para otra
familia. Las combinaciones de las demás familias quedan por especificar.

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
Su contenido se define en [RFC.md](RFC.md#registro-de-control).

## Elementos internos

Una referencia a un elemento interno debe identificar el artefacto que lo
define y el elemento, sin ambigüedad. Un identificador local no implica
una identidad independiente dentro de todo el proyecto.
La sintaxis de los identificadores locales y sus referencias queda por definir.
Su propiedad dentro de una RFC se define en [RFC.md](RFC.md#contenido).

## Descripciones

La descripción debe ser corta y expresar el objeto del documento.
Cambiarla no asigna una identidad nueva; la posibilidad de modificar un archivo
se rige por el ciclo de vida de su familia, como el de
[RFC](RFC.md#ciclo-de-vida).
Las restricciones adicionales de caracteres y longitud quedan por especificar.
