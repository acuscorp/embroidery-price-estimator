# Evaluación comparativa de capacidades administrativas

**Proyecto:** sistema de gestión integral del negocio de bordados  
**Propósito:** evaluar capacidades administrativas y transversales frente a sistemas ERP de referencia (SAP S/4HANA, Oracle Fusion Cloud, Microsoft Dynamics 365, Odoo) para decidir qué aporta **Control, Eficiencia y Rentabilidad**.  
**Alcance:** evaluación funcional y arquitectónica. No aprueba tecnologías, diseño técnico, tablas, APIs ni cambios de código.

## Criterios y etiquetas

- **Documentado:** aparece explícitamente en la documentación vigente del proyecto.
- **Capacidad externa:** aparece en sistemas ERP de referencia.
- **Brecha documental:** no aparece explícitamente en la documentación del proyecto; no demuestra ausencia en la implementación.
- **Candidata:** pendiente de evaluación por el usuario.
- **Confirmada por el usuario:** el usuario respondió explícitamente **Me sirve**.
- **Descartada por el usuario:** el usuario respondió explícitamente **No me sirve**.
- **Pendiente:** detalle operativo todavía por precisar.

---

## 1. Contabilidad y Fiscal

### Base documentada

- El [Cotizador](../../../specs/cotizador/spec.md) calcula costos estimados, gastos mensuales, metas, materiales, márgenes e IVA configurable. `C-08` distingue valores `Confirmado`, `Estimado` y `Pendiente`, pero no registra cierres contables ni gastos reales.
- `C-09` permite activar IVA y calcularlo por cotización; no describe CFDI, periodos fiscales, obligaciones tributarias ni contabilidad fiscal.
- La [especificación de finanzas](../../../specs/001-finanzas-ventas/spec.md) registra pagos, devoluciones y saldos por pedido. Declara fuera de alcance la contabilidad general, cuentas por pagar, nómina e impuestos distintos del IVA ya definido en la cotización.
- [missing-components.txt](missing-components.txt) identifica Contabilidad como componente sin modelo contable ni requisitos de cuentas, periodos, asientos, cierres o reportes.

### Comparación externa resumida

- SAP: cuentas por pagar y reportes financieros en SAP S/4HANA Cloud (`help.sap.com/docs/SAP_S4HANA_CLOUD`).
- Oracle: cuentas por pagar, impuestos y estados financieros en Oracle Financials Cloud (`docs.oracle.com/en/cloud/saas/financials/`).
- Microsoft: cuentas por pagar, contabilidad general, reportes financieros y facturación electrónica en Dynamics 365 Finance (`learn.microsoft.com/en-us/dynamics365/finance/`).
- Odoo: contabilidad por partida doble, cuentas por cobrar y pagar, impuestos, estados financieros y facturas de proveedores (`odoo.com/documentation/18.0/applications/finance/accounting.html`).

| # | Capacidad candidata | Clasificación previa | Decisión del usuario | Motivo y pendientes |
|---|---|---|---|---|
| 1 | **Registro de gastos reales y comparación con el Cotizador** | Capacidad externa / Brecha documental | **Confirmada por el usuario** | Permite comparar gastos reales mensuales o fijos con los usados al cotizar (ej. luz real de \$650 frente a \$500 estimada). Aporta Control y Rentabilidad. **Pendiente:** periodicidad, responsable, vigencia y actualización de tarifa. |
| 2 | **Cuentas por pagar a proveedores** | Capacidad externa / Brecha documental | **Confirmada por el usuario** | Permite controlar facturas pendientes, pagadas y vencidas (ej. \$8,000 de hilo, \$5,000 pagados y \$3,000 pendientes). Aporta Control. **Pendiente:** datos mínimos, asociación con compras y responsable de pago. |
| 3 | **Vínculo interno de CFDI emitidos con pedido o cotización** | Capacidad externa / Brecha documental | **Confirmada por el usuario** | Conserva folio, UUID y estado fiscal asociado al pedido o cotización. Aporta trazabilidad y conciliación; no implica timbrado automático ni integración con PAC. **Pendiente:** flujo con contador/PAC y estados fiscales mínimos. |
| 4 | **Cálculo fiscal interno por periodo** | Capacidad externa / Brecha documental | **Descartada por el usuario** | Se descarta en esta etapa por riesgo de construir una contabilidad fiscal incompleta. El contador externo sigue llevando las obligaciones fiscales reales. |
| 5 | **Estado de resultados real vs. utilidad cotizada** | Capacidad externa / Brecha documental | **Confirmada por el usuario** | Compara cobros, costos reales y utilidad realizada contra lo cotizado por pedido o periodo. Aporta Control y Rentabilidad. **Pendiente:** periodo, IVA, devoluciones, cobros pendientes y costo real atribuible. |

