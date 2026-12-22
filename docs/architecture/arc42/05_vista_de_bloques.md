# 5. Vista de bloques de construcción

**Estado del apartado:** Actualizado y trazado a las **13 fichas validadas de `CL02.01.01`** (2026-12-20). Presenta por separado **5.1 la estructura técnica observada en el sistema actual** y **5.2 la descomposición conceptual de dominio del sistema objetivo** (la traducción a componentes técnicos de software queda reservada para `CL02.05.01/02`).

## 5.1 Nivel 1 — Sistema actual implementado (`Confirmado` por inspección estática)

En el repositorio actual (`acuscorp/embroidery-price-estimator`), la aplicación implementada se organiza en paquetes locales dentro de un mismo proceso:

| Paquete / área en código | Responsabilidad observada | Estado |
|---|---|---|
| `cotizador_bordados.py` y `views/` | Punto de entrada Streamlit y páginas de interfaz (`quote`, `configuration`, `clients`, `designs`, `history`). Concentra interacción de usuario y parte de la orquestación de pantallas. | Implementado para el alcance del Cotizador |
| `services/` | Reglas de negocio y cálculos de costos directos/indirectos, márgenes, consumos de materiales y catálogo de diseños. | Implementado para cotización y diseños |
| `repositories/` | Acceso a datos y persistencia SQLite (`configuration`, `client`, `design`, `design_image`, `quote`). | Implementado para entidades del Cotizador |
| `models/` | Contratos y estructuras de dominio (incluye modelos iniciales como `Order`, `Payment`, `User`, cuya sola presencia no implica flujos completos). | Implementado / Parcial |
| `exports/` | Generación de documentos exportables (PDF y CSV) de cotizaciones. | Implementado |
| `tests/` | Pruebas automatizadas sobre reglas y repositorios existentes. | Implementado |

## 5.2 Vista conceptual de responsabilidades — Sistema objetivo (`Acordado` a nivel de dominio)

> **Advertencia arquitectónica (`ARC42_TRACEABILITY.md §4.2`):** las siguientes agrupaciones representan **responsabilidades conceptuales del negocio**, no microservicios, módulos ni paquetes técnicos aprobados. Asimismo, conforme a `specs/pedidos/spec.md`, **no se requiere una entidad técnica `Orden`** (el trabajo aceptado se gestiona mediante `Pedidos` vinculados a `Cotizaciones`), y **Ventas** es un departamento físico/actor, no una entidad de software.

```mermaid
flowchart TB
    subgraph Comercial["Ámbito Comercial y Diseño"]
        CLI["Clientes ( y contactos empresariales )"]
        DIS["Catálogo de Diseños ( recetas, variantes, .emb / .dst )"]
        MAT["Catálogo de Materiales y Parámetros de Costos"]
        COT["Cotizador y Administración de Cotizaciones"]
    end

    subgraph Operativo["Ámbito Operativo y Abasto"]
        PED["Pedidos ( ciclo de vida, entregas y ajustes )"]
        PROD["Producción y Maquinaria ( cola, tiempos reales, mermas, mantenimiento )"]
        ALM["Almacén ( existencias, reservas/asignaciones, conteos, alertas mínimas )"]
        COMP["Compras y Proveedores ( adquisiciones, fletes, 3-Way Match )"]
    end

    subgraph FinancieroAdmin["Ámbito Financiero y Administrativo"]
        PAG["Finanzas de Pedidos ( cobros, transferencias por confirmar, devoluciones, corte de caja )"]
        CONT["Contabilidad Operativa ( gastos reales, cuentas por pagar, vínculo CFDI, utilidad real )"]
        RRHH["Personal y Asistencia Ligera ( expediente separado de usuario, turnos/ausencias )"]
    end

    subgraph Transversal["Capacidades Transversales (ver sección 8)"]
        AUTH["Usuarios, Roles y Permisos Granulares"]
        HIST["Historial, Auditoría Inmutable y Reportes / Tablero Directivo"]
    end

    CLI --> COT
    DIS --> COT
    MAT --> COT
    COT -->|"Aceptación habilita creación manual"| PED
    DIS -->|"Archivo .dst y receta"| PROD
    PED <--> PROD
    PED <--> ALM
    PROD <-->|"Disponibilidad / incidencias"| ALM
    COMP <-->|"Recepción física / precios"| ALM
    COMP -.->|"Actualización automática costo base"| MAT
    PED <--> PAG
    PAG --> CONT
    COMP --> CONT
    RRHH --> CONT
```

