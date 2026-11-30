[x] Definir la finalidad, identidad, contenido y ciclo de vida de las RFC en specs/RFC.md.
[x] Crear la plantilla Markdown de RFC en specs/RFC_TEMPLATE.md, sin instrucciones de uso.
[x] Definir la base del sistema de ejecución en specs/HACTORS_SYSTEM.md.
[x] Definir la autoridad y conservación de los artefactos en specs/ARTIFACTS.md.
[x] Actualizar las referencias a la plantilla RFC trasladada a specs/templates/.
[x] Centralizar la norma de no duplicación en specs/FUNDATIONS.md y referenciarla desde las normas existentes.
[x] Incorporar en ARTIFACTS.md los tipos de RFC antes de las familias y referenciarlos desde RFC.md.
[x] Crear NOMENCLATURE.md y centralizar las reglas de nombres e identificadores existentes.
[x] Implementar un controlador RFC reutilizable con creación, actualización proposed y asignación persistente de identidades.
[x] Implementar los comandos modulares create-rfc y update-rfc y documentar su uso.
[x] Verificar creación, actualización, restricciones y concurrencia mediante pruebas aisladas.
[x] Implementar create-project con project.yaml y controlador reutilizable.
[x] Centralizar los contadores en project.yaml e integrar la creación de RFC.
[x] Documentar y verificar proyectos, contadores y compatibilidad con el registro anterior.
[x] Centralizar la documentación de la CLI en docs/CLI.md con presentación, opciones y ejemplos por comando.
[x] Crear commits separados de normativa, comandos CLI y documentación, verificando cada etapa.
[x] Normar la solicitud por prompt y el contenedor por RFC con ejecuciones numeradas localmente.
[x] Crear rfcs/, instances/ y standards/ al inicializar un proyecto y documentar la estructura.
[x] Crear el proyecto hactors mediante la CLI para gestionar el desarrollo de HACTORS v2.
[x] Crear y verificar una RFC inicial de ejecución trazable y visualización para el proyecto hactors.
[x] Importar Success y la configuración del viewer de v1 sin trasladar su entorno virtual ni archivos de ejecución.
[x] Adaptar la lectura del viewer a HACTORS v2 y separar su presentación en plantillas modulares.
[x] Recrear el entorno del viewer, documentar el arranque y verificar su funcionamiento aislado de v1.
[x] Enlazar los totales del viewer con listados centrales extensibles de proyectos, RFC e inconsistencias.
[x] Consolidar progresivamente los cambios de instancias, proyectos y viewer en commits de v2.
[x] Actualizar la normativa RFC con orígenes humanos y agentes, draft y transiciones humanas permitidas.
[x] Implementar creación según actor y transition-rfc con validación estructural y de sustitución, sin modificar el viewer.
[x] Verificar estados y sustituciones, actualizar la guía CLI y crear el commit exclusivamente en v2.
[x] Mostrar y ejecutar transiciones RFC desde el viewer con selección de sucesora y validación compartida.
[x] Permitir draft → approved y draft → superseded en la normativa, CLI y operaciones del viewer.
[x] Separar el control RFC en registros individuales con migración segura del estado e historial existentes.
[x] Adaptar y verificar CLI y viewer con acceso directo a cada registro y documentar su asociación.
[x] Consolidar en commits separados la normativa, CLI, registro del proyecto, operaciones web y documentación.
[x] Definir G y su plantilla YAML con referencia de origen, integridad y estados de evaluación.
[x] Integrar G en la normativa existente y verificar plantilla, referencias y límite de líneas.
[x] Permitir a humanos y agentes actualizar la evaluación de G y distinguirla de la autorización de avance.
[x] Centralizar las reglas comunes de referencia, integridad y evaluación de G, REQ y AC.
[x] Definir REQ y AC con sus plantillas YAML, relaciones y condiciones de aceptación independientes de TEST.
[x] Integrar la normativa nueva y verificar esquemas, referencias y límites de líneas.
[x] Definir INV con fuentes normativas, pertenencia, catálogo común, aplicabilidad y vigencia.
[x] Integrar INV en la normativa existente y verificar coherencia, enlaces y límite de líneas.
[x] Excluir projects/ de Git y retirar su contenido del índice conservando los archivos locales.
[x] Definir ACT y sus plantillas con ciclo de vida, historial y procedencia retrospectiva.
[x] Integrar ACT en la normativa y verificar plantillas, enlaces y límites de líneas.
[x] Agrupar la normativa de artefactos en specs/artefacts/ y trasladar el índice a ARTEFACTS.md en la raíz.
[x] Ajustar referencias y verificar enlaces, plantillas y compatibilidad de la CLI tras la reorganización.
[x] Mantener ARTEFACTS.md en specs/ y ajustar sus referencias y consumidores.
[x] Definir el núcleo, las extensiones condicionadas y el orden de las secciones de RFC.
[x] Reducir la plantilla RFC y añadir fragmentos de extensión sin instrucciones incrustadas.
[x] Adaptar y verificar la CLI y su documentación para componer las secciones de RFC.
[x] Definir actores, etiquetas, elegibilidad y responsabilidades en specs/ACTORS.md.
[x] Integrar actores en la normativa existente y verificar coherencia, enlaces y límites de líneas.
[x] Normar RISK con pertenencia al proyecto, revisiones, valoración contextual e historial con fecha y hora.
[x] Crear las plantillas YAML de RISK e integrar identidad, referencias y condiciones de inclusión en RFC.
[x] Verificar coherencia, plantillas, enlaces y límite de líneas de la normativa de RISK.
