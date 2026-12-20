# Especificación: Personal y Asistencia Ligera (RRHH)

- **Estado:** Alineada con M02 y `ADR-01` a `ADR-08` (20 de diciembre de 2026).
- **Fuente normativa:** [`CL02.01.01_PERSONAL_RRHH.md`](../../docs/architecture/curriculum/Classes/M02/Aplicacion/CL02.01.01_PERSONAL_RRHH.md) y [`arc42/08_conceptos_transversales.md`](../../docs/architecture/arc42/08_conceptos_transversales.md).
- **Arquitectura objetivo:** `ADR-01`, `ADR-04`, `ADR-05`, `ADR-06`, `ADR-07`.

## Alcance

Expediente laboral básico (separado de las credenciales de acceso) y registro ligero de turnos, asistencias, ausencias y horas extra exportable para el contador externo.

## Requisitos funcionales

- **RRHH-01 (Expediente básico):** solo `Administrador` registra, consulta y edita nombre completo, puesto/área, fecha de ingreso, estado laboral (`Activo`/`Inactivo`), teléfono personal, contacto de emergencia y enlace opcional a cuenta de usuario (`RF-RRHH-01`).
- **RRHH-02 (Turnos y asistencia ligera):** turno base configurable por persona o taller (ej. L-V 9:00–18:00, Sáb 9:00–14:00). El personal con cuenta registra/propone entrada, salida, ausencia o cambio de turno; `Jefe de producción` o `Administrador` aprueba (`RF-RRHH-02`).
- **RRHH-03 (Exportación a contador):** exportar resumen de asistencias, ausencias y horas extra aprobadas por periodo (`RF-RRHH-03`, `RF-REP-05`).

## Requisitos de calidad y autorización

- **Privacidad:** expediente y contacto de emergencia solo visibles/editables por `Administrador` (`RC-RRHH-01`).
- **Trazabilidad:** toda incidencia aprobada conserva autor, aprobador y fecha/hora (`RC-RRHH-02`).
- **Permisos (`ADR-05`):** expediente exclusivo de `Administrador`. Aprobación de asistencia por `Jefe de producción` o `Administrador` (delegable dentro de Producción).

## Auditoría (`ADR-04`)

- Eventos auditables: alta/baja/edición de expediente laboral y aprobación/rechazo de asistencia o ausencia.

## Fuera de alcance y restricciones

- Sin cálculo interno de nómina, obligaciones laborales, comisiones de Ventas ni pago por destajo (`R-RRHH-01`, `R-RRHH-03`).
- El expediente permanece separado de las cuentas de usuario; no exige que todo trabajador tenga cuenta (`R-RRHH-02`).
