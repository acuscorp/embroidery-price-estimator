# 6. Vista runtime

**Estado del apartado:** Alineado con **M02**, **`ADR-01`–`ADR-08`** y **`CL03.04.01`** (2026-12-21). Describe los escenarios de colaboración y la máquina de estados del `Pedido` del sistema objetivo. Las etiquetas *síncrona* y *asíncrona* expresan si quien inicia el paso en el negocio debe esperar el resultado; no describen código implementado hoy.

## 6.1 Escenario principal: de la cotización a la entrega y liquidación (ruta normal vigente)

```mermaid
sequenceDiagram
    actor C as Cliente
    actor V as Ventas
    participant CAT as Catálogo de Diseños
    participant COT as Cotizaciones
    participant PED as Pedidos
    participant PAG as Finanzas de Pedidos
    actor PR as Producción
    actor FIN as Finanzas / Contabilidad

    C->>V: Solicita cotización
    V->>CAT: Consulta disponibilidad y datos técnicos del diseño (Síncrona)
    V->>COT: Elabora propuesta (recálculo inmediato) y entrega a Cliente
    C->>V: Confirma aceptación de cotización
    V->>COT: Registra aceptación (medio, fecha/hora, usuario) -> habilita Crear pedido
    V->>PED: Crea manualmente Pedido(s) por diseño y cantidad en estado Pendiente (Síncrona)
    C->>V: Entrega anticipo / pago
    V->>PAG: Registra pago asociado al Pedido (y Finanzas revisa si fue efectivo)
    PR->>PED: Inicia trabajo -> cambia a En producción (descarga receta y .dst)
    PR->>PED: Finaliza bordado -> cambia a Listo para entregar
    V->>PED: Consulta pedidos en estado Listo para entregar (Síncrona)
    V->>C: Coordina y realiza entrega física (parcial o total) + cobra saldo restante
    V->>PAG: Registra cobro de liquidación y emite comprobante
    V->>PED: Registra piezas entregadas -> al completar netas pasa a Entregado
    FIN->>PAG: Revisa corte diario de caja por método de pago
```

### Reglas clave reconciliadas en la ruta normal (`Confirmado` / `Acordado`)

1. **Sin generación automática de Orden ni Pedidos:** registrar la aceptación de una cotización únicamente habilita la acción manual `Crear pedido`; cada pedido representa un único diseño y cantidad con su *snapshot* aprobado (`specs/pedidos/spec.md` Q-04).
2. **Transiciones de estado vigentes del Pedido:** `Pendiente` → `En producción` → `Listo para entregar` → `Entregado` (y `Cancelado` como estado terminal solo desde `Pendiente` si nunca inició producción; retrocesos y reaperturas exigen confirmación y motivo, `O-06`–`O-07`).
3. **Consulta de pedidos listos (`ADR-02` `C3`):** conforme a la coordinación híbrida aprobada, los flujos normales operan por estado vivo; Ventas identifica los trabajos terminados consultando los pedidos en estado `Listo para entregar` (`001-finanzas-ventas` FR-009, FR-013).

---

## 6.2 Variación A: diseño pendiente de digitalización o ajuste de ponchado

1. **Al cotizar:** si el diseño no existe o está incompleto en el Catálogo, Ventas registra una solicitud de digitalización; la cotización queda en espera conservando lo capturado. El área unificada de **Diseño y Ponchado** elabora y valida el ponchado fuera del software, sube los archivos (`.emb` y `.dst`), receta y parámetros al Catálogo, y el sistema notifica disponibilidad (*asíncrona*) para que Ventas retome y recalcule la cotización (`CL01.02.02 §4.2–4.3`).
2. **En piso de producción:** si durante la revisión de viabilidad o el bordado un archivo rompe hilo o frunce la tela, Producción registra una solicitud de ajuste hacia Diseño y Ponchado para generar una versión corregida trazable sin sobrescribir antecedentes (`CL01.02.01 §6.1.10`, `EVALUACION_CAPACIDADES_NEGOCIO §3`).

---

## 6.3 Variación B: condiciones de pago, transferencias por confirmar y cancelación

