# 10. Requisitos de calidad

**Estado del apartado:** Adaptar — reúne las **preocupaciones de calidad confirmadas** con los participantes y los requisitos no funcionales ya presentes en `specs/`, dejando explícito que **aún faltan escenarios cuantitativos completos** (estímulo, entorno y métrica verificable) que se elaborarán en la etapa curricular de atributos de calidad.

## 10.1 Árbol preliminar de preocupaciones de calidad

| Atributo de calidad | Preocupación del negocio asociada | Estado de especificación |
|---|---|---|
| **Integridad y consistencia** | Evitar descuadres en saldos, entregas netas, cantidades asignables de cotizaciones y existencias físicas de almacén, aun a costa de limitar la edición simultánea sobre el mismo registro. | Preocupación `Confirmada` (`CL01.01.01`, `CL01.04.01`); reglas atómicas parciales en `specs/pedidos`. Escenarios de concurrencia `Pendientes`. |
| **Exactitud de cálculo** | Cálculos deterministas sin pérdida por redondeo en costos de bordado, márgenes, IVA, prorrateo de fletes, pagos, devoluciones y utilidad real vs. cotizada. | `Confirmado` en `specs/cotizador` y `001-finanzas-ventas` (`SC-002`). |
| **Auditabilidad y trazabilidad** | Poder reconstruir quién, cuándo y por qué realizó creaciones, cambios de estado, asignaciones, excepciones de pago, ajustes de stock o cancelaciones, sin alterar movimientos pasados. | `Confirmado` como necesidad transversal (`CL01.02.01 §6.1.12`, `specs/pedidos`, `EVALUACION_CAPACIDADES_ADMIN §3`). |
| **Seguridad y confidencialidad** | Credenciales protegidas (nunca en texto claro ni logs, `NFR-06`), permisos efectivos por operación, protección de datos personales/financieros y resguardo restringido de ponchados editables `.emb`. | Parcialmente normado en `specs/pedidos` (`A-01`–`A-05`, `NFR-06`); matriz global de permisos `Pendiente`. |
| **Usabilidad y baja fricción operativa** | No entorpecer el trabajo diario del taller (recálculo inmediato al cotizar, sin cronometrar micro-paros en máquina ni exigir captura de lotes en cada movimiento). | `Acordado` como criterio de negocio (`CL01.02.02`, `EVALUACION_CAPACIDADES_NEGOCIO`). Métricas de tiempo de tarea `Pendientes`. |
| **Modificabilidad y mantenibilidad** | Permitir que un desarrollador principal con disponibilidad variable incorpore áreas incrementalmente sin romper lo existente ni depender de reglas fiscales cambiantes. | Condición contextual `Confirmada` (`CL01.04.01 §4.2`); decisiones estructurales `Pendientes`. |
| **Disponibilidad y recuperabilidad** | Mantener la operación del taller disponible en horario laboral y contar con respaldos confiables de base de datos y archivos de ponchado. | Preocupación identificada (`CL01.01.01`); RPO/RTO y topología `Sin evidencia / Pendientes`. |

## 10.2 Escenarios de calidad candidatos (plantilla pendiente de cuantificar)

> **Advertencia (`ARC42_TRACEABILITY.md §4.4`):** los puntos siguientes ilustran dónde se necesitarán escenarios medibles en clases posteriores; **no constituyen compromisos de SLA aprobados hoy**.

1. **Concurrencia sobre un mismo pedido o existencia de almacén:** cuando dos usuarios internos intentan registrar simultáneamente entregas, pagos o salidas sobre el mismo recurso → el sistema debe preservar la consistencia total sin sobrescritura silenciosa (*métrica y mecanismo `Pendientes`*).
2. **Aislamiento ante actualización de tarifas:** cuando Compras o Administración actualiza el costo de un material o parámetro financiero → el 100% de las cotizaciones y pedidos históricos conserva intacto su *snapshot* original (`Confirmado` en `specs/`).
3. **Protección de activos de diseño:** cuando un usuario con perfil operativo de Producción consulta un pedido → puede visualizar la receta y descargar el archivo `.dst`, pero recibe denegación de acceso al archivo editable `.emb` (*validación de permisos `Pendiente` de especificar*).

## Trazabilidad de fuentes

- [CL01.01.01_CONCEPTO_Y_PROPOSITO.md](../diagnostico/M01/CL01.01.01_CONCEPTO_Y_PROPOSITO.md) (§1, §5)
- [CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md](../diagnostico/M01/CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md) (§3, §4, §7)
- [specs/pedidos/spec.md](../../../specs/pedidos/spec.md) y [specs/001-finanzas-ventas/spec.md](../../../specs/001-finanzas-ventas/spec.md)
- [EVALUACION_CAPACIDADES_NEGOCIO.md](../diagnostico/EVALUACION_CAPACIDADES_NEGOCIO.md) y [EVALUACION_CAPACIDADES_ADMIN.md](../diagnostico/EVALUACION_CAPACIDADES_ADMIN.md)
