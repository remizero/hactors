# Artefactos

## Definición

Un artefacto organiza información especializada y puede tener identidad propia
y relacionarse con cero, uno o varios artefactos.

Este documento fija la autoridad de las fuentes y su conservación.
La nomenclatura se define en [NOMENCLATURE.md](NOMENCLATURE.md).
El contenido y los estados propios de cada familia corresponden
a su especificación. Para las RFC, véase [RFC.md](artefacts/RFC.md).
La participación en las ejecuciones corresponde a
[HACTORS_SYSTEM.md](HACTORS_SYSTEM.md#modelo-y-ejecución).

## Familias y propiedad de información

- RFC: [definición y finalidad](artefacts/RFC.md#definición-y-finalidad).
- G: [evaluación de un objetivo en una ejecución](artefacts/GOAL.md#definición-y-finalidad).
- REQ: [evaluación de un requerimiento](artefacts/REQUIREMENT.md#definición-y-finalidad).
- AC: [condición y evaluación de aceptación](artefacts/ACCEPTANCE_CRITERION.md#definición-y-finalidad).
- INV: [propiedad que debe preservarse](artefacts/INVARIANT.md#definición-y-finalidad).
- RISK: [riesgo y valoraciones del proyecto](artefacts/RISK.md#definición-y-finalidad).
- TASK: trabajo solicitado y especificación a la que responde.
- PLAN: organización del trabajo y sus dependencias.
- ACT: [realización del trabajo y resultado operativo](artefacts/ACTION.md#definición-y-finalidad).
- ADR: registro de una decisión y su justificación.
- HRN: receta reproducible del harness que debe construirse.
- EVD: registro de lo que ocurrió realmente y del soporte que lo acredita.
- FND: desviación o problema identificado y contexto de su observación.

Las reglas comunes de G, REQ y AC se definen en [EVALUATION.md](artefacts/EVALUATION.md).

## Tipos de RFC

- F: feature.
- I: integration.
- A: analysis.
- D: documentation.
- FX: fix.
- IM: implementation.
- T: test.

## Autoridad

Cada artefacto es autoritativo únicamente sobre la información que su
especificación le asigna. Las referencias a su información se rigen por
[FUNDATIONS.md, norma 1](FUNDATIONS.md#norma-1).

Las normas de `specs/` prevalecen sobre los estándares de proyecto.
Un estándar de proyecto no puede invalidar una obligación del sistema.

El artefacto persistido prevalece sobre el grafo o la vista que lo representa.
Una representación derivada no modifica ni sustituye su fuente.

La evidencia registrada prevalece sobre una declaración de cumplimiento
respecto del hecho que acredita y dentro del contexto observado.
Una declaración de cumplimiento debe poder remitirse a su evidencia.

Ninguna fuente se corrige en silencio. Una contradicción debe registrarse
con las fuentes implicadas y su resolución justificada.
Si constituye una desviación o problema, debe registrarse como hallazgo.

## Conservación

Los artefactos sustituidos y los antecedentes de una ejecución se conservan.
Su conservación no permite presentarlos como información vigente.

La conservación de identidades se rige por
[NOMENCLATURE.md](NOMENCLATURE.md#correlativos).

La sustitución de una RFC se rige por [RFC.md](artefacts/RFC.md#sustitución).

Lo observado conserva el contexto de su observación aunque desaparezca
lo que lo produjo. Una corrección posterior debe preservar la observación
anterior e identificar qué corrige y en qué se fundamenta.

## Restricciones

- No deducir autoridad de la ubicación o antigüedad de un artefacto.
- No atribuir a un artefacto datos cuya autoridad corresponde a otra fuente.
- No resolver una contradicción sin registrar la resolución.
- No usar una vista o un grafo como sustituto de los artefactos persistidos.
