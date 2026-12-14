# PROJECT_CHECKPOINT
## Software Architecture Course

> Este archivo registra el estado conocido y validado del trabajo. Actualizarlo en puntos de control relevantes; no completar datos desconocidos mediante suposiciones.

### 1. Objetivo del proyecto

Estudiar arquitectura de software y aplicar los conceptos al diseño arquitectónico de un **sistema integral de gestión para un negocio de bordados**. El cotizador de bordados (Price Estimator) es solamente uno de los módulos, no el producto completo.

### 2. Preferencias y reglas de trabajo confirmadas

| Aspecto | Regla |
|---|---|
| Papel de ChatGPT | Mentor técnico de arquitectura |
| Método | Híbrido: explicación, ejemplos, razonamiento, actividades y aplicación |
| Profundidad | Profunda (deep) |
| Decisiones importantes | Las toma el usuario; las recomendaciones no se consideran aprobadas automáticamente |
| Organización | Curso → Módulo → Clase → Subtema → Bloques |
| Avance | Un subtema a la vez; completar actividades antes de avanzar |
| Aplicación | Evaluar todas las áreas pertinentes del sistema integral |
| Documentación | En paralelo al curso, usando arc42 cuando corresponda |
| Fuentes | El material específico de la clase es la fuente principal |
| Continuidad | Checkpoints adaptativos en puntos de control relevantes |
| GitHub | Fuente de verdad para artefactos validados |

### 3. Estado académico

- Curso: Software Architecture Course.
- Módulo actual: Módulo 02.
- Clase actual: **CL02.01.01 — Necesidades y requisitos**.
- Estado: **en curso; no declarar la clase terminada**.
- La clase debe estudiarse y aplicarse respetando su material académico y sus actividades.
- Objetivo de CL02.01.01: identificar y analizar necesidades y requisitos; distinguir requisitos funcionales, requisitos de calidad y restricciones; identificar fuentes, certeza, estados y trazabilidad; detectar ambigüedades, omisiones y contradicciones.
- La clase no debe adelantar la priorización de drivers, escenarios de calidad medibles, evaluación de riesgos ni alternativas de implementación cuando esos contenidos correspondan a otras clases.

Lecturas asignadas que se han identificado:
- *Object-Oriented Software Engineering*, capítulos 4–5.
- *Designing Software Architectures*, sección 2.4.

Subtemas identificados en el material:
1. ¿Qué es una necesidad?
2. ¿Qué es un requisito?
3. Requisitos funcionales.
4. Requisitos de calidad.
5. Restricciones.
6. Necesidad, requisito y solución: cómo se relacionan.
7. Fuentes, certeza y trazabilidad.
8. Ambigüedades, omisiones y contradicciones.
9. Recopilar requisitos no significa congelarlos.
10. De los requisitos a una descripción comprensible.

Archivo académico identificado:
`docs/architecture/curriculum/Classes/M02/CL02.01.01 - Necesidades y requisitos.md`

Estado informado para ese archivo: `DRAFT_FOR_REVIEW`; no asumir validación académica.

### 4. Alcance práctico aprobado

**Cotizaciones** fue aprobada como primera área integral de trabajo del sistema.

Áreas que deben investigarse dentro de Cotizaciones:
1. Creación de cotizaciones: cliente, conceptos, diseños, productos y cantidades.
2. Cálculo y determinación de precios: costos, precios, márgenes, descuentos y condiciones comerciales.
3. Gestión: consulta, edición, duplicación, seguimiento y estados.
4. Versiones e historial: cambios, revisiones, trazabilidad y conservación.
5. Presentación al cliente: documentos, información comercial y envío.
6. Aceptación o rechazo: confirmación y resultado.
7. Conversión a pedido: relación con el proceso posterior de pedidos.

Límites:
- Cotizaciones es la primera área integral, no el alcance completo del producto.
- Considerar interacciones con otras áreas cuando sean relevantes, sin dar por definidos los requisitos de Clientes, Pedidos, Producción u otras áreas.
- Respetar el alcance académico de cada clase y no adelantar diseño o implementación.
- Los puntos anteriores son el alcance de investigación aprobado; no significan que todos sus requisitos estén definidos o validados.

### 5. Reglas académicas específicas vigentes

