# Evaluación comparativa de capacidades de negocio

**Proyecto:** sistema de gestión integral del negocio de bordados  
**Propósito:** evaluar capacidades identificadas frente a sistemas ERP de referencia (SAP S/4HANA, Oracle Fusion Cloud, Microsoft Dynamics 365, Odoo) para decidir qué aporta **Control, Eficiencia y Rentabilidad** sin copiar complejidad innecesaria.  
**Alcance:** evaluación de alcance funcional y de negocio. No aprueba diseño técnico, tecnologías ni cambios de código.

## Criterios y etiquetas

- **Documentado:** aparece explícitamente en la documentación vigente del proyecto.
- **Capacidad externa:** documentada en sistemas ERP de referencia.
- **Brecha documental:** no aparece explícitamente en la documentación del proyecto (no demuestra ausencia en código).
- **Candidata:** pendiente de evaluación por el usuario.
- **Confirmada por el usuario:** el usuario respondió explícitamente **Me sirve**.
- **Descartada por el usuario:** el usuario respondió explícitamente **No me sirve**.
- **Pendiente:** detalle operativo por precisar cuando corresponda.

---

## 1. Almacén (Gestión de Inventario)

**Base documentada en el proyecto:** [CL01.02.01 §6.1.14](../curriculum/Classes/M01/Aplicacion/CL01.02.01_ELEMENTOS_RESPONSABILIDADES_Y_RELACIONES.md#L783-L855) y [CL01.02.02 §4.10](../curriculum/Classes/M01/Aplicacion/CL01.02.02_ESTRUCTURA_RUNTIME_Y_VISTAS.md#L215-L246) (entradas físicas, salidas, disponibilidad, reservas vs. asignaciones, devoluciones con revisión física previa y flujo reactivo de falta de material entre Producción, Almacén y Compras).

**Fuentes externas consultadas:** SAP Help Portal (*MM-IM Physical Inventory, Reservations & Goods Movements*), Oracle Help Center (*Fusion Cloud Inventory — Min-Max Planning, Cycle Counting, Subinventories, Lot Control*), Microsoft Learn (*Dynamics 365 SCM — Counting Journals, Inventory Reservations, Replenishment*), Odoo Documentation (*Inventory — Reordering Rules, Locations, Physical Inventory, Lots/Serials*).

| # | Capacidad candidata | Clasificación previa | Decisión del usuario | Notas y pendientes |
|---|---|---|---|---|
| 1 | **Notificación preventiva por stock mínimo** | Capacidad externa / Brecha documental | **Confirmada por el usuario** | Opcional por material/artículo, basada en stock disponible. Se **descarta** generar compras automáticas. **Pendiente:** definir destinatario de la alerta y si sugiere cantidad máxima. |
| 2 | **Conteo físico, conteo cíclico y ajustes con motivo** | Capacidad externa / Brecha documental parcial | **Confirmada por el usuario** | Conteo ligero (por grupo o bajo demanda) con motivo obligatorio (merma, daño, diferencia). **Pendiente:** catálogo de motivos, frecuencia y rol que aprueba ajustes. |
| 3 | **Ubicaciones internas y transferencias entre bodegas** | Capacidad externa / Brecha documental | **Descartada por el usuario** | Se descartan múltiples bodegas y movimientos formales de transferencia interna (compatible con conservar una referencia informativa simple de ubicación si se requiere en `CL01.04.01`). |
| 4 | **Trazabilidad por lote / número de serie** | Capacidad externa / Brecha documental | **Descartada por el usuario** | Alta fricción operativa para un taller estándar. |
| 5 | **Inspección de calidad formal en recepción de compras** | Capacidad externa / Brecha documental | **Descartada por el usuario** | Se mantiene únicamente la revisión física externa ya acordada para devoluciones. |
| 6 | **Reserva sobre compras en tránsito** | Capacidad externa / Brecha documental | **Descartada por el usuario** | Se mantiene el flujo simple de entrada física y aviso posterior a Producción. |
| 7 | **Reportes de rotación, antigüedad y valor del inventario** | Capacidad externa / Brecha documental | **Confirmada por el usuario** | Reporte de consulta para detectar inventario estancado y valor inmovilizado sin agregar captura diaria. |

---

## 2. Finanzas y apoyo de Ventas

**Base documentada en el proyecto:** [specs/001-finanzas-ventas/spec.md](../../../specs/001-finanzas-ventas/spec.md) y [CL01.02.02 §4.8](../curriculum/Classes/M01/Aplicacion/CL01.02.02_ESTRUCTURA_RUNTIME_Y_VISTAS.md) (registro de pagos individuales por pedido, devoluciones como movimiento separado, cálculo de saldo por pedido, rechazo de pagos nuevos en pedidos `Cancelado`, consulta de pedidos `Listo para entregar` y registro de entregas parciales/completas).

**Fuentes externas consultadas:** SAP Help Portal (*S/4HANA Accounts Receivable FI-AR — Payment Clearing, Credit & Dunning*), Odoo Documentation (*Accounting & Invoicing — Customer Payments, Down Payments, Credit Limits, Follow-up Reports*).

| # | Capacidad candidata | Clasificación previa | Decisión del usuario | Notas y pendientes |
|---|---|---|---|---|
| 1 | **Estado "Pendiente de confirmar" para transferencias** | Capacidad externa / Brecha documental en `001-finanzas-ventas` | **Confirmada por el usuario** | Evita descontar saldo antes de validar depósito en banco. **Pendiente:** definir quién confirma transferencias y si afecta inicio de producción. |
| 2 | **Regla/aviso de anticipo para producir o liquidación para entregar (con excepción)** | Capacidad externa / Brecha documental en `001-finanzas-ventas` | **Confirmada por el usuario** | Protege flujo de efectivo permitiendo excepción autorizada. **Pendiente:** definir % mínimo de anticipo y rol con permiso de excepción. |
| 3 | **Reporte interno consolidado de saldos y cobranza por cliente** | Capacidad externa / Brecha documental | **Confirmada por el usuario** | Visibilidad de adeudos vencidos por cliente sin automatizar envíos de cobro ni límites de crédito rígidos. |
| 4 | **Recibo o comprobante imprimible/PDF de abonos y devoluciones** | Capacidad externa / Brecha documental | **Confirmada por el usuario** | Comprobante para el cliente por cada abono, devolución o entrega. |
| 5 | **Corte o resumen diario de caja por método de pago** | Capacidad externa / Brecha documental | **Confirmada por el usuario** | Cuadre diario de cobros menos devoluciones por método (`efectivo`, `transferencia`, `tarjeta`, `otro`), facilitando la revisión de cobros registrados por Ventas que realiza Finanzas/Contabilidad (`CL01.04.01 §3.3`). |

---

## 3. Diseño y Ponchado de bordados

**Base documentada en el proyecto:** [CL01.02.01 §6.1.6](../curriculum/Classes/M01/Aplicacion/CL01.02.01_ELEMENTOS_RESPONSABILIDADES_Y_RELACIONES.md#L448-L476) y [CL01.02.02 §4.2](../curriculum/Classes/M01/Aplicacion/CL01.02.02_ESTRUCTURA_RUNTIME_Y_VISTAS.md) (catálogo de diseños con parámetros técnicos para cotizar, conservación de diseño base y variantes derivadas, resguardo de archivos de ponchado y solicitud de digitalización desde Ventas con aviso al quedar disponible).

**Fuentes externas consultadas:** Odoo Documentation (*PLM — Engineering Change Orders, Worksheets, Document Control, Shop Floor Feedback*), Microsoft Learn (*Dynamics 365 SCM — Engineering Change Management, Readiness Checks, Product Versions & Approvals*).

| # | Capacidad candidata | Clasificación previa | Decisión del usuario | Notas y pendientes |
|---|---|---|---|---|
| 1 | **Hoja técnica de bordado ("receta de máquina")** | Capacidad externa / Brecha documental | **Confirmada por el usuario** | Secuencia de códigos de hilo por aguja, tipo de pellón, bastidor sugerido y posición exacta en la prenda para estandarizar repeticiones. |
| 2 | **Aprobación opcional de muestra física ("bordado de prueba")** | Capacidad externa / Brecha documental | **Confirmada por el usuario** | Registro opcional de visto bueno del cliente (foto o muestra bordada) antes de iniciar corridas de producción. |
| 3 | **Separación entre archivo editable maestro (`.emb`) y archivo de máquina (`.dst`)** | Capacidad externa / Brecha documental | **Confirmada por el usuario** | Producción accede solo al archivo operativo de máquina; el fuente editable queda resguardado para el área unificada de Diseño y Ponchado / Dirección (`CL01.04.01 §3.1`). |
| 4 | **Reporte de falla/ajuste de ponchado desde Producción hacia Diseño** | Capacidad externa / Brecha documental | **Confirmada por el usuario** | Permite a Producción solicitar corrección de un diseño que rompe hilo o frunce tela, generando nueva versión trazable. |
| 5 | **Comité formal de Órdenes de Cambio de Ingeniería (ECO multinivel)** | Capacidad externa / Brecha documental | **Descartada por el usuario** | Burocracia innecesaria para el taller; basta conservar versiones/variantes y solicitudes simples de ajuste. |

---

## 4. Producción y Maquinaria (Taller)

**Base documentada en el proyecto:** [CL01.02.01 §6.1.10](../curriculum/Classes/M01/Aplicacion/CL01.02.01_ELEMENTOS_RESPONSABILIDADES_Y_RELACIONES.md#L575-L635) y [specs/pedidos/spec.md](../../../specs/pedidos/spec.md) (revisión de viabilidad operativa del archivo, asignación manual de operadores y máquinas a cada pedido por un encargado, registro de inicio/pausas >30 min/fin por pedido completo y estados operativos vigentes).

**Fuentes externas consultadas:** Odoo Documentation (*Manufacturing & Maintenance — Work Centers, Visual Scheduling, Scrap Orders, Variance Analysis, Preventive Maintenance*), SAP Help Portal (*S/4HANA PP-SFC & PM — Capacity Planning, Scrap & Rework, Plant Maintenance Integration*).

| # | Capacidad candidata | Clasificación previa | Decisión del usuario | Notas y pendientes |
|---|---|---|---|---|
| 1 | **Cola visual de trabajo y carga estimada por bordadora** | Capacidad externa / Brecha documental | **Confirmada por el usuario** | Ordena prioridades por máquina, suma horas estimadas en cola y ayuda a dar fechas realistas a Ventas. |
| 2 | **Registro de prendas dañadas / merma en máquina ("Scrap / Reproceso")** | Capacidad externa / Brecha documental | **Confirmada por el usuario** | Registra piezas dañadas ligadas al pedido para medir pérdida real y gestionar reposición con Almacén. |
| 3 | **Bitácora de fallas y recordatorios de mantenimiento de bordadoras** | Capacidad externa / Brecha documental | **Confirmada por el usuario** | Registra estado operativo/en reparación de máquinas y alertas preventivas para evitar asignar trabajo a equipos detenidos. |
| 4 | **Reporte comparativo de tiempo estimado (cotizado) vs. tiempo real** | Capacidad externa / Pendiente en `§6.1.10` | **Confirmada por el usuario** | Aprovecha los datos ya capturados para detectar diseños o prendas cuyo tiempo real excede lo cotizado. |
| 5 | **Planificador algorítmico automático (APS) y medición de micro-paros (OEE)** | Capacidad externa / Brecha documental | **Descartada por el usuario** | Evita fricción operativa al operador y rigidez excesiva en la programación diaria. |

---

## 5. Compras y Proveedores

**Base documentada en el proyecto:** [CL01.02.01 §6.1.15 y §6.1.16](../curriculum/Classes/M01/Aplicacion/CL01.02.01_ELEMENTOS_RESPONSABILIDADES_Y_RELACIONES.md#L857-L933) y [specs/cotizador/spec.md](../../../specs/cotizador/spec.md) (registro de adquisiciones, seguimiento de cantidades recibidas y pendientes a partir de confirmación física de Almacén, cierre parcial con registro de responsable, directorio de contacto de proveedores y costos de materiales en `configuracion_app`).

**Fuentes externas consultadas:** Odoo Documentation (*Purchase — Vendor Pricelists, Landed Costs, 3-Way Matching, Purchase Agreements*), SAP Help Portal (*S/4HANA MM-PUR — Purchase Requisitions, Info Records / Price History, Logistics Invoice Verification*), Oracle Cloud (*Payables Matching & Landed Cost*), Microsoft Learn (*Dynamics 365 Trade Agreements & Landed Cost*).

| # | Capacidad candidata | Clasificación previa | Decisión del usuario | Notas y pendientes |
|---|---|---|---|---|
| 1 | **Aviso de variación de costo hacia el Cotizador cuando sube un insumo** | Capacidad externa / Pendiente en `§6.1.15` | **Confirmada por el usuario** | Alerta opcional al registrar compra más cara sin alterar cotizaciones emitidas. **Pendiente:** rol que autoriza actualizar el costo base. |
| 2 | **Historial de precios y tiempo de entrega habitual por proveedor e insumo** | Capacidad externa / Brecha documental | **Confirmada por el usuario** | Relaciona qué insumos vende cada proveedor, último precio pagado y días habituales de entrega. |
| 3 | **Prorrateo simple de fletes/paquetería en el costo de compra (*Landed Costs*)** | Capacidad externa / Pendiente en `§6.1.15` | **Confirmada por el usuario** | Reparte el envío entre las piezas compradas para reflejar su costo unitario real. **Pendiente:** criterio de prorrateo (por pieza o por importe). |
| 4 | **Verificación cruzada antes de pagar a proveedor (*3-Way Match* simple)** | Capacidad externa / Brecha documental | **Confirmada por el usuario** | Compara pedido vs. recibido en Almacén vs. cobrado antes de pagar. **Pendiente:** manejo de compras con prepago obligatorio. |
| 5 | **Licitaciones formales, contratos marco anuales y cadenas multinivel de firmas** | Capacidad externa / Brecha documental | **Descartada por el usuario** | Burocracia corporativa innecesaria que frenaría el abasto diario del taller. |

---

## 6. Clientes/CRM (Seguimiento Comercial y Recompra)

**Base documentada en el proyecto:** [CL01.02.01 §6.1.9](../curriculum/Classes/M01/Aplicacion/CL01.02.01_ELEMENTOS_RESPONSABILIDADES_Y_RELACIONES.md#L543-L573), [CL01.02.02 §4.9](../curriculum/Classes/M01/Aplicacion/CL01.02.02_ESTRUCTURA_RUNTIME_Y_VISTAS.md), [specs/pedidos/spec.md](../../../specs/pedidos/spec.md) y [views/pages/clients.py](../../../views/pages/clients.py) (datos básicos de identificación y contacto; el historial comercial se consulta transversalmente sin mezclar la propiedad en Clientes; copia/reemplazo de cotizaciones y seguimiento por vencimiento).

**Fuentes externas consultadas:** Odoo Documentation (*CRM & Sales — Customer 360 View, Quotation Follow-ups, Duplicate / Repeat Orders, Multi-contact*), SAP Help Portal (*Sales & Business Partner Master Data*), Microsoft Learn (*Dynamics 365 Customer Summary & Open Quotes*).

| # | Capacidad candidata | Clasificación previa | Decisión del usuario | Notas y pendientes |
|---|---|---|---|---|
| 1 | **Múltiples contactos, sucursales y datos fiscales opcionales para empresas/escuelas** | Capacidad externa / Pendiente en `§6.1.9` | **Confirmada por el usuario** | Distingue quién pide, quién recibe y quién paga/factura en empresas sin duplicar clientes. **Pendiente:** campos obligatorios vs. opcionales y política de retención/privacidad. |
| 2 | **Vista 360° de consulta del cliente (diseños ya bordados, cotizaciones, pedidos y saldo)** | Capacidad externa / Brecha documental | **Confirmada por el usuario** | Consulta transversal en una sola vista respetando la propiedad de datos de cada elemento (`§6.1.9`). |
| 3 | **Recompra rápida (*Repetir cotización/pedido anterior* recalculando a costos vigentes)** | Capacidad externa / Brecha documental parcial | **Confirmada por el usuario** | Reutiliza diseños de clientes recurrentes recalculando con tarifas actuales del taller. |
| 4 | **Bandeja de seguimiento a cotizaciones enviadas y próximas a vencer** | Capacidad externa / Brecha documental parcial | **Confirmada por el usuario** | Lista filtrada para seguimiento comercial oportuno sin envíos automáticos al cliente. **Pendiente:** días de anticipación antes del vencimiento. |
| 5 | **CRM corporativo completo (embudo previo a cotizar, campañas masivas, *lead scoring* y suscripciones)** | Capacidad externa / Brecha documental | **Descartada por el usuario** | El flujo comercial real del taller inicia en la cotización; un CRM corporativo previo añade fricción innecesaria. |

---

## 7. Síntesis arquitectónica del Grupo Operativo (insumo para `CL01.03.01` y `arc42`)

Para conectar esta evaluación con **CL01.03.01 (Arquitectura, diseño e implementación)** y evitar convertir cada capacidad en un módulo aislado, las capacidades aceptadas/recomendadas se clasifican según su **radio de impacto**:

1. **Decisiones con impacto entre áreas (relevancia arquitectónica — apartados arc42 `3`, `5`, `6`, `8` y `9`):**
   - **Almacén ↔ Compras ↔ Cotizador:** notificación preventiva por stock mínimo, verificación cruzada de recepción física antes de pagar y aviso de variación de costo de compra hacia los costos base del Cotizador.
   - **Diseño ↔ Producción ↔ Almacén:** separación de permisos entre archivo editable (`.emb`) y archivo de máquina (`.dst`), solicitud de ajuste de ponchado desde piso y registro de merma/prendas dañadas ligado al pedido y al inventario.
   - **Ventas/Finanzas ↔ Producción:** regla de anticipo/confirmación de transferencia para producir o liquidación para entregar (con permiso transversal de excepción).
   - **Vista 360° y reportes transversales:** reportes de rotación/valor de inventario, cobranza consolidada por cliente, corte diario de caja y comparativo de tiempo cotizado vs. tiempo real (confirman la necesidad de definir la capacidad transversal de **Historial y reportes** y **Roles/permisos** en arc42 `8`).

2. **Decisiones locales de dominio/diseño interno (bajo acoplamiento externo):**
   - Hoja técnica ("receta de máquina") dentro de `Diseños`.
   - Cola visual por bordadora y bitácora de mantenimiento dentro de `Producción`.
   - Recibos PDF de abono/entrega y bandeja de cotizaciones por vencer en el flujo comercial.
   - Múltiples contactos por empresa dentro de `Clientes`.



