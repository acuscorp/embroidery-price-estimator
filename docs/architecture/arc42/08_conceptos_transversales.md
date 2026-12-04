# 8. Conceptos transversales

**Estado del apartado:** En desarrollo (conceptos funcionales y criterios de dominio acordados; los mecanismos técnicos de implementación siguen `Pendientes`).

## 8.1 Identidad, autorización por permisos efectivos y excepciones

- **Separación entre Persona laboral, Usuario, Rol y Permiso (`Confirmado` / `Acordado`):**
  - El **Expediente de personal** (`Recursos Humanos`) registra quién trabaja en el taller (tenga o no acceso al software), sin mezclarse con credenciales.
  - El **Usuario** identifica a quien inicia sesión para atribuirle autoría de operaciones (`specs/pedidos/spec.md` A-01–A-05: bootstrap seguro, credenciales nunca en texto claro `NFR-06`).
  - El **Área / Rol** aporta un perfil base de acceso a información (`CL01.04.01 §3.5`), pero la autorización real depende de **permisos granulares por acción** asignables a roles o usuarios individuales, permitiendo que en un taller compacto una misma persona cubra más de una función (`CL01.02.01 §6.1.4`, `EVALUACION_CAPACIDADES_ADMIN §3`).
- **Operaciones sensibles que requieren permisos explícitos o de excepción (`Acordado`):**
  - Crear pedidos desde cotización aceptada; cancelar o reabrir/retroceder estados de pedidos.
  - Liberar inicio de producción sin anticipo completo o entrega con saldo pendiente.
  - Descargar o modificar archivos fuente editables de ponchado (`.emb`) frente al acceso operativo de Producción solo a `.dst`.
  - Aprobar ajustes de inventario por diferencias de conteo o reincorporar devoluciones revisadas.
  - Actualizar costos base del Cotizador y consultar márgenes/utilidad financiera real.
- **Pendiente:** cerrar la matriz definitiva de roles/permisos y delimitar qué permisos puede otorgar el Administrador general, Dirección y cada responsable de área.

## 8.2 Trazabilidad e inmutabilidad de movimientos críticos (Auditoría)

- **Principio de no sobrescritura en registros financieros y operativos (`Confirmado`):**
  - Pagos, devoluciones, entregas, ajustes de entrega y ajustes de inventario se conservan siempre como movimientos individuales aditivos; nunca se borran ni editan cobros o entregas anteriores (`specs/pedidos/spec.md`, `001-finanzas-ventas`).
- **Bitácora transversal inmutable (`Acordado` en `CL01.02.01 §6.1.12` y `EVALUACION_CAPACIDADES_ADMIN §3`):**
  - Registra para cada cambio sensible: entidad y folio afectado, operación, usuario responsable, fecha/hora, valor anterior, valor nuevo y motivo obligatorio cuando aplica (retrocesos, cancelaciones, ajustes, excepciones de pago, cambios de precios/costos base).
  - **Exclusión deliberada:** no se auditan clics, búsquedas ni consultas rutinarias de lectura que no alteran información del negocio.

## 8.3 Aislamiento histórico mediante *Snapshots*

- Cada cotización guardada conserva su propio *snapshot* de parámetros financieros, costos de materiales, márgenes e IVA (`specs/cotizador/spec.md`).
- Cada pedido creado conserva el *snapshot* aprobado del diseño, cantidad e importes de origen (`specs/pedidos/spec.md`).
- Gracias a este concepto transversal, actualizar precios de insumos en `Compras/Configuración` protege las cotizaciones nuevas sin corromper acuerdos comerciales ni estados de resultados históricos.

## 8.4 Consulta transversal y analítica sin duplicar propiedad de datos

- `Historial y reportes`, la `Vista 360° del cliente` y el `Tablero ejecutivo de Dirección` operan como **capas de consulta transversal de solo lectura** sobre los registros mantenidos por cada ámbito propietario (`Cotizaciones`, `Pedidos`, `Producción`, `Almacén`, `Compras`, `Finanzas/Contabilidad`), evitando crear fuentes de verdad paralelas (`CL01.02.01 §6.1.12`, `EVALUACION_CAPACIDADES_ADMIN §3`).
- Se contempla **exportación estructurada limpia (CSV/Excel)** tanto para el contador externo como para alimentar en una etapa posterior modelos estadísticos o de inteligencia artificial sobre series históricas de tiempos reales, mermas y demanda (`PLAN_TRABAJO_ARQUITECTURA.md`).

## 8.5 Reglas transversales de cálculo monetario y consistencia

- Exactitud decimal determinista en importes, impuestos, saldos y prorrateos (evitando errores de redondeo flotante entre cotización, pagos y devoluciones).
- Operaciones compuestas críticas (como crear un pedido descontando cantidad asignable de la cotización, o confirmar entrada física actualizando pendientes de compra) deben comportarse de forma atómica para impedir estados intermedios inconsistentes.

## Trazabilidad de fuentes

- [CL01.02.01_ELEMENTOS_RESPONSABILIDADES_Y_RELACIONES.md](../diagnostico/CL01.02.01_ELEMENTOS_RESPONSABILIDADES_Y_RELACIONES.md) (§6.1.4, §6.1.12)
- [CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md](../diagnostico/CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md) (§3.3–3.5)
- [specs/cotizador/spec.md](../../../specs/cotizador/spec.md), [specs/pedidos/spec.md](../../../specs/pedidos/spec.md), [specs/001-finanzas-ventas/spec.md](../../../specs/001-finanzas-ventas/spec.md)
- [EVALUACION_CAPACIDADES_NEGOCIO.md](../diagnostico/EVALUACION_CAPACIDADES_NEGOCIO.md) y [EVALUACION_CAPACIDADES_ADMIN.md](../diagnostico/EVALUACION_CAPACIDADES_ADMIN.md)