### Resumen de responsabilidades y límites por bloque conceptual objetivo

| Bloque conceptual | Ficha `CL02.01.01` | Qué administra (propiedad) | Qué NO hace (límite explícito) |
|---|---|---|---|
| **Clientes** | `CL02.01.01_CLIENTES.md` | Identificación, contactos/sucursales por empresa o escuela, RFC opcional para todos y archivado sin borrado con historial. | No es dueño de cotizaciones, pedidos, diseños ni saldos (la Vista 360° solo los consulta). |
| **Catálogo de Diseños** | `CL02.01.01_DISENO_Y_PONCHADO.md` | Diseño y Ponchado unificado: especificaciones técnicas, variantes, hoja técnica, muestras aprobadas y resguardo `.emb` vs. `.dst`. | No calcula precios ni edita ponchados por sí mismo (se elaboran fuera y se registran). |
| **Materiales y Costos** | `CL02.01.01_CONFIGURACION_COSTOS.md` | Presentaciones, unidades, merma, precios de referencia, gastos indirectos, metas y plantillas (solo `Administrador` edita). | No controla existencias físicas ni artículos de venta directa de mostrador. |
| **Cotizador y Cotizaciones** | `CL02.01.01_NECESIDADES_Y_REQUISITOS.md` | Modalidades `Rápida`/`Detallada`, `preliminar`/`definitiva`, snapshots, vigencia (15 d), imágenes (5 MB/3) y aceptación. | No genera pedidos automáticamente ni muestra costos internos en PDF al cliente. |
| **Pedidos** | `CL02.01.01_PEDIDOS.md` | Trabajo individual por diseño/cantidad (sin entidad `Orden`), estados oficiales, advertencia anticipo 50 % (excepción `Jefe de producción`) y cancelación en `Pendiente` (solo `Administrador`). | No almacena pausas internas de máquina ni existencias de almacén. |
| **Producción y Maquinaria** | `CL02.01.01_PRODUCCION_Y_MAQUINARIA.md` | Viabilidad del diseño, cola priorizada, multi-operador/máquina, tiempos activos reales, merma y estados de bordadora (`Fuera de servicio` bloquea/advierte). | No modifica archivos de ponchado ni declara entregado un pedido al cliente. |
| **Almacén** | `CL02.01.01_ALMACEN.md` | Entradas físicas, salidas al iniciar producción, control por color/cono, custodia de maquila, consumibles generales/refacciones, conteos con motivo y alertas mínimas. | No gestiona compras, proveedores ni venta directa de mostrador. |
| **Compras y Proveedores** | `CL02.01.01_COMPRAS.md` | Proveedores, historial de precios/tiempos, prorrateo de fletes (importe o unidad), **actualización automática del costo base** al Cotizador, prepagos y *3-Way Match*. | No suma inventario sin confirmación física de Almacén ni altera cotizaciones emitidas. |
| **Ventas y Finanzas de Pedidos** | `CL02.01.01_VENTAS.md` | Cobros por pedido, transferencias `Pendiente de confirmar` (solo `Administrador`), **bloqueo estricto de entrega** sin 100 % pagado confirmado, reembolsos (solo `Administrador`), recibos PDF y corte diario. | No es entidad `Venta` ni rol `Ventas`; no distribuye pagos entre varios pedidos ni envía avisos externos. |
| **Contabilidad Operativa** | `CL02.01.01_CONTABILIDAD.md` | Gastos reales vs. Cotizador (solo alerta), cuentas por pagar a proveedores, vínculo manual de CFDI (`Pendiente`/`Emitido`/`Cancelado`) y utilidad real vs. cotizada. | No calcula impuestos fiscales por periodo ni timbra CFDI (contador externo). |
| **Personal y Asistencia** | `CL02.01.01_PERSONAL_RRHH.md` | Expediente básico separado de cuenta de usuario (solo `Administrador`) y registro ligero de turnos/ausencias aprobado por `Jefe de producción` o `Administrador`. | No calcula comisiones, destajo ni nómina fiscal interna. |
| **Usuarios, Roles y Permisos** | `CL02.01.01_USUARIOS_ROLES.md` | 6 roles base (`Administrador`, `Operador`, `Jefe de producción`, `Almacén`, `Diseño y Ponchado`, `Compras`) + permisos granulares + delegación por área. | Sin registro público ni borrado físico de cuentas con auditoría. |
| **Historial y Reportes** | `CL02.01.01_HISTORIAL_REPORTES.md` | Bitácora transversal inmutable (solo operaciones críticas), tableros de Dirección (rango libre con atajos) y exportación CSV/PDF. | No modifica registros originales ni duplica la propiedad de datos de otras áreas. |

