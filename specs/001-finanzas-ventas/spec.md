# Feature Specification: Finanzas de pedidos y coordinación de entregas desde Ventas

**Feature Branch**: `[001-finanzas-ventas]`

**Created**: 2026-12-02

**Status**: Actualizada 2026-12-20 (alineada con M02: `CL02.01.01_VENTAS.md` y `ADR-01` a `ADR-08`)

**Input**: User description: "Finanzas, recordando que Ventas es un departamento físico que usa cotizaciones, recibe pagos físicos y entrega material que sale de Producción. Producción avisa a Ventas cuando termina; el mecanismo no está definido, así que Ventas puede consultar qué pedido está listo y avisar al cliente."

## Contexto y límites

Esta especificación concreta cómo el departamento físico de Ventas utiliza la aplicación para registrar pagos recibidos y consultar pedidos listos para coordinar la entrega. Ventas es un actor organizacional, no una entidad de software ni un rol adicional.

La creación y aceptación de cotizaciones sigue `specs/cotizador/spec.md` y `specs/pedidos/spec.md`. La aceptación habilita la creación manual de pedidos; los pedidos conservan un diseño, sus cantidades, estados y snapshots. Esta especificación no introduce un registro `Venta` ni cambia esa regla.

Los pagos se asocian directamente a un pedido según P-01–P-05. Las entregas, ajustes y estados se rigen por O-06–O-10. Producción informa a Ventas cuando un pedido termina, pero el mecanismo no está definido. Por el momento, Ventas puede consultar el estado disponible en la aplicación y contactar al cliente por los medios del negocio.

Quedan fuera de alcance la contabilidad general, cuentas por pagar, nómina, impuestos distintos de los ya definidos en la cotización, ventas directas sin pedido y cualquier automatización de avisos a clientes o entre áreas.

## Clarifications

### Session 2026-12-02

- Q: ¿Se puede registrar un pago nuevo después de cancelar un pedido? → A: No; se rechazan pagos nuevos y se permiten devoluciones separadas de pagos existentes.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Registrar pagos recibidos (Priority: P1)

El personal de Ventas recibe un pago físico del cliente y lo registra en el pedido correspondiente para mantener actualizado el historial financiero.

**Why this priority**: El negocio necesita conservar cada cobro y conocer cuánto queda por cobrar o devolver.

**Independent Test**: Registrar dos pagos para un pedido y comprobar que ambos permanecen como movimientos individuales y actualizan el saldo sin alterarse.

**Acceptance Scenarios**:

1. **Given** un pedido activo, **When** un usuario registra un pago recibido con fecha, importe, método y nota opcional, **Then** el pago queda asociado únicamente a ese pedido y aparece en su historial.
2. **Given** un pedido con pagos previos, **When** Ventas registra otro pago, **Then** el nuevo movimiento se agrega sin editar ni reemplazar los anteriores.
3. **Given** un pago recibido por un pedido, **When** el usuario consulta el historial financiero, **Then** el movimiento se muestra con su importe, fecha y método.

### User Story 2 - Consultar saldo y devoluciones (Priority: P1)

El personal consulta el importe vigente del pedido, los pagos y devoluciones registrados y cualquier saldo o excedente que corresponda.

**Why this priority**: La información permite recibir pagos y atender devoluciones sin perder la trazabilidad del dinero.

**Independent Test**: Comparar el saldo mostrado con el total vigente menos los pagos netos, incluyendo un caso con excedente y otro con pedido cancelado.

**Acceptance Scenarios**:

1. **Given** un pedido activo con pagos y devoluciones, **When** se consulta su situación financiera, **Then** se muestra el total vigente menos los pagos netos.
2. **Given** que los pagos netos superan el total vigente, **When** se consulta el pedido, **Then** se muestra el excedente pendiente de devolver sin alterar los movimientos.
3. **Given** un pedido cancelado con pagos registrados, **When** se consulta su situación financiera, **Then** no se muestra deuda del pedido y se muestran los movimientos y el importe pendiente de devolución.
4. **Given** una devolución efectuada, **When** se registra, **Then** queda como movimiento separado y no elimina ni modifica el pago original.
5. **Given** un pedido cancelado, **When** Ventas intenta registrar un pago nuevo, **Then** la operación se rechaza; una devolución de pagos existentes sigue permitida.

### User Story 3 - Consultar pedidos listos y coordinar entrega (Priority: P1)

