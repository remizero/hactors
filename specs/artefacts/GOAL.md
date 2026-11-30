# Objetivo en ejecución — G

## Definición y finalidad

G registra el avance y la evaluación de un objetivo durante una ejecución.
La definición pertenece a [RFC.md](RFC.md#contenido); G es propietario de su
conclusión de cumplimiento en ese contexto.

## Identidad y estructura

Su identidad y ubicación se rigen por
[NOMENCLATURE.md](../NOMENCLATURE.md#objetivos-en-ejecución).
La estructura YAML es [G_TEMPLATE.yaml](../templates/G_TEMPLATE.yaml).
Sus campos y correspondencia se definen en
[EVALUATION.md](EVALUATION.md#alcance-y-estructura-común).
Su elemento de origen se resuelve en la sección Objetivos de la RFC.

## Descripción e integridad

Se aplican las reglas de
[EVALUATION.md](EVALUATION.md#resolución-e-integridad).

## Lifecycle

Se aplican el [Lifecycle común](EVALUATION.md#lifecycle), las reglas de
[reevaluación](EVALUATION.md#reevaluación-y-conservación) y de
[autorización](EVALUATION.md#evaluación-y-autorización).

## Requerimientos y cobertura

Los REQ concretan el objetivo conforme a
[REQUIREMENT.md](REQUIREMENT.md#relación-con-g).
La relación con G debe declararse, no deducirse por proximidad en el documento.
La cobertura parcial es una proyección de las partes evaluadas; no constituye
un valor adicional de `assessment` ni un porcentaje implícito de cumplimiento.

Una parte necesaria no resuelta impide acreditar el cumplimiento completo;
una evaluación final sin soporte para decidir es inconclusa. El incumplimiento
acreditado de una parte necesaria puede justificar una conclusión negativa.
El número de REQ favorables no sustituye la comprobación de suficiencia de G.

## Evidencias y hallazgos

Se aplica [EVALUATION.md](EVALUATION.md#soporte-y-relaciones).
G puede consultar el recorrido de comprobación de sus REQ y AC sin duplicar
las relaciones ya declaradas en esos artefactos o en sus fuentes de origen.

## Desarrollo pendiente

Se aplica [EVALUATION.md](EVALUATION.md#desarrollo-pendiente).
La suficiencia del conjunto de REQ para un G debe quedar expresada en su
especificación antes de automatizar la propagación de resultados.
