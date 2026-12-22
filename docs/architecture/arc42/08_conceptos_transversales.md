# 8. Conceptos transversales

**Estado del apartado:** Alineado con M02 y `ADR-01` a `ADR-08` (2026-12-20). Cierra la matriz de permisos efectivos (`AM-USR-02`), el catálogo de eventos críticos auditables (`AM-REP-03`) y la lista de 5 alertas críticas en bandeja (`ADR-02` `C3`). Solo permanece pendiente el flujo técnico de restablecimiento de contraseña por el `Administrador` (`AM-USR-01`).

## 8.1 Identidad, autorización por permisos efectivos y excepciones

- **Separación entre Persona laboral, Usuario, Rol y Permiso (`Confirmado` / `Acordado`):**
  - El **Expediente de personal** (`Recursos Humanos`) registra quién trabaja en el taller (tenga o no acceso al software), sin mezclarse con credenciales.
  - El **Usuario** identifica a quien inicia sesión para atribuirle autoría de operaciones (`specs/pedidos/spec.md` A-01–A-05: bootstrap seguro, credenciales nunca en texto claro `NFR-06`).
  - El **Área / Rol** aporta un perfil base de acceso a información (`CL01.04.01 §3.5`), pero la autorización real depende de **permisos granulares por acción** asignables a roles o usuarios individuales, permitiendo que en un taller compacto una misma persona cubra más de una función (`CL01.02.01 §6.1.4`, `EVALUACION_CAPACIDADES_ADMIN §3`).
- **Operaciones sensibles que requieren permisos explícitos o de excepción (`Acordado`):**
  - Crear pedidos desde cotización aceptada; cancelar o reabrir/retroceder estados de pedidos.
  - Liberar inicio de producción sin anticipo confirmado del 50 % (advertencia con excepción autorizada y motivo obligatorio por `Jefe de producción` o `Administrador`). La entrega con saldo pendiente (< 100 % pagado confirmado) **no** admite excepción: queda bloqueada estrictamente (`RF-VTA-06`, `RF-COT-14.2`).
  - Descargar o modificar archivos fuente editables de ponchado (`.emb`) frente al acceso operativo de Producción solo a `.dst`.
  - Aprobar ajustes de inventario por diferencias de conteo o reincorporar devoluciones revisadas.
  - Actualizar costos base del Cotizador y consultar márgenes/utilidad financiera real.
- **Cierre (`Confirmado`, 2026-12-20):** la matriz definitiva de roles y permisos y la regla de delegación quedan cerradas en §8.1.1 (`AM-USR-02` / `ADR-05`). Solo queda pendiente de detallar el flujo de restablecimiento de contraseña por el `Administrador` (`AM-USR-01`).

### 8.1.1 Matriz cerrada de permisos efectivos (`AM-USR-02` / `ADR-05`)

- **Principio por defecto (mínimo privilegio):** toda acción no explícitamente abierta a `Operador` o a un rol de área queda restringida únicamente a `Administrador`.
- **Roles base (6):** `Administrador`, `Operador`, `Jefe de producción`, `Almacén`, `Diseño y Ponchado`, `Compras`. Los permisos granulares adicionales permiten cubrir multifunción sin mezclar responsabilidades.
- **Delegación:** solo `Administrador` crea/desactiva cuentas y asigna roles o permisos globales (sin poder desactivar ni quitar rol al último `Administrador` activo). Cada responsable de área puede otorgar o retirar permisos granulares **únicamente dentro de su propia área**, nunca privilegios de `Administrador` ni cuentas globales (`RF-USR-03`, `R-USR-02`).