El personal de Ventas consulta qué pedidos llegaron a `Listo para entregar`, contacta al cliente por los medios habituales y registra las piezas entregadas.

**Why this priority**: El mecanismo de aviso de Producción aún no está definido; la consulta manual permite a Ventas conocer el trabajo terminado sin presuponer un canal.

**Independent Test**: Cambiar un pedido a `Listo para entregar`, verificar que Ventas lo identifica mediante consulta y registrar una entrega parcial y luego la entrega restante.

**Acceptance Scenarios**:

1. **Given** Producción marcó un pedido como `Listo para entregar`, **When** Ventas consulta los pedidos, **Then** puede identificar el pedido sin depender de un mecanismo de aviso específico.
2. **Given** un pedido listo para entregar, **When** Ventas registra una entrega parcial con fecha y cantidad, **Then** el movimiento se conserva y el pedido permanece pendiente hasta completar las piezas netas.
3. **Given** que las entregas netas completan la cantidad pedida, **When** se registra la entrega que completa el pedido, **Then** el estado pasa a `Entregado` y la fecha de entrega completa corresponde a ese movimiento.
4. **Given** un pedido que no está `Listo para entregar`, **When** se intenta registrar una entrega, **Then** la operación se rechaza.

### Edge Cases

- Si un pago no puede asociarse a exactamente un pedido, el sistema no lo registra como pago de pedido ni lo distribuye automáticamente.
- Si se registra un importe superior al total vigente, se conserva el movimiento y se muestra el excedente pendiente de devolver.
- Si el pedido se cancela, no se presenta deuda; los pagos y devoluciones existentes se conservan.
- Si el pedido se cancela, se rechazan pagos nuevos; se permiten devoluciones separadas de pagos ya registrados.
- Si un ajuste reduce las piezas entregadas netas de un pedido `Entregado`, el pedido vuelve a `Listo para entregar` conforme a O-10.
- Si Ventas no conoce el estado de un pedido o la información disponible está desactualizada, no se infiere que esté listo; el mecanismo de comunicación con Producción permanece fuera de alcance.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: La aplicación MUST permitir al personal de Ventas registrar cada pago efectivamente recibido en un único pedido.
- **FR-002**: Cada pago MUST conservar fecha, importe, método (`efectivo`, `transferencia`, `tarjeta` u `otro`) y nota opcional.
- **FR-003**: La aplicación MUST permitir varios pagos por pedido y conservar cada pago como movimiento independiente.
- **FR-004**: Una devolución MUST registrarse como movimiento separado y MUST NOT borrar ni sobrescribir el pago original.
- **FR-005**: La aplicación MUST calcular el saldo de pedidos activos como el total vigente menos los pagos netos.
- **FR-006**: Si los pagos netos superan el total vigente, la aplicación MUST mostrar el excedente pendiente de devolución.
- **FR-007**: Para pedidos cancelados, la aplicación MUST omitir deuda y mostrar los pagos, devoluciones y el importe pendiente de devolución.
- **FR-008**: La aplicación MUST asociar cada pago directamente con el pedido correspondiente y MUST NOT distribuir automáticamente un pago entre varios pedidos.
- **FR-009**: El personal de Ventas MUST poder consultar los pedidos cuyo estado sea `Listo para entregar`.
- **FR-010**: *(Actualizado M02, 2026-12-20 — `RF-VTA-05`, `RF-VTA-06`)* La aplicación MUST permitir a `Operador` y `Administrador` registrar entregas con fecha y cantidad solo cuando el pedido está `Listo para entregar` **y** tiene el **100 % pagado confirmado** (bloqueo estricto si el pago confirmado es `< 100 %`).
- **FR-018 (M02 — `RF-VTA-04`):** Los pagos por transferencia se registran en estado **`Pendiente de confirmar`**; solo el `Administrador` puede confirmar el depósito. Mientras estén pendientes no descuentan saldo ni cuentan para el 30/50/100 % de anticipo ni para utilidad real.
- **FR-019 (M02 — `RF-VTA-02`):** Únicamente el `Administrador` puede autorizar y registrar devoluciones monetarias (reembolsos) con motivo obligatorio.
- **FR-020 (M02 — `RF-VTA-07`, `RF-VTA-08`):** La aplicación MUST generar comprobantes/recibos imprimibles o PDF de abonos, devoluciones y entregas, y permitir únicamente al `Administrador` consultar/cerrar el corte diario de caja por método de pago y el reporte consolidado de saldos por cliente.
- **FR-011**: La aplicación MUST conservar cada entrega y cada ajuste como movimiento trazable, sin modificar movimientos anteriores.
- **FR-012**: El pedido MUST pasar a `Entregado` cuando las piezas netas entregadas completan la cantidad pedida; un ajuste que reduzca esa cantidad MUST devolverlo a `Listo para entregar`.
- **FR-013**: La aplicación MUST permitir a Ventas consultar los pedidos `Listo para entregar` aunque el mecanismo de aviso de Producción no esté definido. Esta especificación no prescribe ni implementa un canal de notificación.
- **FR-014**: La aplicación MUST NOT enviar una notificación automática al cliente en este alcance; Ventas contacta al cliente por los medios habituales del negocio.
- **FR-015**: Ventas MUST utilizar las capacidades de cotización existentes; esta especificación no cambia la aceptación, duplicación ni creación manual de pedidos definida en Q-01–Q-05.
- **FR-016**: *(Actualizado M02, 2026-12-20 — `ADR-05`)* La aplicación MUST usar los **6 roles base** y catálogo de permisos por acción definidos en `CL02.01.01_USUARIOS_ROLES.md` (`A-01`/`A-02`); sigue sin introducirse un rol técnico llamado `Ventas`.
- **FR-017**: La aplicación MUST rechazar pagos nuevos para pedidos `Cancelado` y MUST permitir devoluciones separadas de pagos existentes.

