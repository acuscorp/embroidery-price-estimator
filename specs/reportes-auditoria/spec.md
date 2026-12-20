# Especificación: Reportes, Bitácora y Alertas

- **Estado:** Alineada con M02 y `ADR-01` a `ADR-08` (20 de diciembre de 2026).
- **Fuente normativa:** [`CL02.01.01_HISTORIAL_REPORTES.md`](../../docs/architecture/curriculum/Classes/M02/Aplicacion/CL02.01.01_HISTORIAL_REPORTES.md) y [`arc42/08_conceptos_transversales.md`](../../docs/architecture/arc42/08_conceptos_transversales.md) (§§8.2.1–8.2.2).
- **Arquitectura objetivo:** `ADR-02` (coordinación híbrida `C3`), `ADR-04` (bitácora central *append-only* `B2`), `ADR-05`, `ADR-06`, `ADR-07`.

## Alcance

Consulta transversal de solo lectura sobre la bitácora inmutable, reportes operativos y ejecutivos, exportaciones estructuradas CSV/PDF para el contador externo y bandeja de las **5 alertas críticas**.

## Requisitos funcionales

- **REP-01 (Bitácora inmutable, `ADR-04`):** consulta filtrable por elemento, registro, usuario, operación y rango de fechas, mostrando valor anterior, valor nuevo, actor, fecha/hora y motivo. Catálogo cerrado de eventos en [`arc42/08_conceptos_transversales.md`](../../docs/architecture/arc42/08_conceptos_transversales.md) (§8.2.1) (`RF-REP-01`).
- **REP-02 (Tableros de Dirección):** rentabilidad real vs. cotizada, gastos reales vs. estimados y ocupación de máquinas vs. capacidad instalada por rango de fechas libre con atajos (`hoy`, `esta semana`, `este mes`, `mes anterior`) (`RF-REP-02`, `AM-REP-02`).
- **REP-03 (Reportes operativos consolidados):** corte diario de caja, saldos por cliente, rotación/antigüedad/valor de inventario, cuentas por pagar, tiempo estimado vs. real y Vista 360° del cliente (`RF-REP-03`).
- **REP-04 (Exportaciones estructuradas):** exportar CSV/PDF de cobros, gastos, CxP, vínculo CFDI y asistencia/ausencias para el contador externo (`RF-REP-05`).
- **REP-05 (Bandeja de 5 alertas críticas, `ADR-02` `C3`):** persistir únicamente:
  1. Faltante urgente en máquina (Producción → `Almacén`, `Compras`, `Administrador`).
  2. Stock mínimo alcanzado (Almacén → `Compras`, `Administrador`).
  3. Variación de costo base > `±15 %` (`R-07`, Compras → `Administrador`).
  4. Cotizaciones sin respuesta (3 días después de entregada y 3 días antes de vencer → `Operador`/Ventas, `Administrador`).
  5. Transferencia pendiente de confirmar (Ventas → `Administrador`).

## Requisitos de calidad y autorización

- **Inmutabilidad y fidelidad:** la bitácora no se edita ni borra y nunca inventa datos ausentes en origen (`RC-REP-01`).
- **Rendimiento confirmado:** búsqueda en historial `< 3 s` con `2–5` usuarios simultáneos (`CL02.03.01`).
- **Permisos (`ADR-05`):** tableros financieros globales, gastos reales, CxP y bitácora completa solo para `Administrador`. Cada responsable de área ve únicamente reportes operativos de su propia área (`RF-REP-04`, `RC-REP-02`).

## Fuera de alcance y restricciones

- Solo consulta y exportación: no modifica registros de otras áreas (`R-REP-01`).
- No audita clics, búsquedas ni lecturas rutinarias (`R-REP-02`).
- Sin cálculo fiscal interno, timbrado PAC ni nómina (`R-REP-03`).
- Sin envío automático externo (WhatsApp/correo) a clientes hoy (`R-05`); queda como mejora futura.