1. **Transferencias pendientes (`Acordado` en evaluación operativa):** una transferencia puede registrarse como *Pendiente de confirmar* sin reducir el saldo exigible hasta validar su ingreso bancario.
2. **Control de anticipo/liquidación (`Confirmado` en M02, `RF-VTA-06`, `arc42/08` §8.1.1):** el inicio de producción sin `50 %` confirmado advierte y admite excepción motivada por `Jefe de producción` o `Administrador`; la **entrega con saldo pendiente (`< 100 %` pagado confirmado) no admite excepción: queda bloqueada estrictamente**.
3. **Pagos directos y pedidos cancelados (`Confirmado` en `001-finanzas-ventas`):**
   - Cada pago o devolución se registra directamente en un único pedido sin distribución automática.
   - Si un pedido pasa a `Cancelado`, se rechazan pagos nuevos, desaparece la deuda exigible y cualquier cobro previo se muestra como pendiente de devolución mediante un movimiento separado e inmutable.

---

## 6.4 Variación C: falta de material y abastecimiento (`Producción ↔ Almacén ↔ Compras`)

1. **Prevención (`Acordado`):** cuando el stock disponible de un insumo con umbral configurado baja del mínimo, el sistema genera una notificación preventiva sin disparar compras automáticas.
2. **Falta durante un pedido (`CL01.02.02 §4.10`):**
   - Producción registra la incidencia (conservando folio del Pedido) → Almacén consulta existencias (*síncrona*).
   - **Con stock:** Almacén asigna/reserva el material y avisa disponibilidad a Producción (*asíncrona*).
   - **Sin stock:** Almacén avisa a Producción y emite alerta `C3` hacia Compras/`Administrador` → Compras gestiona con el proveedor y registra la adquisición ligada al folio origen → al llegar el material, **Almacén confirma físicamente la entrada** y aparta automáticamente para el Pedido → Compras actualiza cantidades recibidas/pendientes (habilitando *3-Way Match* y **actualización automática de costo base en Cotizador con bitácora de precio anterior y alerta obligatoria `R-07` si la variación supera `±15 %`**) → Almacén avisa a Producción que puede reanudar.

---

## 6.5 Variación D: reemplazo, rechazo o vencimiento de cotizaciones

- **Modificación de cotización emitida (`specs/pedidos/spec.md` Q-03):** se crea una copia con **folio nuevo** recalculada o ajustada; al confirmar el reemplazo, la cotización anterior queda cancelada conservando trazabilidad.
- **Seguimiento antes y después del vencimiento (`CL01.02.02 §4.9`, `EVALUACION_CAPACIDADES_NEGOCIO §6`):** Ventas revisa la bandeja de cotizaciones enviadas/próximas a vencer para dar seguimiento proactivo; si vence sin interés del cliente, se marca cancelada sin borrar el historial.

## 6.6 Máquina de estados de `Pedido` y flujo `R-07` (`CL03.04.01`)

Detalle completo de las secuencias de `Cotización → Pedido → Inicio de Producción`, `Compras → Alerta R-07 (±15 %)`, `Faltante urgente en máquina`, `Transferencia → Entrega 100 %`, `Muestra de diseño rechazada` y `Exportación al Contador externo` en [`CL03.04.01_UML_DE_COMPORTAMIENTO.md`](../curriculum/Classes/M03/Aplicacion/CL03.04.01_UML_DE_COMPORTAMIENTO.md).

```mermaid
stateDiagram-v2
    [*] --> Pendiente : crear desde Cotizacion Aceptada
    Pendiente --> Cancelado : cancelar [nunca inicio trabajo y es Admin] / bitacora + liberar almacen
    Pendiente --> EnProduccion : iniciar [pago confirmado >= 50% o excepcion motivada] / salida almacen
    EnProduccion --> Pendiente : retroceder [autorizado con motivo] / bitacora
    EnProduccion --> ListoParaEntregar : finalizar bordado / aviso a Ventas
    ListoParaEntregar --> Entregado : entregar [pago confirmado == 100%] / bitacora
    Entregado --> [*]
    Cancelado --> [*]
```

## Trazabilidad de fuentes

- [CL01.02.02_ESTRUCTURA_RUNTIME_Y_VISTAS.md](../diagnostico/CL01.02.02_ESTRUCTURA_RUNTIME_Y_VISTAS.md) (§4, §6)
- [ARC42_TRACEABILITY.md](../ARC42_TRACEABILITY.md) (§5 Reconciliación normativa)
- [specs/pedidos/spec.md](../../../specs/pedidos/spec.md) y [specs/001-finanzas-ventas/spec.md](../../../specs/001-finanzas-ventas/spec.md)
- [EVALUACION_CAPACIDADES_NEGOCIO.md](../diagnostico/EVALUACION_CAPACIDADES_NEGOCIO.md)
