# 5. Vista de bloques de construcción

**Estado del apartado:** Adaptar — presenta por separado **5.1 la estructura técnica observada en el sistema actual** y **5.2 la descomposición conceptual de dominio del sistema objetivo** (la traducción del sistema objetivo a componentes técnicos de software está `Pendiente` de decisiones arquitectónicas posteriores).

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
        MAT["Catálogo de Materiales y Artículos + Parámetros de Costos"]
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
    COMP -.->|"Aviso variación de costo"| MAT
    PED <--> PAG
    PAG --> CONT
    COMP --> CONT
    RRHH --> CONT
```

### Resumen de responsabilidades y límites por bloque conceptual objetivo

| Bloque conceptual | Qué administra (propiedad) | Qué NO hace (límite explícito) |
|---|---|---|
| **Clientes** | Identificación, contactos múltiples por empresa/escuela, domicilios y datos fiscales opcionales. | No es dueño de cotizaciones, pedidos, diseños ni saldos (la Vista 360° solo los consulta). |
| **Catálogo de Diseños** | Especificaciones técnicas, variantes derivadas, receta de máquina, muestras aprobadas y resguardo diferenciado `.emb` vs. `.dst`. | No calcula precios ni edita ponchados por sí mismo (el ponchado se elabora fuera y se registra). |
| **Materiales, Artículos y Costos** | Presentaciones, unidades, precios de referencia y tarifas directas/indirectas usadas al cotizar. | No controla existencias físicas (responsabilidad de Almacén). |
| **Cotizador y Cotizaciones** | Cálculo de propuestas, *snapshots* históricos, vigencia, seguimiento de enviadas, recompra con recálculo y registro de aceptación. | No genera pedidos automáticamente al aceptarse (`Q-04`). |
| **Pedidos** | Trabajo individual por diseño y cantidad, estados (`Pendiente`, `En producción`, `Listo para entregar`, `Entregado`, `Cancelado`) y movimientos de entrega/ajuste. | No almacena el detalle interno de pausas de máquina ni existencias de almacén. |
| **Producción y Maquinaria** | Viabilidad operativa del diseño, cola priorizada por bordadora, asignación de máquinas/operadores, tiempos activos reales, prendas dañadas y mantenimiento de equipos. | No modifica archivos de ponchado ni declara entregado un pedido al cliente. |
| **Almacén** | Entradas físicas, salidas, reservas vs. asignaciones, alertas de stock mínimo, conteos/ajustes con motivo y reincorporación autorizada de devoluciones. | No gestiona compras ni proveedores, ni realiza compras automáticas. |
| **Compras y Proveedores** | Proveedores, historial de precios/tiempos, órdenes/registros de compra, prorrateo de fletes, recepción parcial y verificación previa a pago (*3-Way Match*). | No suma inventario sin confirmación física de Almacén ni sobrescribe sin aviso los costos del Cotizador. |
| **Finanzas de Pedidos** | Pagos por pedido, estado pendiente de confirmación en transferencias, devoluciones separadas, recibos PDF, cobranza por cliente y corte diario de caja. | No distribuye automáticamente un pago entre varios pedidos (`P-05`). |
| **Contabilidad Operativa** | Gastos reales vs. estimados en Cotizador, cuentas por pagar a proveedores, vínculo interno de UUID/CFDI y utilidad real vs. cotizada. | No calcula impuestos fiscales por periodo ni timbra CFDI directamente (contador externo). |
| **Personal y Asistencia** | Expediente básico separado de cuentas de usuario y registro ligero de turnos/ausencias/horas extra exportable. | No calcula comisiones, destajo ni nómina fiscal interna. |

## Trazabilidad de fuentes

- [CL01.01.01_CONCEPTO_Y_PROPOSITO.md](../diagnostico/CL01.01.01_CONCEPTO_Y_PROPOSITO.md) (§3)
- [CL01.02.01_ELEMENTOS_RESPONSABILIDADES_Y_RELACIONES.md](../diagnostico/CL01.02.01_ELEMENTOS_RESPONSABILIDADES_Y_RELACIONES.md) (§6.1, §6.2, §7.2)
- [ARC42_TRACEABILITY.md](../ARC42_TRACEABILITY.md) (§4.2, §5)
- [EVALUACION_CAPACIDADES_NEGOCIO.md](../diagnostico/EVALUACION_CAPACIDADES_NEGOCIO.md) y [EVALUACION_CAPACIDADES_ADMIN.md](../diagnostico/EVALUACION_CAPACIDADES_ADMIN.md)