---

## 2. Recursos Humanos (Personal y Operadores)

### Base documentada

- [specs/pedidos/spec.md](../../../specs/pedidos/spec.md) define las cuentas `Administrador` y `Operador`, bootstrap seguro y permisos, pero no administra expedientes laborales.
- [specs/cotizador/spec.md](../../../specs/cotizador/spec.md) considera al titular como operación unipersonal y mantiene en `$0.00` el sueldo adicional de operador; la gestión de personal separado es configurable como alcance futuro.
- [specs/001-finanzas-ventas/spec.md](../../../specs/001-finanzas-ventas/spec.md) mantiene nómina fuera de alcance.
- [missing-components.txt](missing-components.txt) identifica una brecha de Recursos Humanos: acceso de usuarios cubierto, pero gestión de personal pendiente.

### Comparación externa resumida

- Odoo: empleados, asistencias, contratos, nómina y comisiones (`odoo.com/documentation/18.0/applications/hr.html`).
- Microsoft Dynamics 365 Human Resources: personal, turnos, ausencias y compensación variable (`learn.microsoft.com/en-us/dynamics365/human-resources/`).
- Oracle Cloud HCM y SAP SuccessFactors ofrecen gestión corporativa equivalente, pero exceden la escala necesaria para el taller.

| # | Capacidad candidata | Clasificación previa | Decisión del usuario | Motivo y pendientes |
|---|---|---|---|---|
| 1 | **Expediente básico de personal separado de la cuenta de usuario** | Capacidad externa / Brecha documental | **Confirmada por el usuario** | Controla nombre, puesto, fecha de ingreso, estado laboral, teléfono y persona de emergencia sin mezclar datos personales con credenciales de acceso (referencia opcional a cuenta de usuario). **Pendiente:** responsable de privacidad. |
| 2 | **Asistencia, turnos y ausencias ligeros** | Capacidad externa / Brecha documental | **Confirmada por el usuario** | Existen uno o varios operadores además del titular y turnos variables. Cada operador registra o propone entrada, salida, ausencia o cambio de turno; el encargado o Administrador aprueba y confirma la incidencia sin reloj complejo. **Pendiente:** confirmar turnos concretos semilla y vigencia. |
| 3 | **Comisiones de Ventas** | Capacidad externa / Brecha documental | **Descartada por el usuario** | Se confirmó que no existe comisión ni bono para Ventas en el modelo del negocio. |
| 4 | **Bonos o destajo de operadores** | Capacidad externa / Brecha documental | **Descartada por el usuario** | Se confirmó que los operadores reciben sueldo fijo y no pago variable por pieza o pedido. |
| 5 | **Cálculo interno de nómina y obligaciones laborales** | Capacidad externa / Brecha documental | **Descartada por el usuario** | Requiere reglas fiscales y laborales cambiantes que corresponden al contador externo; se conservan datos mínimos de asistencia/ausencias/horas extra para exportación. |

---

## 3. Dirección, Administración y Control Transversal

### Base documentada

