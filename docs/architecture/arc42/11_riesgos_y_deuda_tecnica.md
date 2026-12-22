# 11. Riesgos y deuda técnica

**Estado del apartado:** Actualizado y alineado con **M02** (`CL02.04.01_RIESGO_ARQUITECTONICO.md`, 2026-12-20). Separa **riesgos futuros priorizados** (sin inventar probabilidades numéricas), **problemas/deuda técnica observada en el estado actual** y **definiciones aún pendientes**.

## 11.1 Riesgos arquitectónicos y de proyecto priorizados

| Prioridad | ID | Riesgo / incertidumbre | Origen | Consecuencia principal | Técnica proporcionada / mitigación | Riesgo residual / dato faltante |
|---|---|---|---|---|---|---|
| **1.ª (Alta)** | **R-04** | **Pérdida de datos y archivos sin respaldo probado** | `CL01.04.01 §4.3`, `CL02.04.01 §7.2` | Pérdida de cotizaciones, pedidos, historial financiero y archivos `.emb`/`.dst` ante falla de almacenamiento o error operativo. | **Ensayo operativo real** de respaldo y restauración completa desde copia antes de operar en producción (`ADR-08`: respaldo diario automático BD + archivos). | **RPO: 24 h / RTO: mismo día** (`confirmado`, 2026-12-20). Falta ejecutar la prueba de restauración antes del despliegue. |
| **2.ª (Alta)** | **R-01** | **Modalidad de acceso no decidida (solo local vs. móvil/remoto)** | `CL01.04.01 §4.3`, `CL02.02.01 §7.1` | Rediseño estructural en red, autenticación y exposición de datos si luego se exige acceso desde celular fuera del taller. | **Resuelto en `ADR-01` / `ADR-07` / `ADR-08`:** monolito modular web centralizado en nube ligera con HTTPS para PC y celular. | Reabrir evaluación solo si aumenta la concurrencia o volumen fuera del taller. |
| **3.ª (Media)** | **R-07** | **Error de captura en actualización automática de costos desde Compras** | `CL02.01.01_COMPRAS.md` (`RF-COMP-07`), `CL02.04.01 §7.1` | Cotizaciones nuevas emitidas con costos equivocados (sobrecobro o pérdida de margen) si se captura mal un precio o flete (las emitidas no se alteran por `SC-04`). | **Revisión de requisitos + prueba de escenario** (`confirmado` por el dueño, 2026-12-20): alerta de variación inusual cuando supere **`±15 %`** y bitácora del precio anterior para revertir fácilmente. | Posible error menor dentro de `±15 %`, verificable en la revisión de Compras. |
| **Media** | **R-02** | **Concurrencia (`2–5` usuarios) frente a integridad transaccional** | `CL02.03.01 §7.3`, `specs/pedidos` (`NFR-03`) | Bloqueos operativos en mostrador/piso o conflictos en asignaciones, folios y entregas simultáneas. | Prueba de contención / ensayo sobre operaciones críticas con `2–5` usuarios concurrentes. | Pendiente validar con la estrategia de persistencia elegida en `CL02.05.01/02`. |
| **Media** | **R-03** | **Dependencia de un único desarrollador con disponibilidad variable** | `CL01.04.01 §4.2` | Estancamiento o alta curva de aprendizaje si la arquitectura añade complejidad innecesaria. | Alcance pragmático (sin fiscal/nómina/APS/lotes/mostrador), fronteras claras por módulo y documentación SDD/arc42. | Criterio observable de modificabilidad aún abierto. |
| **Baja–Media** | **R-05** | **Fuga o acceso indebido a archivos maestros `.emb` o datos sensibles** | `CL02.01.01_DISENO_Y_PONCHADO.md` (`AM-DIS-04`), `CL02.01.01_PERSONAL_RRHH.md` (`RC-RRHH-01`) | Extracción/modificación no autorizada del editable `.emb` o exposición del expediente laboral. | Validar autorización en capa de servicio (`SC-02`, `SC-08`) y separar almacenamiento de `.emb` vs. `.dst`. | Verificar almacenamiento físico y auditoría de descargas. |
| **Baja (futura)** | **R-06** | **Evolución futura de acceso directo para clientes sin alcance definido** | `CL01.04.01 §3.2` | Exponer vistas internas sin fronteras claras de autenticación/autorización. | Mantener clientes fuera del alcance actual y tratarlo como proyecto/frontera separada. | Ninguna en esta etapa. |