### Key Entities

- **Pedido**: trabajo de un solo diseño derivado de una cotización aceptada; conserva cantidad, estado, snapshot e historial.
- **Pago**: movimiento recibido, asociado a un único pedido, con fecha, importe, método y nota opcional.
- **Devolución**: movimiento monetario separado que reduce los pagos netos sin alterar los pagos originales.
- **Entrega**: movimiento con fecha y cantidad de piezas entregadas para el diseño único del pedido.
- **Ajuste de entrega**: movimiento que referencia una entrega anterior y reduce las piezas entregadas netas.
- **Ventas**: departamento físico que utiliza cotizaciones, registra pagos recibidos, consulta pedidos listos y coordina entregas; no es una entidad de software.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: El 100% de los pagos registrados para pedidos conserva una referencia a exactamente un pedido y los cuatro datos obligatorios del movimiento.
- **SC-002**: En todos los casos de prueba, el saldo mostrado coincide con el total vigente menos los pagos netos, o muestra cero deuda y el importe pendiente de devolución para un pedido cancelado.
- **SC-003**: El 100% de los pedidos `Listo para entregar` aparece en la consulta disponible para Ventas, y los pedidos en otros estados no se presentan como listos.
- **SC-004**: Ninguna entrega registrada supera las piezas netas pendientes; el estado `Entregado` coincide con la finalización de la cantidad pedida neta.
- **SC-005**: Los pagos, devoluciones, entregas y ajustes anteriores permanecen consultables después de registrar un movimiento nuevo.

## Assumptions

- El personal de Ventas inicia sesión con una cuenta bajo los roles existentes; no se crea un rol nuevo para el departamento.
- Un pago se registra una vez que el negocio confirma que fue recibido. La gestión de transferencias pendientes de confirmación no se define aquí.
- Producción informa a Ventas cuando el pedido termina; el canal no está definido y la consulta de estado en la aplicación sirve de apoyo mientras tanto.
- Una venta directa sin pedido, un registro financiero integral separado y funciones de contabilidad requieren especificaciones y decisiones posteriores.
- Las reglas existentes de pedidos y cotizaciones continúan siendo normativas; esta especificación las referencia y las complementa para el uso de Ventas.

## Source Traceability

- [CL01.01.01 — Concepto y propósito](../../docs/architecture/diagnostico/CL01.01.01_CONCEPTO_Y_PROPOSITO.md)
- [CL01.02.01 — Elementos, responsabilidades y relaciones](../../docs/architecture/diagnostico/CL01.02.01_ELEMENTOS_RESPONSABILIDADES_Y_RELACIONES.md)
- [CL01.02.02 — Estructura, runtime y vistas](../../docs/architecture/diagnostico/CL01.02.02_ESTRUCTURA_RUNTIME_Y_VISTAS.md)
- [Spec de pedidos](../pedidos/spec.md), requisitos O-06–O-10 y P-01–P-05
- [Spec del cotizador](../cotizador/spec.md)
