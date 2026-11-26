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

Cada ejecución concreta tiene una identidad conforme a
[NOMENCLATURE.md](NOMENCLATURE.md#instancias-de-ejecución).
Se aloja en `projects/<proyecto>/instances/<identificador-de-ejecución>/`.

La ejecución relaciona lo solicitado, los artefactos utilizados o creados,
las acciones realizadas y los resultados. Su finalización pertenece a la
instancia; una RFC puede participar en varias ejecuciones.

## Inicio y desarrollo

El primer paso es crear una RFC conforme a [RFC.md](RFC.md), utilizando
[RFC_TEMPLATE.md](templates/RFC_TEMPLATE.md).
La ejecución del trabajo especificado requiere que la RFC esté aprobada.

La propiedad de información de cada familia se define en
[ARTIFACTS.md](ARTIFACTS.md#familias-y-propiedad-de-información).

G, REQ, AC, INV y ACT de la RFC dan origen durante la ejecución a artefactos
vinculados a sus elementos de origen. Estos conservan la referencia a la
definición aprobada y registran la información propia de esa ejecución.

Los artefactos residen en sus directorios de proyecto; la instancia los
relaciona conforme a [FUNDATIONS.md, norma 1](FUNDATIONS.md#norma-1).
`actions/` aloja las ACT, `evidence/` las EVD y `findings/` los FND.

## Actores y estándares

El sistema distingue humanos, IA y herramientas, y debe diferenciar las acciones
autónomas de las reservadas a un actor. La asignación concreta de permisos
queda pendiente de su normativa; este documento no la presupone.

Los estándares del proyecto deben estar versionados y cada ejecución debe
permitir identificar las versiones aplicadas. Su almacenamiento y el mecanismo
de identificación de versiones quedan pendientes de especificación.

## Desarrollo normativo pendiente

Quedan por definir los formatos de WORKFLOW y de las instancias, las relaciones
entre artefactos, la identidad de los elementos internos, el contrato de los
artefactos derivados, el procedimiento de verificación y el papel del HARNESS.
También quedan por definir las condiciones de cierre y su comprobación.