## 5.3 Dominio núcleo: identidad, estado, invariantes y composición (`CL03.01.01` / `CL03.02.01`)

> **Regla de correspondencia (`CL03.01.01`):** los conceptos siguientes pertenecen al **modelo de dominio objetivo** (`sistema objetivo especificado`). **No** implican correspondencia 1 a 1 con clases Python ni con tablas de `PostgreSQL` (`ADR-06`), ni demuestran implementación en el código actual de `Streamlit`/`SQLite`.

| Concepto de dominio | Identidad | Estados relevantes | Invariante / regla protegida (encapsulada en servicios) | Relación preferida (composición vs. herencia) |
|---|---|---|---|---|
| **Cotización** | Folio `COT-YYYYMMDD-NNNN` (con historial de versiones si pasa preliminar→definitiva). | `Borrador`, `Entregada al cliente`, `Aceptada`, `Rechazada`, `Cancelada` (`Vencida` calculada). | Una cotización cancelada/rechazada no origina pedidos; los cambios de costos base nunca alteran su *snapshot* emitido. | Guarda *snapshot* de `Cliente`, líneas y parámetros (no hereda de `Cliente`). |
| **Pedido** | Folio/ID propio (dos pedidos con igual diseño, cantidad y estado son **distintos**). | `Pendiente`, `En producción`, `Listo para entregar`, `Entregado`, `Cancelado`. | **No** puede pasar a `Entregado` si el pago confirmado es `< 100 %` (`RF-VTA-06`, bloqueo estricto); inicio sin `50 %` solo con excepción motivada de `Jefe de producción`/`Administrador`. | Referencia `Cotización` y `Diseño`, y conserva *snapshot* comercial (no hereda de ellos). |
| **Pago / Devolución** | Registro individual aditivo (nunca sobrescrito). | Transferencia inicia `Pendiente de confirmar`; efectivo/tarjeta confirmados. | Transferencias pendientes tienen impacto `$0.00` hasta confirmación del `Administrador`; nunca se borran cobros previos. | Asociado al `Pedido` correspondiente. |
| **Compra** | Folio de compra / ID propio. | `Borrador`, `Solicitada`, `Parcial`, `Recibida`, `Cerrada parcial`, `Cancelada`, `Prepagada / pendiente de recibir`. | Ninguna compra suma inventario sin entrada física de `Almacén`; si variación de costo base > `±15 %`, guarda precio anterior y alerta al `Administrador` (`R-07`). | Referencia `Proveedor` y, si aplica, folio de `Pedido`/`Cotización`. |

## 5.4 Diagrama de clases conceptual del dominio núcleo (`CL03.03.01`)

> **Leyenda:** modelo **conceptual de dominio (`sistema objetivo especificado`)**. No representa clases Python ni tablas de `PostgreSQL` (`ADR-06`). Detalle y trazabilidad completa en [`CL03.03.01_DIAGRAMAS_DE_CLASES.md`](../curriculum/Classes/M03/Aplicacion/CL03.03.01_DIAGRAMAS_DE_CLASES.md).

```mermaid
classDiagram
    Cliente "1" -- "0..*" Cotizacion : solicita
    Cotizacion "1" *-- "1..*" RenglonCotizacion : contiene
    RenglonCotizacion "0..*" -- "1" Diseno : cotiza
    Cotizacion "1" -- "0..*" Pedido : origina (solo Aceptada)
    Pedido "0..*" -- "1" Diseno : produce
    Pedido "1" *-- "0..*" Pago : registra (aditivo)
```

