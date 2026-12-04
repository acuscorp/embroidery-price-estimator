# 9. Decisiones arquitectónicas

**Estado del apartado:** En desarrollo — conforme a `CL01.03.01` y `CL01.05.01`, este apartado separa estrictamente **9.1 las decisiones normativas de dominio y frontera ya acordadas** frente a **9.2 las decisiones estructurales y tecnológicas pendientes para el módulo `M02`**.

## 9.1 Formato adoptado para registros de decisión (ADR)

Siguiendo la ficha oficial de `CL01.05.01`, todo ADR formal del proyecto utilizará cuatro campos obligatorios (con el estado como metadato):
1. **Título**
2. **Contexto**
3. **Decisión** (incluyendo justificación documentada)
4. **Consecuencias** (efectos y *trade-offs* explícitos, sin inventar garantías no respaldadas)

---

## 9.2 Decisiones de frontera y reglas normativas vigentes con impacto estructural (`Confirmadas` / `Acordadas`)

> **Nota metodológica (`CL01.05.01 §4`):** las siguientes decisiones fijan límites del sistema y responsabilidades funcionales que restringen implementaciones futuras, pero **todavía no eligen componentes técnicos, protocolos ni esquemas de base de datos globales**.

### ADR-DOM-01 — Representación directa de trabajos mediante `Pedido` sin entidad técnica obligatoria `Orden`
- **Estado:** Vigente (`specs/pedidos/spec.md`, reconciliado en `ARC42_TRACEABILITY.md §5`)
- **Contexto:** En las primeras sesiones conceptuales se usó `Orden` como agrupador comercial de varios `Pedidos`. Al especificar el flujo operativo surgió el riesgo de duplicar estados agregados, saldos y pantallas sin necesidad inmediata.
- **Decisión:** El trabajo derivado de una cotización aceptada se crea manualmente como uno o varios registros `Pedido` (cada uno con un único diseño, cantidad y *snapshot*), asociados directamente a la cotización de origen, sin exigir una entidad técnica intermedia `Orden`.
- **Consecuencias:** Simplifica el ciclo de estados (`Pendiente`, `En producción`, `Listo para entregar`, `Entregado`, `Cancelado`) y asocia pagos y entregas directamente al `Pedido`; como contrapartida, consultar el avance global de una cotización multi-diseño requiere agregar por consulta los pedidos derivados de esa cotización.

### ADR-DOM-02 — Movimientos financieros y de entrega aditivos por `Pedido` sin distribución automática
- **Estado:** Vigente (`specs/pedidos/spec.md` P-01–P-05, `specs/001-finanzas-ventas/spec.md`)
- **Contexto:** Un cliente puede realizar anticipos, pagos parciales, recibir devoluciones o entregas parciales, e incluso cancelar un pedido antes de producir.
- **Decisión:** Todo pago, devolución, entrega o ajuste de entrega se registra como movimiento individual inmutable ligado a un único `Pedido`, sin sobrescribir movimientos previos ni repartir automáticamente un cobro entre varios pedidos. En pedidos `Cancelado` se rechazan pagos nuevos y solo se permiten devoluciones de cobros existentes.
- **Consecuencias:** Garantiza trazabilidad financiera exacta y facilita auditoría y corte de caja; exige que en mostrador se indique explícitamente a qué pedido se aplica cada cobro cuando un cliente paga varios trabajos juntos.

### ADR-DOM-03 — Delegación externa de cálculo fiscal periódico y nómina legal al contador
- **Estado:** Acordado (`EVALUACION_CAPACIDADES_ADMIN.md` §1, §2)
- **Contexto:** El negocio necesita conocer su rentabilidad real, cuentas por pagar, asistencia y vincular CFDIs, pero el equipo de desarrollo es unipersonal con tiempo variable (`CL01.04.01`).
- **Decisión:** El sistema registrará internamente ingresos, gastos reales, cuentas por pagar, folios/UUID de CFDI e incidencias ligeras de personal (asistencia/turnos/ausencias), pero **dejará fuera de su alcance** el cálculo fiscal periódico de impuestos y el cálculo/timbrado legal de nómina (ISR, IMSS, CFDI de nómina), entregando exportaciones estructuradas al contador externo.
- **Consecuencias:** Reduce drásticamente el riesgo legal, la deuda de mantenimiento ante reformas fiscales y la complejidad del sistema; requiere mantener formatos de exportación claros y registrar manualmente la referencia UUID cuando aplique.

### ADR-DOM-04 — Alertas preventivas y avisos entre áreas con confirmación humana (sin compras ni órdenes automáticas)
- **Estado:** Acordado (`EVALUACION_CAPACIDADES_NEGOCIO.md` §1, §5; `specs/pedidos/spec.md` Q-04)
- **Contexto:** Los ERPs grandes suelen disparar órdenes de compra o producción automáticamente ante reglas de stock o aceptación comercial, lo cual genera errores costosos cuando existen ajustes físicos o excepciones en taller.
- **Decisión:** El sistema generará notificaciones/avisos preventivos (bajo stock mínimo, variación de precio de compra respecto al Cotizador, cotizaciones próximas a vencer), pero la creación de pedidos, compras a proveedores y actualización de tarifas del Cotizador requerirá siempre acción humana autorizada.
- **Consecuencias:** Evita compras equivocadas y protege márgenes con bajo acoplamiento operativo entre áreas; depende de que los responsables atiendan oportunamente las bandejas/avisos del sistema.

---

## 9.3 Decisiones estructurales y técnicas pendientes (para módulo `M02` y siguientes)

Siguiendo las siete categorías de `CL01.05.01`, permanecen **Pendientes** de formulación, comparación de alternativas y selección:

1. **Asignación técnica de responsabilidades:** cómo modularizar el código objetivo para cubrir las nuevas áreas sin concentrar lógica en las vistas (`views/`).
2. **Modelo de coordinación:** mecanismo concreto para avisos internos entre áreas (por ejemplo, de Producción a Ventas o de Almacén a Compras: consulta en base compartida, bandeja interna de eventos o notificaciones).
3. **Modelo de datos y almacenamiento de archivos:** evolución o sustitución de SQLite ante acceso multiusuario concurrente y estrategia de almacenamiento/respaldo para archivos `.emb`, `.dst` y PDFs.
4. **Gestión de recursos y concurrencia:** mecanismo técnico para materializar la preferencia de integridad sobre edición simultánea (transacciones, bloqueos optimistas/pesimistas).
5. **Mapeo a despliegue y selección tecnológica:** arquitectura de aplicación (evolución de Streamlit vs. backend/frontend desacoplado) y entorno de ejecución en el taller o nube.

## Trazabilidad de fuentes

- [CL01.03.01_ARQUITECTURA_DISENO_E_IMPLEMENTACION.md](../diagnostico/CL01.03.01_ARQUITECTURA_DISENO_E_IMPLEMENTACION.md)
- [CL01.05.01_DECISIONES_ARQUITECTONICAS.md](../diagnostico/CL01.05.01_DECISIONES_ARQUITECTONICAS.md)
- [ARC42_TRACEABILITY.md](../ARC42_TRACEABILITY.md) (§5)
- [EVALUACION_CAPACIDADES_NEGOCIO.md](../diagnostico/EVALUACION_CAPACIDADES_NEGOCIO.md) y [EVALUACION_CAPACIDADES_ADMIN.md](../diagnostico/EVALUACION_CAPACIDADES_ADMIN.md)
