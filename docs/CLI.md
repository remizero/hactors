# CLI de HACTORS

## Presentación

La CLI permite gestionar proyectos y sus RFC desde el terminal. Los comandos
comparten controladores de aplicación reutilizables por el futuro viewer.

- [Instalación](#instalación).
- [Opciones globales y ayuda](#opciones-globales-y-ayuda).
- [create-project](#create-project).
- [create-rfc](#create-rfc).
- [update-rfc](#update-rfc).
- [transition-rfc](#transition-rfc).
- [Opciones de contenido](#opciones-de-contenido).
- [Controlador reutilizable](#controlador-reutilizable).
- [Persistencia y límites](#persistencia-y-límites).

Requiere Python 3.10 o posterior en Linux/macOS y PyYAML 6 o posterior.
La CLI utiliza la normativa y la plantilla de la raíz seleccionada.

## Instalación

Desde la raíz de HACTORS, crear y activar un entorno virtual propio:

```bash
python3 -m venv tools/cli/.venv
source tools/cli/.venv/bin/activate
python -m pip install -e tools/cli
hactors --help
```

También puede ejecutarse desde `tools/cli/` sin instalar el paquete, si PyYAML ya está disponible:

```bash
python3 -m hactors_cli --help
```

## Opciones globales y ayuda

Sintaxis general:

```bash
hactors [--root RUTA] [--json] COMANDO [OPCIONES]
```

- `--root RUTA`: selecciona la raíz de HACTORS. Si se omite, se busca desde el
  directorio actual hacia sus padres mediante la ubicación de la plantilla RFC.
- `--json`: devuelve `identity`, `path` y `content` en JSON. Los errores de
  operación se escriben en stderr como un objeto con la clave `error`.
- `-h`, `--help`: muestra la ayuda general o la del comando seleccionado.

Las opciones globales se colocan antes del comando:

```bash
hactors --root /ruta/hactors-v2 --json create-project --name ejemplo
hactors --help
hactors create-rfc --help
```

Sin `--json`, una operación satisfactoria imprime la ruta del archivo generado
o actualizado. El código de salida es 0 si termina correctamente, 1 ante un
error de operación y 2 ante argumentos inválidos. Los errores de argumentos
los presenta el analizador de la CLI como texto, también con `--json`.

## create-project

Crea un directorio de proyecto y su manifiesto.

Opciones:

- `--name NOMBRE`: obligatorio; nombre del proyecto y de su directorio.
- `--description TEXTO`: opcional; descripción, vacía por defecto.
- Las [opciones globales](#opciones-globales-y-ayuda) también son aplicables.

Ejemplo:

```bash
hactors create-project --name cosa --description "Proyecto COSA"
```

Crea `projects/cosa/project.yaml` con `name`, `description`, `created_at` en UTC
y `counters` a cero, y genera los directorios de la
[estructura inicial del proyecto](../specs/HACTORS_SYSTEM.md#estructura-inicial-del-proyecto).
El directorio técnico `.hactors/` contiene el archivo de bloqueo de operaciones.
Un directorio de proyecto
existente no se sobrescribe. Los nombres admiten letras ASCII, números, guion
y guion bajo, comenzando por una letra o número.

`counters` conserva el último correlativo reservado, no la cantidad de archivos
existentes. Las claves de RFC se obtienen de los tipos definidos en
[ARTEFACTS.md](../specs/ARTEFACTS.md#tipos-de-rfc); las demás corresponden
a las familias independientes actuales. No se incorpora una familia TEST.

No se añaden todavía campos de responsables, estado, repositorio o versión:
su semántica puede definirse cuando haya una necesidad concreta.

El viewer puede usar `ProjectController(root).create(name, description)`;
recibe un `ProjectResult` con identidad, ruta y contenido.

## create-rfc

Crea una RFC en `projects/<proyecto>/rfcs/` a partir de la
[plantilla](../specs/templates/RFC_TEMPLATE.md), con su identidad asignada.
La creación incluye el núcleo mínimo. Las secciones condicionadas se incorporan
al aportar su contenido mediante las opciones de sección, según
[la estructura normativa](../specs/artefacts/RFC_STRUCTURE.md#orden-y-condiciones-de-inclusión).

Opciones:

- `--project NOMBRE`: obligatorio; proyecto de destino. Si no existe, se crea
  implícitamente con su manifiesto.
- `--type TIPO`: obligatorio; uno de los
  [tipos admitidos](../specs/ARTEFACTS.md#tipos-de-rfc).
- `--title TEXTO`: obligatorio; título que se incorpora al nombre y encabezado.
- `--actor agent|human`: actor declarado; `agent` por defecto.
- `--status ESTADO`: estado inicial; `proposed` por defecto. Los valores por
  actor se definen en [RFC.md](../specs/artefacts/RFC.md#ciclo-de-vida).
- `--supersedes IDENTIFICADOR`: opcional; referencia a una RFC existente en
  `proposed` o `draft`, estructuralmente válida y sin sucesora asignada.
- Las [opciones de contenido](#opciones-de-contenido) son opcionales.

Ejemplo mínimo, desde la raíz con el entorno activado:

```bash
hactors create-rfc --project cosa --type IM --title "Servidor de inferencia"
```

Creación humana con estado inicial explícito:

```bash
hactors create-rfc --project cosa --type IM --title "Especificación revisada" \
  --actor human --status draft
```

`--actor human --status approved` registra una creación ya aprobada por el
humano; la CLI no evalúa si el contenido es suficiente ni toma esa decisión.

Ejemplo con contenido inicial:

```bash
hactors create-rfc --project cosa --type IM --title "Adaptador de inferencia" \
  --field 'scope=Inferencia local' \
  --field 'proposed_by=remizero' \
  --section 'Contexto=El proyecto requiere un backend intercambiable.'
```

## update-rfc

Completa campos o sustituye secciones de una RFC existente mientras su estado
permite editarla conforme a [RFC.md](../specs/artefacts/RFC.md#ciclo-de-vida).

Opciones:

- `--project NOMBRE`: obligatorio; proyecto al que pertenece la RFC.
- `--rfc IDENTIFICADOR`: obligatorio; identidad sin título ni extensión.
- Debe suministrarse al menos un campo o sección mediante las
  [opciones de contenido](#opciones-de-contenido).

Los ejemplos siguientes suponen que la primera RFC creada obtuvo
`RFC-IM00001`; debe utilizarse la identidad realmente asignada.

```bash
hactors update-rfc --project cosa --rfc RFC-IM00001 \
  --field 'scope=Inferencia local'

hactors update-rfc --project cosa --rfc RFC-IM00001 \
  --section 'Contexto=El proyecto requiere inferencia local.'

hactors update-rfc --project cosa --rfc RFC-IM00001 \
  --section-file 'Arquitectura propuesta=arquitectura.md'
```

El último ejemplo requiere un archivo `arquitectura.md` con el contenido de la
sección. Las rutas de entrada se interpretan desde el directorio actual.

## transition-rfc

Registra una de las [transiciones permitidas](../specs/artefacts/RFC.md#ciclo-de-vida).
La RFC debe existir en el proyecto y satisfacer la estructura de la plantilla:
identidad, encabezado, metadata completa, tipo, fecha y secciones en su orden.
La misma comprobación se aplica a documentos incorporados manualmente.

Opciones:

- `--project NOMBRE`: obligatorio; proyecto existente.
- `--rfc IDENTIFICADOR`: obligatorio; identidad de la RFC.
- `--to draft|approved|superseded`: obligatorio; estado solicitado.
- `--actor human|agent`: obligatorio; solo se admite `human` para transicionar.
- `--superseded-by IDENTIFICADOR`: opcional, exclusivo de `--to superseded`;
  asigna la sucesora antes de fijar el estado en la misma escritura del documento.

Ejemplo de avance de una RFC desde `proposed` hasta su aprobación:

```bash
hactors transition-rfc --project cosa --rfc RFC-IM00001 --to draft --actor human
hactors transition-rfc --project cosa --rfc RFC-IM00001 --to approved --actor human
```

Ambas transiciones pueden ejecutarse consecutivamente; también se permite
aprobar directamente desde `proposed`. Para sustituir otra RFC en `proposed`
o `draft`:

```bash
hactors create-rfc --project cosa --type IM --title "Propuesta sucesora" \
  --supersedes RFC-IM00002
hactors transition-rfc --project cosa --rfc RFC-IM00002 \
  --to superseded --superseded-by RFC-IM00003 --actor human
```

El último ejemplo supone que la creación asignó `RFC-IM00003`; debe usarse la
identidad que realmente devuelva. Si `superseded_by` ya está asignado en la RFC,
puede omitirse la opción. Una referencia vacía, `null`, inexistente, ambigua,
a la propia RFC o a una sucesora inválida se rechaza. La coherencia del enlace
inverso se rige por [RFC.md](../specs/artefacts/RFC.md#sustitución); no se modifica la sucesora.
Los contadores no se consumen al transicionar.

El estado observado y el historial se conservan en el
[registro de control de la RFC](../specs/artefacts/RFC.md#registro-de-control), con actor
declarado, fecha UTC, origen y destino en cada operación registrada.
`--actor` no autentica a quien invoca la CLI: un agente podría falsear esa
declaración. El control de identidad del operador sigue sin implementarse.
Las operaciones web reutilizan este controlador; véase
[VIEWER.md](VIEWER.md#operaciones-de-una-rfc).

## Opciones de contenido

Compartidas por `create-rfc` y `update-rfc`:

- `--field CLAVE=VALOR`: campo de metadata, con texto de una línea.
- `--section ENCABEZADO=TEXTO`: contenido completo de una sección.
- `--section-file ENCABEZADO=ARCHIVO`: contenido de sección leído de un archivo UTF-8.
- `--data ARCHIVO`: archivo JSON UTF-8 con los objetos opcionales `metadata` y `sections`.

`--field`, `--section` y `--section-file` pueden repetirse con claves distintas.
Una sección se sustituye completa, incluidas sus subsecciones.
Los encabezados se toman literalmente de la
[plantilla mínima](../specs/templates/RFC_TEMPLATE.md) y de los
[fragmentos de extensión](../specs/templates/RFC_EXTENSIONS_TEMPLATE.md).
Una extensión ausente se inserta en el orden normativo, independientemente del
orden de las opciones; requiere contenido no vacío. Si existe, se sustituye.
Por ejemplo, `--section 'Contratos e interfaces=Formato JSON versionado.'`
incorpora esa sección sin exigir arquitectura ni contratos ABI.
La CLI comprueba encabezados, unicidad y orden; no decide automáticamente
qué extensiones exige la naturaleza del cambio ni si el contenido es suficiente.
Las RFC con el formato histórico se reconocen y conservan su estructura;
no se migran al leerlas, editarlas o cambiar su estado.

`--data archivo.json` admite un objeto como este; JSON es solo un formato de
entrada opcional, el artefacto persistido sigue siendo Markdown puro:

```json
{
  "metadata": {"scope": "Inferencia local", "proposed_by": "remizero"},
  "sections": {
    "Contexto": "El proyecto necesita un backend intercambiable.",
    "Objetivos": "### G-01\n\nPermitir inferencia local."
  }
}
```

Los campos y secciones de línea de comandos prevalecen sobre los del JSON.
No se admite definir una misma sección mediante texto o JSON y también mediante
`--section-file`. Las claves desconocidas y los campos `status`, `type`,
`supersedes` y `superseded_by` se rechazan en `--field` o `--data`; se utilizan
las opciones específicas de creación y transición.
Los valores de metadata deben ser texto de una línea, también en el JSON.
El contenido de sección puede contener subsecciones `###`, pero no encabezados
`#` o `##`, que modificarían la estructura del documento.
Los identificadores locales del ejemplo son ilustrativos: su sintaxis normativa
sigue pendiente en [NOMENCLATURE.md](../specs/NOMENCLATURE.md#elementos-internos).

## Controlador reutilizable

```python
from hactors_cli import RfcController

controller = RfcController("/ruta/hactors")
result = controller.create("cosa", "IM", "Servidor de inferencia",
                           fields={"scope": "Inferencia local"})
controller.update("cosa", result.identity,
                  sections={"Contexto": "Backend intercambiable."})
```

El viewer puede llamar al controlador sin invocar procesos ni analizar stdout.
Recibe `RfcResult` (identidad, ruta y contenido); los errores de dominio usan
`RfcError`. La CLI es un adaptador y no contiene reglas del dominio.

## Persistencia y límites

Se crea `projects/<proyecto>/rfcs/` si es necesario. La creación implícita de
proyectos por `create-rfc` utiliza la misma inicialización que
[create-project](#create-project). Los proyectos ya existentes no se reorganizan.
El manifiesto es la única fuente de los contadores. Cada RFC tiene un registro
individual conforme a [NOMENCLATURE.md](../specs/NOMENCLATURE.md#registros-de-control-rfc).
Las operaciones cargan únicamente los registros de la RFC y, si corresponde,
su antecedente o sucesora. `rfc.lock` sigue coordinando los escritores del
proyecto para proteger los contadores y las operaciones relacionadas.
Los huecos tras una reserva fallida se conservan y los documentos existentes
se examinan antes de asignar la siguiente identidad. Deben preservarse los registros
al trasladar el proyecto junto con `project.yaml`; los contadores no se pueden
reconstruir desde archivos eliminados.

El antiguo `.hactors/rfc-state.json` se migra bajo bloqueo a los archivos
individuales, conservando estados, hashes e historial. Los contadores antiguos,
si existen, pasan a `project.yaml` conservando el mayor valor. Solo se retira
el archivo global después de verificar los registros persistidos; una migración
interrumpida se puede reanudar y un conflicto se rechaza sin sobrescribirlo.
Las operaciones de escritura migran automáticamente si encuentran el formato
anterior. Para migrar antes de abrir el viewer, desde la raíz con el entorno
de la CLI activado:

```bash
python -c 'from hactors_cli import RfcController; RfcController(".").migrate_records("hactors")'
```

La consulta de operaciones es de solo lectura: si encuentra el registro global
solicita esa migración, en lugar de leerlo completo o migrarlo durante un GET.
No deben ejecutarse versiones antiguas de la CLI contra los registros migrados.

`update-rfc` no permite cambios de estado, tipo ni sustitución.
Se rechazan actualizaciones de RFC cuyo estado actual sea terminal y se recuerda
ese estado para detectar una reversión posterior al observarla de nuevo.
Esto no acredita una revisión de confianza: editar simultáneamente documentos y
registro o revertir un estado antes de observarlo requiere el control histórico
de CLI/CI previsto en [RFC.md](../specs/artefacts/RFC.md#comprobación-de-inmutabilidad),
todavía no implementado. El bloqueo tampoco coordina editores externos.

La creación por defecto produce una propuesta; los estados iniciales alternativos
requieren la declaración humana descrita en [create-rfc](#create-rfc).
Los campos y secciones vacíos se conservan; la CLI no comprueba suficiencia
semántica ni inventa requisitos o resultados.

## Verificación

Desde `tools/cli/`:

```bash
python3 -m unittest discover -s tests -v
```
