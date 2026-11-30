# RFC

## Definición y finalidad

Una RFC especifica qué debe conseguirse, por qué y bajo qué condiciones.
Es propietaria del requerimiento propuesto y, tras su aprobación, de la definición
congelada contra la que se conduce y comprueba el trabajo.

La RFC no registra los resultados observados de sus ejecuciones.
Su estructura documental es [RFC_TEMPLATE.md](../templates/RFC_TEMPLATE.md).
Su participación en la ejecución se define en
[HACTORS_SYSTEM.md](../HACTORS_SYSTEM.md).

## Identidad

La identidad y el nombre del archivo se rigen por
[NOMENCLATURE.md](../NOMENCLATURE.md#combinaciones-admitidas).

## Metadata

La metadata se expresa en Markdown, con los campos de la plantilla.
Declara tipo, ámbito, estado, fecha, proponente y las referencias de origen,
sustitución, dependencia, módulos afectados y relaciones.
La fecha de finalización pertenece a cada ejecución, no a la RFC.

`supersedes` identifica la RFC sustituida; `superseded_by`, su sucesora.
Las dos referencias deben ser coherentes cuando se registra una sustitución.

## Contenido

El cuerpo expresa contexto, problema, objetivos, requerimientos, restricciones,
invariantes, alcance excluido, especificaciones aplicables y solución propuesta.
Incluye los contratos, cambios de propiedad, dependencias, acciones, migración,
beneficios, riesgos, alternativas, consecuencias previstas, impacto documental,
verificación requerida, criterios de aceptación y referencias que correspondan.

G, REQ, AC, INV y ACT son elementos identificables dentro de la RFC.
Sus referencias se rigen por
[NOMENCLATURE.md](../NOMENCLATURE.md#elementos-internos).
Las definiciones de G, REQ, AC y ACT permanecen en la RFC.
Los elementos INV referencian su fuente normativa conforme a
[INVARIANT.md](INVARIANT.md#fuente-y-pertenencia).

El cuerpo distingue lo exigido o previsto de lo observado durante una ejecución.
No incorpora notas de cumplimentación, recordatorios de uso ni explicaciones
del funcionamiento de HACTORS; estas pertenecen a su normativa o documentación.

## Ciclo de vida

Una RFC creada por un agente comienza en `proposed`.
Una RFC aportada por un humano, manualmente o mediante CLI o interfaz web,
puede comenzar en `proposed`, `draft` o `approved`.
Los documentos externos deben satisfacer la misma estructura normativa.
La edición de contenido mediante los comandos actuales se limita a `proposed`.
Las únicas transiciones permitidas son de actor `human`:

- `proposed → draft`.
- `proposed → approved`.
- `proposed → superseded`.
- `draft → approved`.
- `draft → superseded`.

No se definen operaciones de edición de contenido para `draft` ni una vuelta
a `proposed`. Declarar un actor no acredita por sí solo la identidad del operador.

`approved` y `superseded` son terminales: desde ellos no se permite modificar
el cuerpo, la metadata, la identidad ni eliminar el documento.
La operación que fija el estado terminal es la última modificación permitida.
Una RFC aprobada no puede pasar posteriormente a `superseded`.

## Sustitución

Antes de pasar a `superseded`, debe registrarse `superseded_by` con una
sucesora existente, distinta de la propia RFC y cuya referencia `supersedes`
identifique a la sustituida.
El orden es registrar la sucesora, comprobar la coherencia y fijar el estado.
La CLI debe validar la operación completa antes de persistirla para evitar
que un fallo deje una sustitución parcialmente registrada.

## Registro de control

Cada RFC tiene un registro individual conforme a
[NOMENCLATURE.md](../NOMENCLATURE.md#registros-de-control-rfc).
`rfc_ref` identifica la RFC y debe coincidir con el nombre del registro y con
la identidad del documento al que se aplica la operación.
El registro conserva el estado observado, el hash y el historial de operaciones;
no incorpora la especificación ni los resultados de ejecución.
Su conservación se rige por [ARTEFACTS.md](../ARTEFACTS.md#conservación).

## Comprobación de inmutabilidad

La CLI debe rechazar operaciones que alteren una RFC previamente congelada.
CI debe detectar modificaciones, eliminaciones y cambios de identidad de RFC
congeladas, incluidas las ediciones realizadas fuera de la CLI.

La comprobación compara con una revisión anterior de confianza; leer solamente
el estado del archivo modificado no demuestra su inmutabilidad.
Cambiar manualmente un estado terminal a `proposed` no habilita su edición.
La selección y protección de esa revisión de confianza quedan por especificar.
