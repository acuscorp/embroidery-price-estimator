# Especificación: Contabilidad Operativa

- **Estado:** Alineada con M02 y `ADR-01` a `ADR-08` (20 de diciembre de 2026).
- **Fuente normativa:** [`CL02.01.01_CONTABILIDAD.md`](../../docs/architecture/curriculum/Classes/M02/Aplicacion/CL02.01.01_CONTABILIDAD.md) y [`arc42/08_conceptos_transversales.md`](../../docs/architecture/arc42/08_conceptos_transversales.md).
- **Arquitectura objetivo:** `ADR-01`, `ADR-04`, `ADR-05`, `ADR-06`, `ADR-07`.

## Alcance

Registro operativo de gastos reales, cuentas por pagar a proveedores (CxP), vínculo manual de CFDI emitidos por el contador externo y cálculo de utilidad real (P&L) frente a lo cotizado.

## Requisitos funcionales

- **CONT-01 (Gastos reales):** solo `Administrador` registra gastos reales mensuales o por recibo, comparados contra los configurados en el Cotizador. Genera alerta de desviación, **nunca** altera tarifas automáticamente (`RF-CONT-01`, `R-CONT-02`).
- **CONT-02 (Cuentas por pagar):** cada compra confirmada a crédito genera una CxP (vencimiento, monto, abonos, saldo). Solo `Administrador` registra pagos tras verificación cruzada (`RF-COMP-08`, `RF-CONT-02`).
- **CONT-03 (Vínculo manual CFDI):** registrar folio, UUID y estado (`Pendiente`, `Emitido`, `Cancelado`) de un CFDI externo ligado a pedido o cotización (`RF-CONT-03`).
- **CONT-04 (Estado de resultados operativo / P&L):** por rango de fechas, calculado sobre **cobros confirmados** menos devoluciones, menos costo real de producción/materiales y gastos reales del periodo, separando importes **con y sin IVA** y comparando contra lo cotizado (`RF-CONT-04`, `RC-CONT-01`).

## Requisitos de calidad y autorización

- **Fidelidad financiera:** excluye transferencias `Pendiente de confirmar`, descuenta devoluciones y separa IVA (`RC-CONT-01`).
- **Trazabilidad:** todo gasto, abono y vínculo CFDI guarda fecha, monto y usuario `Administrador` (`RC-CONT-02`).
- **Permisos (`ADR-05`):** acceso exclusivo para `Administrador` (`R-CONT-03`). No delegable.

## Auditoría (`ADR-04`)

- Eventos auditables: registro/edición de gasto real, pago de CxP y cambio de estado/UUID de CFDI manual.

## Fuera de alcance y restricciones

- Sin cálculo fiscal interno periódico, declaraciones de impuestos ni timbrado CFDI/PAC (delegados al contador externo) (`R-CONT-01`).
