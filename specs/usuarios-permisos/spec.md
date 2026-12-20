# Especificación: Usuarios, Roles y Permisos

- **Estado:** Alineada con M02 y `ADR-01` a `ADR-08` (20 de diciembre de 2026).
- **Fuente normativa:** [`CL02.01.01_USUARIOS_ROLES.md`](../../docs/architecture/curriculum/Classes/M02/Aplicacion/CL02.01.01_USUARIOS_ROLES.md) y [`arc42/08_conceptos_transversales.md`](../../docs/architecture/arc42/08_conceptos_transversales.md) (§8.1.1).
- **Arquitectura objetivo:** `ADR-01`, `ADR-04`, `ADR-05` (catálogo formal de permisos), `ADR-06`, `ADR-07`.

## Alcance

Autenticación individual, modelo de **6 roles base + permisos granulares**, delegación por responsable de área, bootstrap seguro del primer `Administrador` y ciclo de vida de cuentas.

## Requisitos funcionales

- **USR-01 (Autenticación y autoría):** toda operación auditable se asocia al usuario autenticado (`RF-USR-01`).
- **USR-02 (Roles base y permisos granulares, `ADR-05`):** soportar `Administrador`, `Operador`, `Jefe de producción`, `Almacén`, `Diseño y Ponchado` y `Compras`, más permisos granulares por usuario para multifunción (`RF-USR-02`). La matriz cerrada y regla de mínimo privilegio viven en [`arc42/08_conceptos_transversales.md`](../../docs/architecture/arc42/08_conceptos_transversales.md) (§8.1.1).
- **USR-03 (Gestión y delegación):** solo `Administrador` crea/desactiva cuentas y asigna roles/permisos globales; cada responsable de área puede otorgar/retirar permisos granulares **únicamente dentro de su propia área** (`RF-USR-03`, `R-USR-02`).
- **USR-04 (Continuidad administrativa):** impedir desactivar o quitar el rol al último `Administrador` activo; desactivar lógicamente sin borrar para conservar auditoría (`RF-USR-04`).
- **USR-05 (Bootstrap seguro):** asistente de primer inicio cuando no exista ninguna cuenta, sin credenciales predeterminadas ni registro público (`RF-USR-05`, `R-USR-01`).
- **USR-06 (Separación de expediente laboral):** enlace opcional hacia el expediente básico de RRHH (`RF-USR-06`).

## Requisitos de calidad y autorización

- **Autorización efectiva:** validada siempre en servicios/backend (`FastAPI`), no solo ocultando controles en UI (`RC-USR-01`).
- **Seguridad de credenciales:** hash seguro (nunca texto claro ni logs/snapshots) (`RC-USR-02`).
- **Principio por defecto:** todo lo no abierto explícitamente a `Operador` o a un rol de área queda restringido solo a `Administrador`.

## Auditoría (`ADR-04`)

- Eventos auditables: alta/desactivación de cuenta, cambio de rol base y otorgamiento/revocación de permiso granular (incluyendo quién delegó).

## Pendiente y fuera de alcance

- `Pendiente`: flujo de restablecimiento de contraseña por el `Administrador` (`AM-USR-01`).
- Sin registro público ni acceso de clientes/proveedores (`R-USR-01`).
