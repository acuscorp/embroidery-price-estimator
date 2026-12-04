# 2. Restricciones arquitectónicas

**Estado del apartado:** Contextualizado / Por validar (distingue reglas vigentes del proyecto frente a condiciones contextuales que aún no son restricciones técnicas verificadas).

## 2.1 Restricciones del proceso y gobierno del proyecto (`Confirmado`)

| Restricción | Descripción e impacto | Fuente |
|---|---|---|
| **Separación estricta entre análisis arquitectónico e implementación** | El trabajo arquitectónico no autoriza crear, refactorizar ni modificar archivos de código sin autorización explícita e independiente del usuario. | `PLAN_TRABAJO_ARQUITECTURA.md` |
| **Progresión guiada por ruta curricular y SDD** | Las decisiones estructurales y tecnológicas deben tomarse en el momento curricular que corresponda (por ejemplo, selección y comparación de alternativas en `M02`), y ninguna capacidad confirmada pasa a código sin especificación previa (`specs/`). | `ARC42_TRACEABILITY.md`, `CL01.05.01` |
| **Frontera fiscal y laboral externa** | El sistema no asumirá el cálculo fiscal periódico de impuestos ni el timbrado legal de nómina/IMSS/ISR; esas responsabilidades permanecen en el contador/PAC externo. | `EVALUACION_CAPACIDADES_ADMIN.md` (§1, §2) |

## 2.2 Condiciones organizacionales y del ciclo de vida (`Confirmado` como contexto)

De acuerdo con `CL01.04.01 §4.2`, el proyecto opera bajo condiciones que condicionan la complejidad aceptable de cualquier futura arquitectura:

- **Equipo de desarrollo unipersonal con apoyo de IA:** el responsable principal del desarrollo es el propio titular (desarrollador de software), apoyándose en herramientas de IA.
- **Disponibilidad de tiempo variable:** el tiempo dedicado al desarrollo compite con las necesidades operativas del negocio de bordados.
- **Ausencia de calendario o presupuesto cerrado:** aunque existe capital disponible para contratar servicios puntuales de apoyo técnico cuando se requiera, aún no hay presupuesto asignado ni hitos formales comprometidos.

> **Implicación contextual (`Inferido`):** estas condiciones desaconsejan arquitecturas operativamente costosas de mantener en solitario, aunque la selección concreta de estilo o infraestructura sigue **Pendiente**.

## 2.3 Condiciones y preferencias técnicas conocidas (por validar antes de fijarlas como restricciones duras)

| Aspecto | Estado actual del conocimiento | Clasificación |
|---|---|---|
| **Código base existente** | Existe una aplicación local en Python, Streamlit y SQLite (`cotizaciones.db`). **Límite:** su existencia es un hecho histórico del repositorio actual, pero aún **no** está confirmado si será una restricción obligatoria para toda la arquitectura objetivo o punto de transición. | `Confirmado` (como sistema actual) / `Pendiente` (como restricción futura) |
| **Entorno de desarrollo disponible** | Estación propia con AMD Ryzen 9 9900X, RTX 5070, 64 GB RAM, SSD NVMe 2 TB sobre Windows 11 Pro + WSL 2 (Ubuntu). Describe recursos de desarrollo, **no** el entorno de producción objetivo. | `Confirmado` (contexto de desarrollo; verificar vigencia al dimensionar) |
| **Preferencia por integridad sobre edición simultánea** | En escenarios de concurrencia, el negocio prefiere proteger la exactitud e integridad de registros antes que maximizar edición simultánea irrestricta. | `Acordado` como preferencia contextual (mecanismo técnico `Pendiente`) |
| **Acceso desde distintos dispositivos (PC / móvil) y control de costos operativos** | Expresado como interés preliminar en `CL01.01.01`, pendiente de precisar qué roles requerirían acceso móvil o remoto y bajo qué restricciones de red/presupuesto. | `Validar / Pendiente` |

## 2.4 Convenciones documentales vigentes (`Confirmado`)

- Documentación arquitectónica estructurada en **arc42** (12 apartados) con matriz de trazabilidad en [ARC42_TRACEABILITY.md](../ARC42_TRACEABILITY.md).
- Especificaciones funcionales normadas mediante **Spec-Driven Development** en `specs/` (`cotizador`, `pedidos`, `001-finanzas-ventas`).
- Idioma de dominio, interfaz y documentación: **español**.

## Trazabilidad de fuentes

- [PLAN_TRABAJO_ARQUITECTURA.md](../PLAN_TRABAJO_ARQUITECTURA.md)
- [CL01.01.01_CONCEPTO_Y_PROPOSITO.md](../diagnostico/CL01.01.01_CONCEPTO_Y_PROPOSITO.md) (§1, §3)
- [CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md](../diagnostico/CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md) (§4.2, §4.3, §7)
- [EVALUACION_CAPACIDADES_ADMIN.md](../diagnostico/EVALUACION_CAPACIDADES_ADMIN.md)
