# RFC-IM00001 — Primer ciclo de desarrollo trazable y viewer de HACTORS v2

## Metadata

- **type:** IM
- **scope:** Primer ciclo de desarrollo trazable de HACTORS v2 y viewer local.
- **status:** proposed
- **date:** 2026-11-27
- **proposed_by:** Codex
- **origin:** Solicitud del usuario de desarrollar HACTORS v2 mediante su propio sistema.
- **supersedes:**
- **superseded_by:**
- **depends_on:**
- **affected_modules:** specs/; tools/cli/; tools/viewer/; docs/; projects/hactors/
- **relations:**

## Contexto

HACTORS v2 dispone de normativa inicial, controladores reutilizables y comandos para crear proyectos y crear o completar RFC. Su propio desarrollo necesita una primera ejecución registrada para contrastar el modelo con trabajo real.

## Planteamiento del problema

Todavía no existe una operación que abra y registre una ejecución ni un viewer que permita inspeccionar su información. El desarrollo puede producir cambios verificables, pero el sistema aún no permite recorrer su procedencia y resultado de extremo a extremo.

## Objetivos

### G-01

Gestionar una primera ejecución real del desarrollo de HACTORS v2 y hacer su seguimiento comprensible desde archivos, consola y viewer.

## Requerimientos

### REQ-01

Definir el esquema mínimo de manifiestos, registros y relaciones que permita operar la estructura de instancias ya acordada. Distinguir solicitud original, acciones, observaciones y estado, e identificar las fuentes normativas aplicadas.

### REQ-02

Añadir operaciones de controlador y comandos CLI para abrir una ejecución, registrar su desarrollo y consultar su información. El controlador valida referencias y condiciones antes de persistir; los errores no se presentan como operaciones realizadas.

### REQ-03

Definir y utilizar un registro mínimo de evidencias y hallazgos con identidad, procedencia y relaciones resolubles. Resolver su ubicación y referenciación antes de crear esos registros; no copiar su contenido entre fuentes.

### REQ-04

Implementar un viewer local que muestre proyectos, RFC, contenedores y ejecuciones, con navegación jerárquica y detalle de solicitudes, acciones, evidencias, hallazgos y relaciones. Los datos proceden del almacenamiento existente; no se mantiene una segunda base editable.

### REQ-05

Permitir desde el viewer solicitar las operaciones implementadas para la CLI mediante los mismos controladores, con validaciones, errores y resultados equivalentes. Las escrituras se producen por una acción explícita del usuario.

### REQ-06

Registrar el desarrollo de esta RFC en el proyecto hactors y conservar las inconsistencias detectadas con su soporte. Los cambios normativos resultantes se registran como cambios del sistema, sin reescribir el contenido aprobado de esta RFC.

## Restricciones

El trabajo se limita al worktree hactors-v2. No modifica HACTORS v1 ni COSA. Las operaciones expuestas no ejecutan comandos de shell arbitrarios. La operación de aprobación y la referencia de confianza se definen antes de automatizar transiciones; no se equipara la creación de un borrador con su aprobación.

## Invariantes

### INV-01

CLI y viewer utilizan la misma capa de validación y persistencia; una interfaz no puede omitir las condiciones exigidas por la otra.

### INV-02

Una ejecución posterior conserva los registros de las anteriores y permite identificar la especificación aprobada a la que responde.

## Fuera de alcance

Migrar el corpus de v1; modificar proyectos externos; implementar todas las familias de artefactos; publicar el viewer en Internet; integrar proveedores MCP o connectors en esta primera unidad; atribuir a herramientas o actores aprobaciones no realizadas.

## Especificaciones aplicables

### Especificaciones adicionales