## 11.2 Problemas y deuda técnica observada en el estado actual

1. **Sobrescritura de cotizaciones guardadas (`CT-COT-10`, problema actual observado):**
   - En `repositories/quote_repository.py` (verificado por `tests/test_quote_folios.py::test_editing_quote_keeps_its_original_folio`, precio `10 → 25`), guardar usando un folio existente sobrescribe el registro en lugar de preservar inmutabilidad y crear nueva cotización con folio nuevo (salvo conversión preliminar → definitiva).
2. **Desalineación entre `specs/` antiguos y decisiones de M02 (`Confirmado` en auditoría 2026-12-20):**
   - `specs/pedidos/spec.md`, `specs/001-finanzas-ventas/spec.md` y `specs/cotizador/spec.md` fueron redactados antes de M01/M02 y difieren en roles (`2` vs. `6` + delegación), anticipos (`AC-01b` vs. 30/50 % con advertencia + 100 % bloqueo de entrega), cancelación en `Pendiente`, transferencias `Pendiente de confirmar`, recibos/corte diario y actualización automática de costos desde Compras. **Regla vigente:** M02 prevalece hasta actualizar los `specs/`.
3. **Concentración de responsabilidades en vistas del Cotizador actual (`Confirmado` en `CL01.01.01 §3`):**
   - `views/pages/quote.py` y auxiliares mezclan captura, estado de sesión, orquestación y llamadas a persistencia.
4. **Modelos preliminares parciales (`Confirmado` en `CL01.01.01 §3`):**
   - `models/contracts.py` contiene `Order`, `Payment` y `User` previos a las definiciones de M02 (donde no existe entidad `Orden` ni `Venta`, `ClientSnapshot` no tiene `rfc` ni contacto de empresa, y `UserRole` solo tiene `2` roles).

## 11.3 Definiciones finas aún pendientes (fuera de los riesgos altos)

- Matriz cerrada de permisos por acción y área (`AM-USR-02`) y catálogo cerrado de eventos de bitácora (`AM-REP-03`).
- Frecuencia de conteos cíclicos en Almacén (`AM-ALM-06`; la aprobación ya quedó cerrada: **todo ajuste por diferencia de conteo lo aprueba `Administrador`**).
- Umbral de desviación en tiempo estimado vs. real y periodicidad de mantenimientos en Producción (`AM-PROD-06`, `AM-PROD-07`).
- Tiempo máximo de generación de PDF, volumen anual de archivos binarios y formato exacto de columnas CSV para el contador externo.
- Flujo de restablecimiento de contraseña por el `Administrador` (`AM-USR-01`).

## Trazabilidad de fuentes

- [CL02.04.01_RIESGO_ARQUITECTONICO.md](../curriculum/Classes/M02/Aplicacion/CL02.04.01_RIESGO_ARQUITECTONICO.md) (§7, `EV-SAC01-CL02.04.01-01`)
- [CL02.03.01_ESCENARIOS_DE_CALIDAD.md](../curriculum/Classes/M02/Aplicacion/CL02.03.01_ESCENARIOS_DE_CALIDAD.md) (`SC-01` a `SC-14`)
- [CL02.02.01_DRIVERS_ARQUITECTONICOS.md](../curriculum/Classes/M02/Aplicacion/CL02.02.01_DRIVERS_ARQUITECTONICOS.md) (§7, 14 drivers candidatos)
- Fichas validadas `CL02.01.01_*.md` (13 áreas) y [CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md](../curriculum/Classes/M01/Aplicacion/CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md)
