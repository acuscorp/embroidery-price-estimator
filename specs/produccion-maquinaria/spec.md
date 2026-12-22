# Especificación: Producción y Maquinaria

- **Estado:** Alineada con M02 y `ADR-01` a `ADR-08` (20 de diciembre de 2026).
- **Fuente normativa:** [`CL02.01.01_PRODUCCION_Y_MAQUINARIA.md`](../../docs/architecture/curriculum/Classes/M02/Aplicacion/CL02.01.01_PRODUCCION_Y_MAQUINARIA.md) y [`arc42/08_conceptos_transversales.md`](../../docs/architecture/arc42/08_conceptos_transversales.md).
- **Arquitectura objetivo:** `ADR-01` (monolito modular), `ADR-02` (estado vivo + bandeja de alertas críticas), `ADR-04`, `ADR-05`, `ADR-06`, `ADR-07`.

## Alcance

Coordinación y registro de ejecución de Pedidos en taller, asignación de operadores y bordadoras, registro de tiempos activos reales, cola visual por máquina, merma, estado de maquinaria y comparación estimado vs. real.

## Requisitos funcionales

- **PROD-01 (Pedidos asignados):** Operadores consultan sus Pedidos asignados y especificaciones necesarias, incluyendo archivo operativo `.dst` (`RF-PROD-01`).
- **PROD-02 (Viabilidad operativa):** registrar aceptación operativa o problemas del archivo (comunicando fallas a Diseño y Ponchado). La aceptación operativa **no** inicia el Pedido (`RF-PROD-02`, `R-PROD-02`, `R-PROD-03`).
- **PROD-03 (Asignaciones multi-operador/máquina):** `Jefe de producción` o `Administrador` asignan uno o varios operadores y una o varias máquinas por Pedido (por turnos, etapas o paralelo), conservando historial y autoría (`RF-PROD-03`, `RF-PROD-04`, `AM-PROD-02`, `AM-PROD-03`).
- **PROD-04 (Eventos y tiempo activo real):** registrar inicio, pausa, reanudación y finalización con fecha/hora, actor, máquina y motivo cuando aplique. El tiempo real se mide por Pedido excluyendo periodos en espera (`RF-PROD-05`, `RF-PROD-06`). Los subestados internos (`En proceso`, `En espera`, `Completado`) no sustituyen el ciclo oficial del Pedido (`AM-PROD-01`).
- **PROD-05 (Excepción de anticipo 50 %):** si el Pedido no alcanza 50 % de anticipo confirmado, se advierte; solo `Jefe de producción` o `Administrador` pueden autorizar excepción de inicio con motivo obligatorio (`RF-VTA-06`, `arc42/08` §8.1.1).
- **PROD-06 (Cola y prioridad por bordadora):** cola visual por máquina ordenada por prioridad manual (`normal` / `urgente`) y fecha comprometida, usando tiempo estimado × cantidad (`RF-PROD-08`, `AM-PROD-04`).
- **PROD-07 (Merma):** registrar piezas dañadas y motivo (falla de máquina, error humano, tela, etc.) ligadas al Pedido; Almacén/Compras decide reposición sin descuento automático desde Producción (`RF-PROD-09`, `AM-PROD-05`).
- **PROD-08 (Maquinaria y mantenimiento):** estados `Operativa`, `En mantenimiento` y `Fuera de servicio` (**bloquea estrictamente con `409`** asignar o iniciar nuevos Pedidos; debe cambiarse a `Operativa` primero), bitácora de fallas y recordatorios al `Jefe de producción` (`RF-PROD-10`, `RF-PROD-11`, `AM-PROD-06`, confirmado 2026-12-22).
- **PROD-09 (Comparación estimado vs. real):** comparar tiempo estimado de Diseño contra tiempo real productivo por trabajo (`RF-PROD-12`, `R-PROD-07`).
- **PROD-10 (Aviso a Ventas):** marcar `Listo para entregar` visible por estado vivo para Ventas (`ADR-02`).

## Requisitos de calidad y autorización

- **Trazabilidad:** reconstruir qué ocurrió, quién intervino, con qué máquina y cuándo (`RC-PROD-01`).
- **Permisos (`ADR-05`):** `Jefe de producción` y `Administrador` asignan, priorizan, cambian estado de máquinas y autorizan excepción de 50 % (la excepción **no** es delegable). `Operador` solo consulta sus Pedidos y registra eventos propios.

## Auditoría (`ADR-04`) y alertas (`ADR-02`)

- **Auditoría:** inicio/pausa/fin, excepción de anticipo 50 % con motivo, merma con motivo, cambio de prioridad o estado de máquina.
- **Alerta crítica en bandeja:** **faltante urgente en máquina** (Producción → `Almacén`, `Compras`, `Administrador`).

## Fuera de alcance y restricciones

- Sin planificación algorítmica automática (APS) ni medición de micro-paros (OEE) (`R-PROD-08`).
- Producción no modifica ponchados, inventarios ni entregas al cliente (`R-PROD-02`, `R-PROD-06`).