> **Diagramas complementarios (Operación/Abasto y Seguridad/RRHH/Control):** disponibles en [`CL03.03.01_DIAGRAMAS_DE_CLASES.md`](../curriculum/Classes/M03/Aplicacion/CL03.03.01_DIAGRAMAS_DE_CLASES.md) (**UML #2** y **UML #3**), cubriendo las **13 áreas** del sistema objetivo.

## 5.5 Vista de componentes objetivo (`CL03.03.02`, `ADR-01`–`ADR-08`)

> **Leyenda:** `sistema objetivo especificado` (propuesta modular web; **no** implementada todavía). Detalle comparativo contra el código actual en [`CL03.03.02_DIAGRAMAS_DE_COMPONENTES.md`](../curriculum/Classes/M03/Aplicacion/CL03.03.02_DIAGRAMAS_DE_COMPONENTES.md).

```mermaid
flowchart TB
    WEB["Frontend Web Responsive (PC + móvil)"] --> API["API FastAPI + Autorización (ADR-05/07)"]
    API --> COM["Módulo Comercial (Cotizaciones / Clientes / Diseños)"]
    API --> OPE["Módulo Operativo (Pedidos / Producción / Almacén / Compras)"]
    API --> FIN["Módulo Admin (Contabilidad / RRHH / Reportes)"]
    OPE -->|"ActualizarCostoBase (R-07)"| COM
    COM & OPE & FIN --> DB[("PostgreSQL (ADR-06)")]
    COM & OPE --> BIN[("Almacenamiento Binario (ADR-03)")]
    COM & OPE & FIN -->|"RegistrarEventoAuditoria"| AUD[("Bitácora + 5 Alertas C3 (ADR-02/04)")]
```

## 5.6 Reglas de diseño para alta cohesión y bajo acoplamiento (`M04`)

Estas reglas obligan a que la implementación objetivo (`ADR-01`–`ADR-08`) mantenga módulos sanos y evite degradarse en un monolito enredado:

| Regla | Qué protege | Cómo se verifica al programar |
|---|---|---|
| **1. `Pedidos` no es un «módulo Dios»** | **Alta cohesión** | `Pedidos` solo controla su ciclo de vida (`Pendiente → Entregado`, bloqueo `< 100 %`). Cobros viven en `Pagos`, movimientos físicos en `Almacén` y tiempos/mermas en `Producción`. |
| **2. Sin escritura directa entre tablas de otros módulos** | **Bajo acoplamiento de datos** | Cada módulo modifica únicamente sus propias tablas en `PostgreSQL`; para efectos en otro módulo invoca su interfaz pública de servicio (ej. `RegistrarEventoAuditoria`). |
| **3. Flujo en una sola dirección `Compras → Cotizador` (`R-07`)** | **Sin ciclos circulares** | `Compras` empuja el nuevo `costo_base` al confirmar compra (guardando `precioAnterior` y disparando alerta `±15 %`). `Cotizador` nunca consulta `Compras` en vivo. |
| **4. Referencia genérica `(tipo_origen, folio_origen)` en `Pagos`/`Almacén`** | **Extensible a `POS` / multi-giro** | Permite que hoy operen con `Pedido` y a futuro con `TicketPOS` sin reestructurar cobros ni inventario. |
| **5. `Reportes` y `Vista 360°` solo leen** | **Responsabilidad clara (`R-REP-01`)** | No alteran registros propietarios de otros módulos; consumen vistas de consulta o exportaciones CSV/PDF. |

> **Catálogo de contratos entre módulos (`CL04.05.02`):** los 8 contratos troncales (`CalcularPrecioRenglon`, `emitir_o_reemplazar_cotizacion`, `crear_pedido`, `iniciar_produccion`, `registrar_pago / confirmar_transferencia`, `entregar_pedido`, `confirmar_compra` y `registrar_evento_auditoria`) se mantienen como fuente única en [`CL04.05.02_INTERFACES_Y_CONTRATOS.md`](../curriculum/Classes/M04/Aplicacion/CL04.05.02_INTERFACES_Y_CONTRATOS.md).

## Trazabilidad de fuentes

- [CL01.01.01_CONCEPTO_Y_PROPOSITO.md](../diagnostico/CL01.01.01_CONCEPTO_Y_PROPOSITO.md) (§3)
- [CL01.02.01_ELEMENTOS_RESPONSABILIDADES_Y_RELACIONES.md](../diagnostico/CL01.02.01_ELEMENTOS_RESPONSABILIDADES_Y_RELACIONES.md) (§6.1, §6.2, §7.2)
- [ARC42_TRACEABILITY.md](../ARC42_TRACEABILITY.md) (§4.2, §5)
- [EVALUACION_CAPACIDADES_NEGOCIO.md](../diagnostico/EVALUACION_CAPACIDADES_NEGOCIO.md) y [EVALUACION_CAPACIDADES_ADMIN.md](../diagnostico/EVALUACION_CAPACIDADES_ADMIN.md)