Para CL02.01.01:
- Identificar, analizar y documentar necesidades, RF, requisitos de calidad y restricciones.
- Registrar fuentes, estados, certeza y trazabilidad.
- Detectar ambigüedades, omisiones y contradicciones.
- No desarrollar ni justificar alternativas de implementación en esta clase.
- Las opciones de implementación pertenecen a CL02.05.01 y CL02.05.02, conforme a la delimitación acordada.

### 6. Estado de documentación y repositorio

- Repositorio del producto: `acuscorp/embroidery-price-estimator`.
- Este checkpoint se conserva en la raíz del repositorio: `PROJECT_CHECKPOINT.md`.
- Ubicación canónica: https://github.com/acuscorp/embroidery-price-estimator/blob/main/PROJECT_CHECKPOINT.md
- El archivo adjunto de origen en la conversación era `/mnt/data/PROJECT_CHECKPOINT(1).md`; ese archivo local no sustituye a la versión de GitHub.
- `PROJECT_INSTRUCTIONS.md` es el nombre previsto para las reglas permanentes, pero su existencia en la raíz del repositorio no ha sido confirmada en esta actualización.
- No asumir que otros documentos mencionados en conversaciones existen o están actualizados; verificar su contenido antes de modificarlos.

Documentos de aplicación identificados previamente y pendientes de verificación directa antes de usarlos como estado vigente:
- `docs/architecture/curriculum/Classes/M02/Aplicacion/CL02.01.01_NECESIDADES_Y_REQUISITOS.md`
- `docs/architecture/curriculum/Classes/M02/Aplicacion/PROPUESTA_RF_RNF_IMPLEMENTACION_COTIZACIONES.md`
- `LEARNING_PATH.md`

Se ha informado que existen necesidades N-COT-01 a N-COT-14 y propuestas de RF/RNF asociadas. No asumir que todo ese contenido está validado. Distinguir elementos confirmados, propuestos, heredados y pendientes al revisar los documentos.

### 7. Mecanismo de continuidad aprobado

El usuario aprobó el siguiente mecanismo:
1. `PROJECT_CHECKPOINT.md` funciona como índice del estado actual y punto de entrada para retomar el trabajo.
2. `PROJECT_INSTRUCTIONS.md` conserva las reglas permanentes del proyecto.
3. Cada clase y área mantiene su documentación específica.
4. Los checkpoints se actualizan en puntos de control relevantes, no después de cada intercambio.
5. GitHub conserva la versión validada de los artefactos.
6. Ningún cambio se incorpora al repositorio sin autorización explícita del usuario.

Al iniciar una nueva etapa:
- Leer primero este checkpoint.
- Verificar en GitHub los documentos y fuentes relevantes.
- Confirmar el estado real antes de continuar.
- No confiar exclusivamente en recuerdos de conversaciones anteriores.

### 8. Decisiones aceptadas

| Decisión | Estado | Alcance |
|---|---|---|
| Cotizaciones como primera área integral | Aprobada | Alcance de investigación descrito en la sección 4 |
| Mecanismo de continuidad con checkpoint e instrucciones | Aprobado | Reglas descritas en la sección 7 |
| Separar CL02.01.01 de alternativas de implementación | Aprobada | Las alternativas corresponden a CL02.05.01 y CL02.05.02 |

### 9. Pendientes

- Verificar en GitHub el estado y contenido de los documentos de aplicación de CL02.01.01.
- Contrastar el progreso académico con el material original y confirmar actividades completadas y pendientes.
- Revisar el contenido y ubicación de `PROJECT_INSTRUCTIONS.md`; no se ha modificado en esta operación.
- Consolidar las necesidades y requisitos de Cotizaciones distinguiendo hechos, propuestas, hipótesis y decisiones aceptadas.
- Identificar los artefactos arc42 pertinentes conforme avance el análisis, sin rellenar secciones con supuestos.

### 10. Próximo paso exacto

Verificar los documentos existentes en `acuscorp/embroidery-price-estimator` relacionados con CL02.01.01 y Cotizaciones. Contrastar su contenido con el material académico y el estado conocido, y preparar una consolidación de necesidades/requisitos sin adelantar alternativas de implementación. Presentar cualquier modificación documental para validación antes de incorporarla.

### 11. Registro de actualización

- Fecha: 2026-12-13.
- Cambio: creación de la versión canónica del checkpoint en la raíz de `acuscorp/embroidery-price-estimator`.
- Base: checkpoint adjunto en la conversación y decisiones explícitamente aprobadas por el usuario.
- Estado: checkpoint creado en GitHub; el contenido refleja el estado conocido y conserva como pendientes los puntos no verificados.