| Área | Acción sensible | Roles permitidos por defecto | Delegable por responsable de área |
|---|---|---|---|
| **Cotizaciones** | Crear / editar borrador / registrar entrega / consultar propias | `Operador`, `Administrador` | No |
| **Cotizaciones** | Cancelar cotización aceptada (solo por reemplazo vinculado) | `Administrador` | No |
| **Clientes** | Alta / edición básica y consulta | `Operador`, `Administrador` | No |
| **Clientes** | Archivar cliente con historial | `Administrador` | No |
| **Pedidos y Ventas** | Crear pedido desde cotización aceptada | `Operador`, `Administrador` | No |
| **Pedidos y Ventas** | Registrar cobros en efectivo/tarjeta y solicitudes de transferencia | `Operador`, `Administrador` | No |
| **Pedidos y Ventas** | Confirmar transferencias (`Pendiente de confirmar` → confirmado) | `Administrador` | No |
| **Pedidos y Ventas** | Registrar devoluciones / reembolsos y cierre diario de caja | `Administrador` | No |
| **Pedidos y Ventas** | Cancelar pedido `Pendiente` (con motivo obligatorio) | `Administrador` | No |
| **Pedidos y Ventas** | Entregar pedido (bloqueo estricto si pagado confirmado < 100 %) | `Operador`, `Administrador` | No |
| **Diseño y Ponchado** | Subir/editar `.emb` y ficha técnica | `Diseño y Ponchado`, `Administrador` | Sí (dentro de Diseño y Ponchado) |
| **Diseño y Ponchado** | Registrar aprobación/rechazo de muestra (`muestras:registrar_decision`) | `Administrador` + usuarios con permiso granular específico | Sí (solo dentro de Diseño y Ponchado) |
| **Diseño y Ponchado** | Descargar `.dst` (`.pes`/`.exp`) operativo | `Diseño y Ponchado`, `Jefe de producción`, `Administrador` | Sí (solo `.dst` operativo) |
| **Producción** | Asignar operadores/máquinas, prioridad, registrar tiempos/merma y marcar `Listo para entregar` | `Jefe de producción`, `Administrador` (y `Operador` solo para sus registros asignados) | Sí (dentro de Producción) |
| **Producción** | Autorizar excepción de inicio sin anticipo del 50 % (con motivo) | `Jefe de producción`, `Administrador` | No |
| **Producción** | Cambiar estado de máquina (`Operativa` / `En mantenimiento` / `Fuera de servicio`) | `Jefe de producción`, `Administrador` | Sí (dentro de Producción) |
| **Almacén** | Registrar entradas, salidas, devoluciones, custodia maquila y ubicación | `Almacén`, `Administrador` | Sí (dentro de Almacén) |
| **Almacén** | Aprobar **todo ajuste** de inventario por diferencia de conteo (`AM-ALM-06`) | `Administrador` | No |
| **Compras** | Registrar órdenes de compra, recepciones y 3-Way Match | `Compras`, `Administrador` | Sí (dentro de Compras) |
| **Compras** | Aprobar pagos a proveedores, prepagos pendientes de recibir y archivar proveedores | `Administrador` | No |
| **Compras** | Revertir costo base autoactualizado (`R-07`, variación > `±15 %`) | `Administrador` | No |
| **Configuración** | Editar materiales, gastos, metas, niveles y costos base | `Administrador` | No |
| **Contabilidad** | Registrar gastos reales, pagar CxP, capturar CFDI manual y consultar P&L | `Administrador` | No |
| **Personal / RRHH** | Ver/editar expediente laboral básico | `Administrador` | No |
| **Personal / RRHH** | Registrar entrada/salida/ausencia propia | `Operador` / personal con cuenta | No |
| **Personal / RRHH** | Aprobar asistencia/ausencias | `Jefe de producción`, `Administrador` | Sí (dentro de Producción) |
| **Reportes y Bitácora** | Ver reportes operativos de su propia área | Responsable de cada área (`Jefe de producción`, `Almacén`, `Diseño y Ponchado`, `Compras`), `Administrador` | No |
| **Reportes y Bitácora** | Ver tableros de rentabilidad, gastos reales, CxP y bitácora completa | `Administrador` | No |
| **Usuarios y Permisos** | Crear/desactivar cuentas y otorgar roles/permisos globales | `Administrador` | No |

## 8.2 Trazabilidad e inmutabilidad de movimientos críticos (Auditoría)

- **Principio de no sobrescritura en registros financieros y operativos (`Confirmado`):**
  - Pagos, devoluciones, entregas, ajustes de entrega y ajustes de inventario se conservan siempre como movimientos individuales aditivos; nunca se borran ni editan cobros o entregas anteriores (`specs/pedidos/spec.md`, `001-finanzas-ventas`).
