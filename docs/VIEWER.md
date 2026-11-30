# Viewer de HACTORS v2

## Presentación

El viewer reutiliza Success y la configuración declarativa del viewer de v1.
Su adaptador utiliza `QueryController`, en el paquete de la CLI de v2, para
consultar proyectos, manifiestos y RFC sin escribir datos. Las transiciones
solicitadas desde el panel de operaciones utilizan `RfcController`, compartido
con la CLI.
No necesita importar el paquete CLI de v1 ni cargar su estado activo.

## Instalación y configuración

Desde la raíz de HACTORS v2:

```bash
bash tools/viewer/setup.sh
```

El instalador crea un entorno propio y conserva los `.env` existentes.
Si faltan, los genera desde `success/env.example` y `apps/hactors/env.example`.
Las dependencias se declaran en `tools/viewer/requirements.txt`; la CLI se
instala en modo editable desde `tools/cli/` del mismo worktree.

La importación conserva los `.env` locales de v1, con `HACTORS_ROOT` ajustado
a la raíz de v2. Esos archivos están excluidos de Git; no deben publicarse
como ejemplos de configuración. Los ejemplos distribuidos conservan la opción
vacía para detectar la raíz desde la ubicación del viewer.

Success se configura mediante sus variables declarativas, entre ellas
`APP_HOST`, `APP_PORT`, `SUCCESS_MAIN_APP`, `SUCCESS_ENABLE_VIEW` y
`SUCCESS_ENABLE_REST`. El adaptador comprueba que `HACTORS_ROOT`, si se declara,
coincida con la raíz que contiene este viewer.

## Arranque

```bash
tools/viewer/.venv/bin/python tools/viewer/wsgi.py
```

`wsgi.py` fija el directorio de trabajo para que Success resuelva sus archivos
de configuración. El servidor utiliza el host y puerto declarados en `.env`.
Si el puerto está ocupado por v1, utiliza otro en la configuración local de v2.

Para una comprobación local en otro puerto y sin recarga automática:

```bash
cd tools/viewer
.venv/bin/python -m flask --app wsgi:app run --host 127.0.0.1 --port 5001 --no-reload --no-debugger
```

## Navegación disponible

- `/`: proyectos, número de RFC e inconsistencias detectadas.
- `/?proyecto=hactors`: manifiesto y RFC del proyecto seleccionado.
- `/?proyecto=hactors&documento=RFC-IM00001`: contenido Markdown de la RFC.
- `/?lista=projects`: listado central de todos los proyectos.
- `/?lista=rfcs`: listado central de RFC, identificadas también por su proyecto.
- `/?lista=problems`: listado central de inconsistencias y su proyecto de origen.

Las tarjetas de totales enlazan a estos listados globales, incluso al consultar
un proyecto o una RFC. La tarjeta seleccionada se destaca y cada fila permite
abrir el proyecto o documento correspondiente. Un total cero abre una lista vacía.
Las categorías se proporcionan desde `QueryController._collections`: al añadir
una colección con sus filas, el total y el listado se dibujan sin añadir
condiciones específicas en las plantillas.

Los nombres e identidades de los ejemplos deben sustituirse por los existentes.
La selección es propia de la URL; no modifica un proyecto activo global.
Las referencias locales del Markdown se muestran tal como fueron escritas:
la navegación web hacia documentación normativa enlazada aún no está adaptada.

La navegación de ejecuciones sigue pendiente. El antiguo POST de activación
de proyecto no se conserva; el POST actual solo tramita transiciones RFC.

## Operaciones de una RFC

Al abrir un documento, el panel derecho consulta las transiciones disponibles
mediante `RfcController.transition_options`. El estado se extrae del Markdown;
no se mantiene una copia editable en YAML o JSON para decidir las operaciones.
La conversión a HTML se utiliza solo para la presentación del contenido.
Las reglas de estados se definen en [RFC.md](../specs/artefacts/RFC.md#ciclo-de-vida).
La comprobación del estado previamente observado lee el registro individual
de esa RFC, cuya ubicación define
[NOMENCLATURE.md](../specs/NOMENCLATURE.md#registros-de-control-rfc).
La migración desde el registro global se describe en
[CLI.md](CLI.md#persistencia-y-límites).

Esta separación no cambia aún el barrido de proyectos y documentos del modelo
de lectura para los totales y listados. La paginación y los índices derivados
quedan pendientes; no deben confundirse con el registro de control individual.

Los botones envían una solicitud explícita de actor humano. El servidor vuelve
a validar la RFC, su estado y el registro persistido antes de realizar la operación.
El formulario lleva una marca de sesión y la revisión del documento mostrado:
si la RFC cambia entre la lectura y la aceptación, la solicitud se rechaza.
Estas marcas no constituyen autenticación del operador.

«Sustituir RFC…» abre un segundo paso con un selector de archivo `.md`, un
botón de aceptación y un enlace para cancelar. Seleccionar o cancelar no cambia
el estado. El archivo seleccionado debe corresponder a una RFC ya incorporada
al mismo proyecto, coincidir con su contenido persistido y satisfacer
[las reglas de sustitución](../specs/artefacts/RFC.md#sustitución).
La selección no importa ni modifica la RFC sucesora. Se admite un máximo de 1 MiB.
Al aceptar se asigna la referencia y se fija el estado en la misma operación.

Una operación satisfactoria redirige al documento y muestra su resultado;
los rechazos mantienen el documento sin cambios y muestran el motivo.

## Organización

- `success/`: infraestructura importada, sin modificaciones de código.
- `apps/hactors/*.json`: declaración de rutas, blueprints y extensiones.
- `apps/hactors/services/view/viewer/v1/render/projects/`: adaptador HTTP.
- `apps/hactors/modules/hactors/v1/view/controllers/Projects.py`: presentación
  y conversión a HTML; delega la lectura al controlador compartido.
- `apps/hactors/templates/`: base, página y fragmentos de presentación.
- `apps/hactors/static/viewer.css`: estilos extraídos de la plantilla original.

`v1` en las rutas internas identifica la versión de servicio heredada de
Success; no implica dependencia de la CLI de HACTORS v1.

## Comprobaciones

Desde `tools/viewer/`, con el entorno instalado:

```bash
.venv/bin/python -m unittest discover -s tests -v
```

Estas comprobaciones utilizan el cliente HTTP de Flask, no abren un puerto
y verifican que la consulta no altere archivos del proyecto. La prueba de
navegación utiliza el proyecto `hactors` y su RFC inicial existentes en v2.

La suite de los controladores y de la CLI se ejecuta conforme a
[CLI.md](CLI.md#verificación).
