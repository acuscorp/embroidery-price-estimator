# Especificación: Almacén

- **Estado:** Alineada con M02 y `ADR-01` a `ADR-08` (20 de diciembre de 2026).
- **Fuente normativa:** [`CL02.01.01_ALMACEN.md`](../../docs/architecture/curriculum/Classes/M02/Aplicacion/CL02.01.01_ALMACEN.md) y [`arc42/08_conceptos_transversales.md`](../../docs/architecture/arc42/08_conceptos_transversales.md).
- **Arquitectura objetivo:** `ADR-01`, `ADR-02` (alerta de stock mínimo), `ADR-04`, `ADR-05`, `ADR-06` (transacciones ACID), `ADR-07`.

## Alcance

Control de existencias físicas de consumibles de bordado, prendas para pedidos, consumibles generales/refacciones y custodia separada de prendas de maquila entregadas por el cliente.

## Requisitos funcionales

- **ALM-01 (Entradas físicas):** solo Almacén registra entradas físicas efectivamente recibidas, incrementando existencias (`RF-ALM-01`, `R-ALM-02`).
- **ALM-02 (Salidas al iniciar producción):** registrar salidas al iniciar producción usando la estimación aceptada como referencia inicial; hilos se descuentan por cono/unidad entregada a piso (`RF-ALM-02`, `CT-ALM-03`).
- **ALM-03 (Consulta por color/código y presentación):** mostrar existencia física, asignada/reservada, disponible libre y ubicación física en texto simple (ej. `Estante A-2`) (`RF-ALM-03`, `AM-ALM-07`).
- **ALM-04 (Asignaciones y liberación):** comprometer material/prendas a Pedidos excluyéndolos de lo libre; liberar de inmediato al cancelar o sobrar material y registrar reingreso físico si ya había salido a piso (`RF-ALM-04`, `RF-ALM-05`).
- **ALM-05 (Devoluciones revisadas):** registrar inspección física de devoluciones; reingreso o descarte solo con autorización de `Administrador` o `Jefe de producción` (`RF-ALM-06`, `AM-ALM-04`).
- **ALM-06 (Conteos físicos y ajustes):** registrar conteos, diferencias y mermas como movimientos separados con motivo obligatorio (`merma`, `daño`, `conteo físico`, `ajuste`); **todo ajuste por diferencia de conteo requiere aprobación de `Administrador`** (`RF-ALM-07`, `AM-ALM-06`, confirmado 2026-12-22). Frecuencia cíclica sigue `pendiente`.
- **ALM-07 (Faltantes y apartado automático):** atender solicitudes de faltante de Producción escalando a Compras con folio de Pedido/Cotización; al registrar la entrada física tras la compra, apartar automáticamente para el Pedido solicitante y avisar a Producción (`RF-ALM-08`, `RF-ALM-09`).
- **ALM-08 (Stock mínimo y reportes):** alerta preventiva opcional cuando el disponible baje del mínimo (con máximo sugerido opcional) (`RF-ALM-10`), y reportes de rotación, antigüedad y valor de inventario propio excluyendo maquila (`RF-ALM-11`).
- **ALM-09 (Custodia de maquila):** registrar recepción, ubicación, entrega a piso y devolución de prendas del cliente ligadas a su Pedido, excluidas del valor del inventario propio (`RF-ALM-12`).
- **ALM-10 (Consumibles generales):** entradas y salidas de agujas, aceite y refacciones sin exigir folio de Pedido (`RF-ALM-13`).

## Requisitos de calidad y autorización

- **Integridad:** lo asignado nunca queda disponible para otra operación; devoluciones no suman sin autorización; maquila nunca altera el valor propio (`RC-ALM-01`).
- **Trazabilidad:** todo movimiento conserva actor, fecha, referencia de origen y motivo (`RC-ALM-02`).
- **Permisos (`ADR-05`):** `Almacén` y `Administrador` operan movimientos normales (delegable dentro de Almacén); solo `Administrador` aprueba **todo ajuste por diferencia de conteo** (`AM-ALM-06`).

## Auditoría (`ADR-04`) y alertas (`ADR-02`)

- **Auditoría:** entrada, salida, devolución, reserva por faltante, ingreso/egreso de maquila, ajuste por conteo y su aprobación.
- **Alerta crítica en bandeja:** **stock mínimo alcanzado** (Almacén → `Compras`, `Administrador`).

## Fuera de alcance y restricciones

- Sin venta directa de mostrador (`R-ALM-04`), sin múltiples bodegas ni transferencias internas (`R-ALM-05`), sin lotes/series (`R-ALM-06`), sin inspección formal de calidad en recepción, compras automáticas ni reserva sobre compras en tránsito (`R-ALM-07`).
- Almacén no gestiona proveedores ni precios comerciales (`R-ALM-01`).
