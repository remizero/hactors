# Viewer de HACTORS v2

## Presentación

El viewer reutiliza Success y la configuración declarativa del viewer de v1.
Su adaptador utiliza `QueryController`, en el paquete de la CLI de v2, para
consultar proyectos, manifiestos y RFC sin escribir datos.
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

Esta importación no incorpora operaciones de escritura ni navegación de
ejecuciones. La aplicación registra únicamente GET; el antiguo POST de
activación de proyecto devuelve 405. Las funciones adicionales necesitan
operaciones de controlador y contratos de datos de v2.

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