- [Fundamentos](../../../specs/FUNDATIONS.md#norma-1).
- [RFC](../../../specs/RFC.md).
- [Autoridad y conservación](../../../specs/ARTIFACTS.md#autoridad).
- [Nomenclatura](../../../specs/NOMENCLATURE.md).
- [Modelo y ejecución](../../../specs/HACTORS_SYSTEM.md#modelo-y-ejecución).
- [Actores y estándares](../../../specs/HACTORS_SYSTEM.md#actores-y-estándares).

## Arquitectura propuesta

Mantener los documentos y manifiestos como fuentes persistidas. Extender la capa de aplicación en tools/cli/hactors_cli/ con las operaciones de ejecución y consulta. La CLI presenta esas operaciones en terminal y el viewer en tools/viewer/ utiliza la misma capa. La proyección de navegación deriva de archivos y relaciones; una referencia inválida se muestra como inconsistencia sin inventar el destino.

## Contratos ABI y API

Se preservan las interfaces existentes de creación de proyecto y creación o actualización de RFC. Las nuevas operaciones devuelven resultados estructurados y errores de dominio, independientes del transporte. Los esquemas de entrada, salida y persistencia se fijan antes de añadir cada operación.

## Nuevos módulos

Operaciones de ejecución y consulta en tools/cli/hactors_cli/; adaptador de visualización local en tools/viewer/. La estructura interna se determina por las responsabilidades de cada componente.

## Cambios de propiedad

Los registros de ejecución incorporan la información observada durante el trabajo. El viewer únicamente proyecta o solicita operaciones; no es propietario de la información que presenta.

## Reglas de dependencia

Los adaptadores CLI y viewer dependen de los controladores. Los controladores no dependen de terminal, HTTP ni componentes gráficos. La interpretación de archivos y la persistencia se comparten entre interfaces.

## Acciones

### ACT-01

Resolver los contratos mínimos pendientes de REQ-01 y REQ-03 mediante cambios normativos identificables y verificables.

### ACT-02

Implementar y comprobar las operaciones de REQ-02 después de ACT-01.

### ACT-03

Abrir la primera ejecución de esta RFC mediante ACT-02 y registrar con procedencia explícita el trabajo anterior a su apertura, sin presentarlo como observado por una herramienta que aún no existía.

### ACT-04

Implementar la navegación y las operaciones del viewer de REQ-04 y REQ-05 después de ACT-03.

### ACT-05

Ejecutar la verificación integrada, registrar resultados y hallazgos, actualizar la documentación y presentar el resultado para revisión después de ACT-04.

## Plan de migración

El proyecto hactors parte sin historial de ejecución. Se mantienen los comandos existentes y se registra explícitamente cualquier evolución de sus formatos. No se importa historia externa como si hubiera sido producida por esta ejecución.

## Beneficios

### Arquitectónicos

Contrastar almacenamiento, operaciones y proyección con un consumidor real compartido.

### De ingeniería

Detectar incoherencias mediante un recorrido reproducible antes de ampliar familias y adaptadores.

### Para la colaboración con IA

Permitir recuperar el encargo y el trabajo registrado sin depender exclusivamente del historial del chat.

## Riesgos

- Definir durante el desarrollo reglas que cambien el alcance aprobado; cualquier cambio de alcance requiere una especificación posterior.
- Registrar retrospectivamente operaciones con mayor certeza de la disponible.
- Confundir una vista completa con evidencia de cumplimiento.
- Permitir que una escritura del viewer evite las comprobaciones del controlador.

## Alternativas consideradas

- Continuar desarrollando sin registrar ejecuciones: posterga la comprobación del modelo sobre un caso real.
- Migrar primero v1: introduce complejidad histórica antes de validar el recorrido mínimo.
- Mantener una base de datos exclusiva del viewer: introduce reconciliación entre fuentes editables.

## Consecuencias previstas

La primera ejecución requerirá una fase de arranque en la que se construyen las propias herramientas de registro. La procedencia de esa fase debe conservarse diferenciada de los registros producidos una vez disponibles las herramientas.

## Impacto documental

Completar únicamente la normativa necesaria para los contratos de esta unidad y ampliar docs/CLI.md con las nuevas operaciones. Documentar el arranque, uso y límites del viewer en docs/, referenciando las reglas con autoridad.

## Verificación requerida

Pruebas aisladas de controladores y CLI; reservas concurrentes y preservación de intentos previos; referencias inválidas y escrituras rechazadas; recorrido de navegación del viewer y equivalencia de sus operaciones con la CLI; comprobación del encargo y de las relaciones desde los archivos persistidos.

## Criterios de aceptación

### AC-01

Para REQ-01, los contratos utilizados por las operaciones tienen ubicación normativa identificada, enlaces resolubles y no exceden el límite de líneas aplicable a cada archivo normativo.

### AC-02

Para REQ-02, abrir dos ejecuciones de la misma RFC conserva un solo contenedor y genera dos registros diferenciados; una referencia inexistente o una RFC no aprobada produce un rechazo sin crear una ejecución.

### AC-03

Para REQ-03, una evidencia y un hallazgo pueden recorrerse hasta su origen y hasta los elementos relacionados; una referencia rota se detecta y no se presenta como relación válida.

### AC-04

Para REQ-04, desde el proyecto hactors en el viewer se llega a esta RFC, su instancia y una ejecución, y se inspeccionan los registros sin recurrir al chat. Una discrepancia entre manifiesto y RFC se muestra explícitamente.

### AC-05

Para REQ-05, una misma solicitud válida realizada por CLI y viewer tiene efectos persistidos equivalentes. Una solicitud inválida se rechaza por el controlador desde ambas entradas.

### AC-06

Para REQ-06, el registro final permite distinguir el trabajo anterior a las herramientas de ejecución del producido por ellas, con resultados comprobables y problemas detectados referenciados.

### AC-07

La suite existente sigue pasando y las comprobaciones nuevas acreditan concurrencia, conservación e integridad; los resultados reales y sus límites quedan registrados sin modificar esta RFC aprobada.

## Referencias

- [Documentación de la CLI existente](../../../docs/CLI.md).
