# Revisión integral de M03

**Curso:** SAC01 · **Fecha:** 2026-12-21 · **Revisor:** Codex / University Tutor · **Estado:** revisión de borradores; no representa aprobación curricular.

## Dictamen

Los siete planes y sus siete guías de aplicación tienen una secuencia utilizable, se relacionan con C06 y mantienen como caso integrador la app de gestión del taller. Se conserva el estado `DRAFT_FOR_REVIEW` porque la ruta tiene tres asignaciones de lectura que requieren decisión curricular, y algunas evaluaciones/alcances siguen siendo propuestas. No se acredita el aprendizaje del estudiante por la existencia de estos materiales.

## Hallazgos por criterio

| Criterio | Estado | Hallazgo |
|---|---|---|
| Cobertura de la ruta M03 | PASS | Hay plan y aplicación para CL03.01.01, CL03.02.01, CL03.03.01–03, CL03.04.01 y CL03.05.01. El índice coincide. |
| Competencia y progresión | PASS | CL03.01–02 explican fundamentos/modelado OO; CL03.03 aplica modelos estructurales por nivel; CL03.04 aplica comportamiento; CL03.05 integra vistas/documentación. C06 es la competencia de la matriz. |
| Enfoque al proyecto | PASS | Los ejemplos se basan en cotización, pedidos, producción y la arquitectura actual/objetivo del taller. Las guías separan explícitamente requisitos futuros de implementación observada. |
| Estructura pedagógica | PASS | En cada plan aparecen guía docente, material para estudiante, teoría, ejemplo, actividad, ejercicio, tarea, evaluación, retroalimentación, recursos y control académico. Las guías de aplicación se encuentran bajo `Aplicacion/`. |
| Traslape entre clases | PASS | CL03.01 enseña propósito/nivel de modelos; CL03.02 conceptos OO; CL03.03.01 estructura de clases; CL03.03.02 módulos/interfaces; CL03.03.03 nodos/artefactos; CL03.04 secuencia y estados; CL03.05 selección y documentación de vistas. Hay vocabulario compartido, pero cada clase lo usa para una pregunta distinta. |
| Think Python 3.ª ed. caps. 14–17 | PASS | La tabla de contenido del autor los identifica como clases y funciones, clases y métodos, clases y objetos, e herencia, respectivamente. El contenido de CL03.02 corresponde a la asignación. |
| OOSE 3.ª ed. cap. 6 para componentes | PASS con límite | El capítulo trata descomposición de sistema, subsistemas, servicios e interfaces; sirve de base conceptual, aunque no sustituye un manual completo de la notación UML de componentes. |
| DSA 2.ª ed. §§6.1–6.2 para despliegue UML | FIX curricular | La fuente editorial presenta el capítulo 6 como diseño para *deployability*. Aporta razonamiento sobre desplegabilidad, pero no enseña diagramas de despliegue UML. La clase ya distingue el uso complementario del mapeo de notación. Revisar la fila de `LEARNING_PATH.md`. |
| JESA caps. 12–13 para UML de comportamiento | FIX curricular | La tabla de contenido describe el cap. 12 como modelo de diseño (ensambles de componentes, conectores, escenarios e invariantes) y el 13 como relaciones entre modelos. No corresponde directamente a notación de máquinas de estado/secuencia. OOSE cap. 2 sí enumera diagramas de interacción y máquinas de estado. Revisar la ruta y acordar si CL03.04 cubre ambos diagramas. |
| OOSE cap. 12 para vistas/documentación | FIX curricular | El capítulo es gestión de rationale: problemas, propuestas, argumentos y resoluciones; incluye documentación del rationale, pero no es fuente principal para vistas arquitectónicas. Puede ser complementario y se solapa con CL02.05.02. JESA cap. 15 y DSA §4.7 sí se relacionan directamente con modelos/vistas y documentación preliminar. |
| Rúbricas/ponderaciones | FIX de gobernanza | Las ponderaciones de las clases nuevas están rotuladas como propuestas. No deben considerarse oficiales hasta aprobación del curso. |
| Evidencia/aprendizaje | PASS | Cada ID de evidencia está definido; no hay evidencia individual registrada, y ninguna clase aparece como completada. |
| Enlaces locales y formato | PASS | Se comprobaron los enlaces relativos de los 16 documentos de M03 e índice: no se encontraron destinos rotos. `git diff --check` no reportó errores. |

## Decisiones curriculares requeridas

1. Corregir o justificar en `LEARNING_PATH.md` la asociación DSA §§6.1–6.2 con diagramas de despliegue UML.
2. Corregir o justificar JESA caps. 12–13 para UML de comportamiento y decidir qué diagrama(s) concretos se evaluarán en CL03.04.01.
3. Mantener OOSE cap. 12 como lectura complementaria sobre rationale en CL03.05.01 o retirarlo por traslape con CL02.05.02.
4. Aprobar objetivos por clase, rúbricas/ponderaciones y nivel de abstracción del diagrama de clases (conceptual o diseño).

## Archivos y cambios

- Planes: los siete documentos `CL03.*.md` del directorio M03.
- Aplicaciones: los siete documentos `Aplicacion/CL03.*.md`.
- Índice: `../README.md`.
- Manifiesto compartido: [GENERACION_M03.md](GENERACION_M03.md).

No se cambió la ruta curricular maestra ni se marcó ningún artefacto como `FINAL`, `APPROVED` o completado. La revisión es documental; no se ejecutaron pruebas de software.
