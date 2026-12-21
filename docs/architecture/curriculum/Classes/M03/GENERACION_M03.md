# Manifiesto de generación — M03

**Curso:** SAC01 · **Estado general:** borradores para revisión · **Competencia:** C06 — Modelar y comunicar arquitectura.

## Paquete y progreso

| ID | Alcance | Plan / aplicación | Revisión de alcance |
|---|---|---|---|
| CL03.01.01 | Fundamentos de modelos/vistas, propósito, niveles y límites | [Plan](CL03.01.01%20-%20Fundamentos%20de%20modelado.md) / [Aplicación](Aplicacion/CL03.01.01_FUNDAMENTOS_DE_MODELADO.md) | Introducción; no profundiza OO ni notación formal. |
| CL03.02.01 | Objetos, clases, identidad, estado, comportamiento, colaboración, encapsulación/herencia | [Plan](CL03.02.01%20-%20Orientaci%C3%B3n%20a%20objetos.md) / [Aplicación](Aplicacion/CL03.02.01_ORIENTACION_A_OBJETOS.md) | Fundamentos OO; no construye diagramas. |
| CL03.03.01 | Estructura estática UML de clases | [Plan](CL03.03.01%20-%20Diagramas%20de%20clases.md) / [Aplicación](Aplicacion/CL03.03.01_DIAGRAMAS_DE_CLASES.md) | Clases/relaciones/multiplicidad; no dibuja comportamiento o despliegue. |
| CL03.03.02 | Componentes, interfaces y dependencias modulares | [Plan](CL03.03.02%20-%20Diagramas%20de%20componentes.md) / [Aplicación](Aplicacion/CL03.03.02_DIAGRAMAS_DE_COMPONENTES.md) | Nivel lógico modular; no presupone que carpetas sean componentes UML. |
| CL03.03.03 | Artefactos, nodos y caminos de despliegue | [Plan](CL03.03.03%20-%20Diagramas%20de%20despliegue.md) / [Aplicación](Aplicacion/CL03.03.03_DIAGRAMAS_DE_DESPLIEGUE.md) | Asignación física/ejecución; diferencia actual y alternativa futura. |
| CL03.04.01 | Máquinas de estado y secuencia UML | [Plan](CL03.04.01%20-%20UML%20de%20comportamiento.md) / [Aplicación](Aplicacion/CL03.04.01_UML_DE_COMPORTAMIENTO.md) | Dinámica/tiempo; no repite estructura estática. Diagrama concreto requiere validación de ruta. |
| CL03.05.01 | Selección y documentación de vistas por preocupación/audiencia | [Plan](CL03.05.01%20-%20Vistas%20y%20documentaci%C3%B3n%20arquitect%C3%B3nica.md) / [Aplicación](Aplicacion/CL03.05.01_VISTAS_Y_DOCUMENTACION.md) | Integra vistas, trazabilidad y consistencia; no sustituye arc42. |

## Terminología compartida

- **Sistema actual:** comportamiento confirmado mediante código/documentación vigente. **Sistema objetivo:** requisitos acordados que pueden no estar implementados. **Propuesta:** decisión/modelo aún no aprobado.
- **Modelo:** abstracción que responde una pregunta. **Vista:** presentación organizada para audiencia/preocupación. **Diagrama:** notación para expresar parte de una vista.
- Las entidades del dominio no se equiparan automáticamente con clases, filas, componentes o artefactos.
- Ejemplos del módulo usan taller de bordado, cotizaciones y pedidos; una capacidad futura nunca se presenta como flujo actual.

## Fuentes y hallazgos para revisión

- Ruta local: `LEARNING_PATH.md`; competencia C06 en `MATRIZ_COMPETENCIAS.md`.
- Aplicación: `specs/pedidos/spec.md`, código actual y `docs/architecture/arc42/05_vista_de_bloques.md`.
- Fuentes editoriales/publisher consultadas: Think Python 3.ª ed. (cap. 16 muestra clases/objetos, y el índice del autor enumera caps. 14–17 OO); OOSE 3.ª ed. (caps. 2, 6, 7 y 8–12); Code Complete 2.ª ed.; JESA (tabla de contenido de capítulos 12–15); DSA 2.ª ed. (§4.7 y cap. 6).
- Mapeos que requieren decisión de curso: DSA cap. 6 aborda deployability, no notación de deployment diagrams; JESA 12–13 no son UML de comportamiento; OOSE cap. 12 trata rationale management y puede solapar CL02.05.02. Ver `RECURSOS Y CONTROL ACADÉMICO` en los planes afectados.
- Ponderaciones en todas las clases nuevas son propuestas, no rúbricas aprobadas. No hay `course_version` documentada ni evidencia individual de aprendizaje.

## Revisión transversal

- **PASS:** cada clase tiene guía docente, material del estudiante, control académico, teoría desarrollada, ejemplo o escenario, práctica guiada, ejercicio independiente, tarea, evaluación, apoyo/retroalimentación y recursos.
- **PASS:** planes y aplicaciones se conectan; los documentos de aplicación se mantienen debajo de `Aplicacion/` y expresan resultados del aprendizaje en la app.
- **PASS:** todas las clases delimitan el proyecto como app integral del taller y diferencian presente/objetivo/propuesta.
- **FIX:** validar con control curricular los apartados exactos de lecturas, selección de diagrama conductual, alcance conceptual/de diseño para diagrama de clases, ponderaciones y cambios a la ruta de aprendizaje. Por eso todos los planes nuevos siguen `DRAFT_FOR_REVIEW`.
- **Estado final:** generación de borradores completa. Evidencia académica, revisión formal y aprobación no realizadas.
