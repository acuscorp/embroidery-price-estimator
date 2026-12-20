# Especificación: Compras y Proveedores

- **Estado:** Alineada con M02 y `ADR-01` a `ADR-08` (20 de diciembre de 2026).
- **Fuente normativa:** [`CL02.01.01_COMPRAS.md`](../../docs/architecture/curriculum/Classes/M02/Aplicacion/CL02.01.01_COMPRAS.md) y [`arc42/08_conceptos_transversales.md`](../../docs/architecture/arc42/08_conceptos_transversales.md).
- **Arquitectura objetivo:** `ADR-01`, `ADR-02` (alerta `R-07`), `ADR-04`, `ADR-05`, `ADR-06`, `ADR-07`.

## Alcance

Directorio de proveedores, adquisiciones, coordinación de recepción con Almacén, prorrateo de fletes, actualización automática de costos base hacia el Cotizador (con control de riesgo `R-07`) y verificación cruzada (*3-Way Match*) antes de pagar.

## Requisitos funcionales

- **COMP-01 (Proveedores):** alta y consulta con nombre/razón social y teléfono o correo obligatorios; RFC y días habituales de entrega opcionales. Archivar sin borrar si tiene compras asociadas (`RF-COMP-01`, `AM-COMP-05`).
- **COMP-02 (Adquisiciones):** registrar proveedor, artículos/materiales, cantidades, precios, fletes/paquetería y folio de Pedido/Cotización cuando venga de un faltante (`RF-COMP-02`).
- **COMP-03 (Ciclo de vida):** `Borrador → Solicitada → Parcial / Recibida`, más `Cerrada parcial` y `Cancelada`. `Compras` registra solicitudes y recepciones administrativas; solo `Administrador` cierra parcialmente (conservando solicitado, recibido, cancelado, usuario y fecha) o cancela (`RF-COMP-03`, `RF-COMP-05`, `AM-COMP-04`).
- **COMP-04 (Recepción física vs. administrativa):** las cantidades recibidas/pendientes solo se actualizan con la confirmación física de Almacén (`RF-COMP-04`, `R-COMP-01`).
- **COMP-05 (Historial de precios):** consulta de último precio pagado y días habituales de entrega por proveedor e insumo (`RF-COMP-06`).
- **COMP-06 (Fletes y autoactualización de costo base / `R-07`):** prorratear fletes eligiendo por importe o por unidad. Al confirmar la compra, actualizar automáticamente el costo base del insumo en el Cotizador **sin alterar cotizaciones emitidas**, guardando el precio anterior en bitácora y disparando alerta al `Administrador` si la variación supera **`±15 %`** para permitir reversión fácil (`RF-COMP-07`, `R-07`, `arc42/11`).
- **COMP-07 (Verificación cruzada y prepago):** *3-Way Match* (pedido vs. recibido en Almacén vs. cobrado) antes de que el `Administrador` apruebe y registre el pago al proveedor. Excepción `Prepagada / pendiente de recibir` autorizada solo por `Administrador`, completando verificación al recibir en Almacén (`RF-COMP-08`, `AM-COMP-03`).

## Requisitos de calidad y autorización

- **Integridad:** ninguna compra suma existencias por sí sola ni altera *snapshots* de cotizaciones emitidas (`RC-COMP-01`).
- **Trazabilidad:** folios de origen, cierres parciales, prepagos y pagos conservan actor, fecha y montos originales (`RC-COMP-02`).
- **Permisos (`ADR-05`):** `Compras` y `Administrador` registran compras, recepciones y 3-Way Match (delegable dentro de Compras). Solo `Administrador` aprueba pagos, prepagos, archivo de proveedores y reversión de costo base (`R-07`).

## Auditoría (`ADR-04`) y alertas (`ADR-02`)

- **Auditoría:** confirmación de compra/recepción, prorrateo de flete, prepago, autoactualización de costo base (con precio anterior) y reversión (`R-07`).
- **Alerta crítica en bandeja:** **variación de costo base > `±15 %`** (`R-07`, Compras → `Administrador`).

## Fuera de alcance y restricciones

- Proveedores no tienen acceso directo a la aplicación (`R-COMP-02`).
- Sin licitaciones, contratos marco anuales, cadenas multinivel de firmas, compras automáticas por stock mínimo ni contabilidad general (`R-COMP-03`).
