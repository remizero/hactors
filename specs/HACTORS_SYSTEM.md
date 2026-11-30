# Sistema de ejecución de HACTORS

## Finalidad

HACTORS organiza el seguimiento de uno o varios proyectos mediante normativa,
artefactos especializados y ejecuciones que relacionan el trabajo con sus resultados.
Debe permitir conocer qué se solicitó, qué se realizó, quién actuó, bajo qué
normativa y con qué resultados y evidencias.

## Organización del sistema

- `docs/`: documentación de uso.
- `projects/`: proyectos bajo seguimiento.
- `specs/`: normativa y plantillas.
- `tools/cli/`: herramientas de gestión.
- `tools/viewer/`: visualización del conocimiento.
- `tools/`: también aloja las herramientas de CI/CD del sistema.

La raíz contiene además `LICENSE`, `README.md` y `TODO.md`.
El índice normativo es [ARTEFACTS.md](ARTEFACTS.md). La normativa de las familias y sus reglas
comunes se agrupan en `specs/artefacts/`; sus plantillas, en `specs/templates/`.

## Disciplina de trabajo

Antes de ejecutar una tarea de desarrollo de HACTORS, debe registrarse en
`TODO.md`. Pueden registrarse varias tareas, pero solo se resuelve una a la vez.
Cada entrada lleva una descripción breve, preferiblemente de una línea:

```text
[] Descripción de la tarea pendiente.
[x] Descripción de la tarea resuelta.
```

Los archivos normativos no exceden 128 líneas.
Se aplica [FUNDATIONS.md, norma 1](FUNDATIONS.md#norma-1).

## Modelo y ejecución

WORKFLOW es el modelo que define cómo se conduce un proceso completo:
sus pasos, dependencias, condiciones de avance y responsabilidades.

Cada RFC tiene un único contenedor de seguimiento dentro de
`projects/<proyecto>/instances/`, con nombre y ejecuciones internas conforme a
[NOMENCLATURE.md](NOMENCLATURE.md#instancias-de-ejecución).
El contenedor reúne una o varias ejecuciones de la misma RFC.
Su `manifest.yaml` contiene una referencia explícita a la RFC, que debe
resolverse y corresponder con la identidad del contenedor.

La ejecución relaciona lo solicitado, los artefactos utilizados o creados,
las acciones realizadas y los resultados. La finalización se registra en cada
ejecución; las posteriores conservan los registros de las anteriores.

## Inicio y desarrollo

La RFC se prepara conforme a [RFC.md](artefacts/RFC.md), utilizando
[RFC_TEMPLATE.md](templates/RFC_TEMPLATE.md).
Para solicitar su ejecución basta un prompt que identifique el archivo adjunto
o su ruta, por ejemplo «Ejecutar la RFC adjunta» o «Ejecutar la RFC ruta/RFC.md».
No se requiere una TASK independiente para iniciar la ejecución.
La solicitud no sustituye la aprobación exigida por el
[ciclo de vida de la RFC](artefacts/RFC.md#ciclo-de-vida).

La propiedad de información de cada familia se define en
[ARTEFACTS.md](ARTEFACTS.md#familias-y-propiedad-de-información).

La materialización de G, REQ y AC se define en [GOAL.md](artefacts/GOAL.md),
[REQUIREMENT.md](artefacts/REQUIREMENT.md) y [ACCEPTANCE_CRITERION.md](artefacts/ACCEPTANCE_CRITERION.md),
con reglas comunes en [EVALUATION.md](artefacts/EVALUATION.md).
La aplicación de INV se rige por
[INVARIANT.md](artefacts/INVARIANT.md#aplicación-y-evaluación-por-ejecución).
El registro del trabajo de ACT se define en [ACTION.md](artefacts/ACTION.md).
El seguimiento de riesgos del proyecto, independiente del cierre de las RFC,
se define en [RISK.md](artefacts/RISK.md).

Los artefactos residen en sus directorios de proyecto; la instancia los
relaciona conforme a [FUNDATIONS.md, norma 1](FUNDATIONS.md#norma-1).
La ubicación de G, REQ, AC y ACT se define en
[NOMENCLATURE.md](NOMENCLATURE.md#elementos-internos).
La ubicación de los demás artefactos requiere su normativa específica.

## Estructura inicial del proyecto

Al crear un proyecto se generan `rfcs/`, `instances/` y `standards/` en su raíz.
La estructura interna y los directorios adicionales se definen por separado.

## Actores y estándares

Los actores, sus etiquetas y la distinción entre elegibilidad, autorización
y herramientas de registro se definen en [ACTORS.md](ACTORS.md).

Los estándares del proyecto deben estar versionados y cada ejecución debe
permitir identificar las versiones aplicadas. Su almacenamiento y el mecanismo
de identificación de versiones quedan pendientes de especificación.

## Desarrollo normativo pendiente

Quedan por definir los formatos de WORKFLOW y de las instancias, las relaciones
entre artefactos, la identidad de los elementos internos, el contrato de los
artefactos derivados, el procedimiento de verificación y el papel del HARNESS.
También quedan por definir las condiciones de cierre y su comprobación.