- **Bitácora transversal inmutable (`Acordado` en `CL01.02.01 §6.1.12` y `EVALUACION_CAPACIDADES_ADMIN §3`):**
  - Registra para cada cambio sensible: entidad y folio afectado, operación, usuario responsable, fecha/hora, valor anterior, valor nuevo y motivo obligatorio cuando aplica (retrocesos, cancelaciones, ajustes, excepciones de pago, cambios de precios/costos base).
  - **Exclusión deliberada:** no se auditan clics, búsquedas ni consultas rutinarias de lectura que no alteran información del negocio.

### 8.2.1 Catálogo cerrado de eventos críticos auditables (`AM-REP-03` / `ADR-04`)

Implementación objetivo: bitácora central *append-only* con actor, fecha/hora, entidad/folio, operación, valor anterior, valor nuevo y motivo obligatorio cuando aplica.

| Área | Eventos auditables |
|---|---|
| **Cotizaciones** | Emisión/entrega, nueva versión o reemplazo vinculado, cambio de estado (`Aceptada`/`Rechazada`/`Cancelada`), modificación de vigencia. |
| **Clientes** | Archivo de cliente y cambios de datos fiscales/contacto principal. |
| **Pedidos y Ventas** | Creación desde cotización, cancelación con motivo, cambio/retroceso de estado, registro de cobro, confirmación de transferencia, reembolso, entrega, corte diario de caja. |
| **Diseño y Ponchado** | Carga/actualización de `.emb` o `.dst`, cambio de estado de muestra (aprobada/rechazada con motivo). |
| **Producción** | Inicio/pausa/fin de producción, excepción de anticipo del 50 % con motivo, registro de merma con motivo, cambio de prioridad o estado de máquina. |
| **Almacén** | Entrada/salida/devolución, reserva por faltante, ingreso/egreso de maquila de cliente, ajuste por conteo y su aprobación. |
| **Compras y Costos** | Confirmación de compra/recepción, prorrateo de flete, prepago pendiente de recibir, autoactualización de costo base en Cotizador (incluyendo precio anterior) y reversión (`R-07`). |
| **Contabilidad** | Registro/edición de gasto real, pago de cuenta por pagar, cambio de estado/UUID de CFDI manual. |
| **Configuración** | Cambio de tarifas, costos base, materiales, metas o niveles. |
| **Personal / RRHH** | Alta/baja/edición de expediente laboral y aprobación/rechazo de asistencia o ausencia. |
| **Usuarios y Permisos** | Alta/desactivación de cuenta, cambio de rol base y otorgamiento/revocación de permiso granular (incluyendo quién delegó). |

### 8.2.2 Lista cerrada de alertas críticas en bandeja (`ADR-02` `C3`)

Los flujos operativos normales se coordinan mediante **estado vivo compartido** en el monolito modular (`ADR-01`). Solo las siguientes **5 alertas críticas** generan notificación persistida en bandeja interna (sin automatizar hoy envíos externos a clientes por `R-05`):

1. **Faltante urgente en máquina** (Producción → `Almacén`, `Compras`, `Administrador`).
2. **Stock mínimo alcanzado** (Almacén → `Compras`, `Administrador`).
3. **Variación de costo base > `±15 %`** al confirmar compra (`R-07`, Compras → `Administrador`).
4. **Cotizaciones sin respuesta** (3 días después de entregada y 3 días antes de vencer → `Operador` / Ventas, `Administrador`; envío manual al cliente).
5. **Transferencia pendiente de confirmar** (Ventas → `Administrador`).

## 8.3 Aislamiento histórico mediante *Snapshots*

- Cada cotización guardada conserva su propio *snapshot* de parámetros financieros, costos de materiales, márgenes e IVA (`specs/cotizador/spec.md`).
- Cada pedido creado conserva el *snapshot* aprobado del diseño, cantidad e importes de origen (`specs/pedidos/spec.md`).
- Gracias a este concepto transversal, actualizar precios de insumos en `Compras/Configuración` protege las cotizaciones nuevas sin corromper acuerdos comerciales ni estados de resultados históricos.
- **Almacenamiento binario separado (`ADR-03`):** los metadatos y *snapshots* residen en la base de datos (`PostgreSQL`), mientras que los archivos binarios (`.emb` restringido a Diseño/Admin, `.dst` operativo para Producción e imágenes de referencia `.png`/`.jpg` máx. `5 MB`, 3 por línea) se almacenan de forma separada con control de acceso por nivel.

