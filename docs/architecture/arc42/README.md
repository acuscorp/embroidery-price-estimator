# Documentación de Arquitectura — arc42

**Proyecto:** Sistema integral de gestión del negocio de bordados  
**Trazabilidad maestra:** [ARC42_TRACEABILITY.md](../ARC42_TRACEABILITY.md)  
**Plan de trabajo:** [PLAN_TRABAJO_ARQUITECTURA.md](../PLAN_TRABAJO_ARQUITECTURA.md)

Esta carpeta contiene los **doce apartados oficiales de arc42** construidos de forma incremental a partir de las clases curriculares (`M01`, `M02` y `M03`), las especificaciones vigentes (`specs/`) y las evaluaciones de capacidades de negocio.

> **Regla de lectura:** cada apartado distingue explícitamente entre **situación actual observada** (código existente del Cotizador) y **situación objetivo** (sistema integral), así como entre hechos **Confirmados**, **Acordados**, **Propuestos**, **Inferidos** y **Pendientes / Sin evidencia**. Ningún modelo conceptual debe interpretarse como aprobación de implementación en código.

## Índice de apartados

| # | Apartado arc42 | Estado actual | Archivo |
|---|---|---|---|
| 1 | Introducción y objetivos | Alineado con M02 (`ADR-01`–`ADR-08`) | [01_introduccion_y_objetivos.md](01_introduccion_y_objetivos.md) |
| 2 | Restricciones arquitectónicas | Alineado con M02 | [02_restricciones_arquitectonicas.md](02_restricciones_arquitectonicas.md) |
| 3 | Contexto y alcance | Base disponible | [03_contexto_y_alcance.md](03_contexto_y_alcance.md) |
| 4 | Estrategia de solución | Alineado con M02 y `ADR-01`–`ADR-08` | [04_estrategia_de_solucion.md](04_estrategia_de_solucion.md) |
| 5 | Vista de bloques de construcción | Completo M02 + M03 (`UML #1–#3`, componentes) | [05_vista_de_bloques.md](05_vista_de_bloques.md) |
| 6 | Vista runtime | Completo M02 + `CL03.04.01` (bloqueo `< 100 %` alineado) | [06_vista_runtime.md](06_vista_runtime.md) |
| 7 | Vista de despliegue | Completo (`ADR-08` + `CL03.03.03`) | [07_vista_de_despliegue.md](07_vista_de_despliegue.md) |
| 8 | Conceptos transversales | Cerrado (`AM-USR-02`, `AM-REP-03`, `ADR-02` `C3`) | [08_conceptos_transversales.md](08_conceptos_transversales.md) |
| 9 | Decisiones arquitectónicas | `ADR-01`–`05` aprobados; `ADR-06`–`08` propuestos (por reconfirmar tras M04–M06) | [09_decisiones_arquitectonicas.md](09_decisiones_arquitectonicas.md) |
| 10 | Requisitos de calidad | Alineado con M02 (14 escenarios `CL02.03.01`) | [10_requisitos_de_calidad.md](10_requisitos_de_calidad.md) |
| 11 | Riesgos y deuda técnica | Alineado con `CL02.04.01` (`R-07` `±15 %`) | [11_riesgos_y_deuda_tecnica.md](11_riesgos_y_deuda_tecnica.md) |
| 12 | Glosario | Actualizado con vocabulario M03 | [12_glosario.md](12_glosario.md) |