- [specs/pedidos/spec.md](../../../specs/pedidos/spec.md) define roles `Administrador` y `Operador`, autorización efectiva y auditoría de cambios sensibles.
- [CL01.02.01_ELEMENTOS_RESPONSABILIDADES_Y_RELACIONES.md](../curriculum/Classes/M01/Aplicacion/CL01.02.01_ELEMENTOS_RESPONSABILIDADES_Y_RELACIONES.md) identifica usuarios, roles, permisos e historial/reportes como capacidades transversales.
- [PLAN_TRABAJO_ARQUITECTURA.md](../PLAN_TRABAJO_ARQUITECTURA.md) contempla reportes y uso futuro de datos históricos mediante análisis estadístico e inteligencia artificial.

### Comparación externa resumida

- SAP S/4HANA Cloud (`help.sap.com/docs/SAP_S4HANA_CLOUD`), Oracle Fusion Cloud (`docs.oracle.com/en/cloud/saas/financials/`), Microsoft Dynamics 365 (`learn.microsoft.com/en-us/dynamics365/finance/`) y Odoo (`odoo.com/documentation/18.0/applications/finance/accounting.html`): analítica integrada, tableros ejecutivos, control de acceso basado en roles y trazabilidad de cambios.

| # | Capacidad candidata | Clasificación previa | Decisión del usuario | Motivo y pendientes |
|---|---|---|---|---|
| 1 | **Tablero ejecutivo de rentabilidad real vs. cotizada** | Capacidad externa / Parcialmente documentado | **Confirmada por el usuario** | Reúne venta cobrada, costos reales, utilidad realizada, pedidos, cartera y carga en una consulta para Dirección sin crear una segunda fuente de verdad. **Pendiente:** indicadores mínimos y período de consulta. |
| 2 | **Ocupación y capacidad instalada del taller** | Capacidad externa / Brecha documental | **Confirmada por el usuario** | Muestra utilización real de máquinas frente a capacidad disponible para evitar sobrecarga o subutilización, midiendo carga del pedido y no a operadores individualmente. **Pendiente:** horizonte de ocupación. |
| 3 | **Permisos granulares por acción y excepciones** | Capacidad externa / Parcialmente documentado | **Confirmada por el usuario** | Permite que una persona cubra varias funciones sin depender de un puesto fijo, controlando cancelaciones, ajustes, precios, contabilidad, producción y datos sensibles. **Pendiente:** matriz cerrada de permisos. |
| 4 | **Bitácora transversal inmutable** | Capacidad externa / Parcialmente documentado | **Confirmada por el usuario** | Atribuye cambios sensibles a una persona con valor anterior, valor nuevo, fecha y motivo, auditando operaciones críticas y no clics o consultas triviales. **Pendiente:** catálogo cerrado de eventos auditables. |
| 5 | **Exportación estructurada de históricos** | Capacidad externa / Brecha documental | **Confirmada por el usuario** | Facilita entrega al contador externo y conserva series históricas limpias para análisis futuro de tiempos, materiales, cobros y rentabilidad. |

---

## 4. Síntesis administrativa y límites

El objetivo administrativo y transversal es conectar cotización, pedido, producción, cobro, costo real y Dirección sin duplicar responsabilidades ni absorber funciones fiscales externas:

1. **Cotización** conserva la estimación y el IVA esperado.
2. **Pedido** conserva cobros, devoluciones y entrega real.
3. **Producción** conserva asignaciones y tiempos reales.
4. **Contabilidad** conserva gastos reales, cuentas por pagar a proveedores, vínculo de CFDI y utilidad real frente a lo cotizado (delegando el cálculo fiscal periódico al contador externo).
5. **Recursos Humanos** conserva expediente básico separado de cuentas de usuario y asistencia/turnos/ausencias ligeros (sin comisiones de Ventas, sin destajo y sin nómina fiscal interna).
6. **Dirección y Control Transversal** consulta indicadores consolidados de rentabilidad y capacidad instalada, apoyándose en permisos granulares por acción, bitácora inmutable y exportación estructurada.

Ninguna capacidad confirmada constituye por sí sola autorización de implementación en código mientras no se elabore su especificación correspondiente.
