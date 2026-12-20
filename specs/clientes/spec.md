# Especificación: Clientes

- **Estado:** Alineada con M02 y `ADR-01` a `ADR-08` (20 de diciembre de 2026).
- **Fuente normativa:** [`CL02.01.01_CLIENTES.md`](../../docs/architecture/curriculum/Classes/M02/Aplicacion/CL02.01.01_CLIENTES.md) y [`arc42/08_conceptos_transversales.md`](../../docs/architecture/arc42/08_conceptos_transversales.md).
- **Arquitectura objetivo:** monolito modular web (`ADR-01`), `PostgreSQL` (`ADR-06`), `Python`/`FastAPI` + frontend web responsive (`ADR-07`), permisos por acción (`ADR-05`).

## Alcance

Administración de identificación, contacto, múltiples contactos/sucursales (empresas o escuelas) y consulta transversal (*Vista 360°*), sin mover la propiedad de cotizaciones, pedidos, pagos ni maquila al área de Clientes.

## Requisitos funcionales

- **CLI-01 (Formulario base simple):** alta, consulta y edición con nombre y teléfono o correo obligatorios; empresa y RFC opcionales para cualquier persona o empresa (`RF-CLI-01`).
- **CLI-02 (Contactos y sucursales):** asociar opcionalmente múltiples contactos y sucursales a un cliente (empresa o escuela) distinguiendo quién solicita, quién recibe y quién paga/factura sin duplicar el cliente (`RF-CLI-02`).
- **CLI-03 (Snapshots comerciales):** al crear una cotización o pedido para una empresa, copiar como *snapshot* tanto los datos de la empresa como los de la persona que solicita/pide y el RFC si se capturó (`RF-CLI-03`).
- **CLI-04 (Detección de duplicados):** advertir al dar de alta si ya existe un cliente con el mismo teléfono o nombre similar (`RF-CLI-04`).
- **CLI-05 (Archivado no destructivo):** impedir el borrado físico de clientes con cotizaciones o pedidos asociados; solo permitir inactivar/archivar (`RF-CLI-05`).
- **CLI-06 (Vista 360° y recompra):** consulta transversal de solo lectura de diseños, cotizaciones, pedidos y saldo por cliente, más acción de repetir cotización previa recalculando a costos vigentes (`RF-CLI-06`).

## Requisitos de calidad y autorización

- **Privacidad:** solo usuarios internos autenticados consultan clientes (`RC-CLI-01`). La política legal de retención/supresión definitiva permanece `pendiente` (`AM-CLI-02`).
- **Integridad:** editar un cliente nunca altera *snapshots* históricos (`RC-CLI-02`).
- **Permisos (`ADR-05`):** `Operador` y `Administrador` crean, editan y consultan clientes; solo `Administrador` archiva clientes con historial.

## Auditoría (`ADR-04`)

- Eventos auditables: archivo de cliente y cambios de datos fiscales o contacto principal.

## Fuera de alcance y restricciones

- Clientes no tienen acceso directo a la aplicación (`R-CLI-02`).
- No incluye CRM corporativo completo (embudo previo a cotizar, campañas masivas, *lead scoring*, suscripciones) (`R-CLI-03`).
- Clientes no es dueño de cotizaciones, pedidos, entregas ni pagos (`R-CLI-01`).
