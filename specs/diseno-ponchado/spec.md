# Especificación: Diseño y Ponchado

- **Estado:** Alineada con M02 y `ADR-01` a `ADR-08` (20 de diciembre de 2026).
- **Fuente normativa:** [`CL02.01.01_DISENO_Y_PONCHADO.md`](../../docs/architecture/curriculum/Classes/M02/Aplicacion/CL02.01.01_DISENO_Y_PONCHADO.md) y [`arc42/08_conceptos_transversales.md`](../../docs/architecture/arc42/08_conceptos_transversales.md).
- **Arquitectura objetivo:** almacenamiento binario separado por nivel de acceso (`ADR-03`), `PostgreSQL` para metadatos (`ADR-06`), `ADR-01`, `ADR-04`, `ADR-05`, `ADR-07`.

## Alcance

Área unificada (**Diseño y Ponchado**) responsable del catálogo de diseños, variantes derivadas, solicitudes de preparación/ajuste, hoja técnica opcional, aprobación opcional de muestras y resguardo diferenciado de archivos editables y operativos.

## Requisitos funcionales

- **DIS-01 (Catálogo y validación):** registrar, consultar y actualizar diseños con nombre/categoría, dimensiones (> 0), tiempo de corrida (> 0) y archivo operativo o ficha técnica básica, validado por **Diseño y Ponchado** (`RF-DIS-01.1`–`01.4`, `AM-DIS-02`).
- **DIS-02 (Diseño base y variantes):** registrar configuraciones derivadas ligadas al diseño base conservando el identificador de variante y la trazabilidad anterior sin sobrescribir el diseño base (`RF-DIS-02.1`–`02.4`). La terminología exacta entre "configuración/variante/versión" sigue `pendiente` (`AM-DIS-01`).
- **DIS-03 (Solicitudes de preparación/ajuste):** Ventas o Producción registran solicitudes ligadas a diseño/cotización con solicitante, motivo y fecha requerida opcional. Estados: `Pendiente → En proceso → Completada` (o `Rechazada`/`Cancelada`). Las correcciones se registran sin sobrescribir antecedentes (`RF-DIS-03.1`–`03.5`, `AM-DIS-03`).
- **DIS-04 (Separación de archivos, `ADR-03`):**
  - Editable maestro (`.emb`): restringido a `Diseño y Ponchado` y `Administrador`.
  - Operativo de máquina (`.dst`, `.pes`, `.exp`): consultable/descargable por `Producción` (`Jefe de producción`, `Operador`), `Diseño y Ponchado` y `Administrador`.
  - Imágenes de muestra: `.png`/`.jpg` (`AM-DIS-04`, `AM-DIS-07`).
- **DIS-05 (Hoja técnica opcional):** opcional al inicio y llenada cuando el diseño va a producción; incluye secuencia de hilos por aguja, pellón, bastidor sugerido y posición en prenda (`RF-DIS-05.1`, `AM-DIS-05`).
- **DIS-06 (Aprobación opcional de muestra):** solo `Administrador` o usuarios con el permiso granular **`muestras:registrar_decision`** registran foto/muestra y respuesta del cliente (`Aprobada` / `Rechazada` con motivo). Si se rechaza, se genera solicitud de ajuste y Producción no inicia la corrida hasta nueva aprobación (`RF-DIS-06.1`, `AM-DIS-06`).

## Requisitos de calidad y autorización

- **Asociación e integridad:** metadatos y archivos permanecen ligados al diseño correcto y las versiones anteriores se distinguen de la vigente (`RC-DIS-01`, `RC-DIS-02`).
- **Permisos (`ADR-05`):** `Diseño y Ponchado` y `Administrador` suben/editan `.emb`, ficha técnica y aprobación de muestras (delegable dentro del área). Descarga de `.dst` operativo permitida a `Diseño y Ponchado`, `Jefe de producción` y `Administrador` (delegable solo para `.dst`).

## Auditoría (`ADR-04`)

- Eventos auditables: carga/actualización de `.emb` o `.dst` y cambio de estado de muestra (aprobada/rechazada con motivo).

## Fuera de alcance y restricciones

- El ponchado y la digitalización ocurren fuera del software (`R-DIS-01`).
- Sin comité multinivel de órdenes de cambio (ECO) (`R-DIS-03`).
- Retención de archivos indefinida mientras exista el diseño en catálogo, con respaldo coordinado diario (`ADR-08`).