## 8.4 Consulta transversal y analítica sin duplicar propiedad de datos

- `Historial y reportes`, la `Vista 360° del cliente` y el `Tablero ejecutivo de Dirección` operan como **capas de consulta transversal de solo lectura** sobre los registros mantenidos por cada ámbito propietario (`Cotizaciones`, `Pedidos`, `Producción`, `Almacén`, `Compras`, `Finanzas/Contabilidad`), evitando crear fuentes de verdad paralelas (`CL01.02.01 §6.1.12`, `EVALUACION_CAPACIDADES_ADMIN §3`).
- Se contempla **exportación estructurada limpia (CSV/Excel)** tanto para el contador externo como para alimentar en una etapa posterior modelos estadísticos o de inteligencia artificial sobre series históricas de tiempos reales, mermas y demanda (`PLAN_TRABAJO_ARQUITECTURA.md`).
- **Base de arquitectura objetivo (`ADR-04`, `ADR-06`, `ADR-07`):** las vistas de lectura operan sobre `PostgreSQL` a través de un backend `Python` (p. ej. `FastAPI`) y frontend web responsive.

## 8.5 Reglas transversales de cálculo monetario y consistencia

- Exactitud decimal determinista en importes, impuestos, saldos y prorrateos (evitando errores de redondeo flotante entre cotización, pagos y devoluciones).
- Operaciones compuestas críticas (como crear un pedido descontando cantidad asignable de la cotización, o confirmar entrada física actualizando pendientes de compra) deben comportarse de forma atómica (transacciones ACID en `PostgreSQL`, `ADR-06`) para impedir estados intermedios inconsistentes.
- **Continuidad y despliegue (`ADR-08`):** operación en VPS/PaaS ligero con HTTPS y respaldos diarios coordinados de base de datos y almacenamiento binario (`RPO = 24 h`, `RTO = mismo día`).

### 8.5.1 Garantías lógicas de concurrencia, idempotencia y errores (`CL04.05.03`)

Independientes del motor definitivo (`ADR-06` en estado `Propuesto / Por reconfirmar`):
- **Atomicidad e aislamiento** en folios, cantidades asignables, stock libre de `Almacén`, costos base (`R-07`), desactivación del último `Administrador` y registro en `Bitácora` (*todo o nada*).
- **Idempotencia** mediante clave de intento (`idempotency_key`) en escrituras sensibles (especialmente `Pagos` y creación de `Pedidos`) para evitar duplicados ante cortes de red o doble clic.
- **Errores en frontera:** `400/422` validación, `403` permiso (`ADR-05`), `409` conflicto de estado/carrera, `500` falla interna con *rollback* sin exponer consultas ni rutas internas. Detalle completo en [`CL04.05.03_CONCURRENCIA_Y_ERRORES.md`](../curriculum/Classes/M04/Aplicacion/CL04.05.03_CONCURRENCIA_Y_ERRORES.md).

## Trazabilidad de fuentes

- [CL01.02.01_ELEMENTOS_RESPONSABILIDADES_Y_RELACIONES.md](../diagnostico/CL01.02.01_ELEMENTOS_RESPONSABILIDADES_Y_RELACIONES.md) (§6.1.4, §6.1.12)
- [CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md](../diagnostico/CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md) (§3.3–3.5)
- [specs/cotizador/spec.md](../../../specs/cotizador/spec.md), [specs/pedidos/spec.md](../../../specs/pedidos/spec.md), [specs/001-finanzas-ventas/spec.md](../../../specs/001-finanzas-ventas/spec.md)
- [EVALUACION_CAPACIDADES_NEGOCIO.md](../diagnostico/EVALUACION_CAPACIDADES_NEGOCIO.md) y [EVALUACION_CAPACIDADES_ADMIN.md](../diagnostico/EVALUACION_CAPACIDADES_ADMIN.md)
