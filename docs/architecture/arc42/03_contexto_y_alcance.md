# 3. Contexto y alcance

**Estado del apartado:** Base disponible (`Confirmado` a nivel de contexto de negocio; interfaces técnicas externas `Pendientes`).

## 3.1 Contexto de negocio

El sistema objetivo actúa como plataforma central de información para las áreas internas del taller de bordados, mientras que los participantes externos interactúan de forma mediada a través del personal del negocio en el alcance actual (`CL01.04.01 §3`).

```mermaid
flowchart LR
    subgraph Externos["Participantes externos (sin acceso directo actual)"]
        CLI["Clientes"]
        PROV["Proveedores"]
        CONT["Contador externo / PAC"]
    end

    subgraph Internos["Usuarios internos del taller"]
        VEN["Ventas"]
        DIS["Diseño y Ponchado (área unificada)"]
        PROD["Producción y Operadores"]
        ALM["Almacén"]
        COMP["Compras"]
        FIN["Finanzas, Contabilidad y Administración"]
        DIR["Titular / Dirección"]
    end

    SYS["Sistema Integral de Gestión del Negocio de Bordados"]

    CLI <-->|"Propuestas, muestras, pagos y entregas"| VEN
    PROV <-->|"Cotizaciones de insumos, entregas y cobros"| COMP
    PROV -->|"Entrega física de materiales/artículos"| ALM
    FIN <-->|"Exportación pre-nómina, gastos, CFDI/UUID"| CONT

    VEN <--> SYS
    DIS <--> SYS
    PROD <--> SYS
    ALM <--> SYS
    COMP <--> SYS
    FIN <--> SYS
    DIR <--> SYS
```

*Nota: el diagrama representa relaciones de negocio e intercambios de información, no protocolos de red, APIs ni despliegues.*

## 3.2 Participantes e intercambios en la frontera del sistema

### Usuarios internos directos (`Confirmado` como sistema objetivo)

| Participante interno | Qué aporta al sistema (entradas) | Qué obtiene del sistema (salidas) |
|---|---|---|
| **Ventas** | Alta de clientes/contactos, solicitudes de digitalización, cotizaciones, registro de aceptación, creación manual de pedidos, cobros recibidos (efectivo/transferencia/tarjeta) y entregas. | Precios calculados, PDF de cotización/recibos, bandeja de cotizaciones por vencer, vista 360° del cliente, pedidos `Listo para entregar` y corte de caja. |
| **Diseño y Ponchado** *(una sola área)* | Parámetros técnicos, recetas de máquina, archivos editables (`.emb`) y de máquina (`.dst`), registro de muestras aprobadas y correcciones de ponchado. | Solicitudes pendientes de digitalización o ajuste desde Ventas y Producción, historial de versiones y variantes. |
| **Producción / Operadores** | Asignación de máquinas/operadores, aceptación operativa de ponchados, inicio/pausas/fin de pedidos, prendas dañadas (merma), incidencias de falta de material y bitácora de mantenimiento. | Cola priorizada por bordadora, receta técnica y archivo `.dst` (sin acceso al `.emb`), estado de disponibilidad de materiales y comparativo de tiempos. |
| **Almacén** | Entradas físicas de compras, reservas/asignaciones, salidas de consumibles/artículos, conteos físicos/ajustes con motivo y reincorporación autorizada de devoluciones. | Existencias libres vs. comprometidas, notificaciones preventivas por stock mínimo y reportes de rotación/valor de inventario. |
| **Compras** | Registro de compras, precios efectivos, fletes prorrateables, cierres parciales y proveedores. | Solicitudes de abasto, confirmación física de recepción desde Almacén, verificación cruzada (*3-Way Match*) e historial de precios/tiempos por proveedor. |
| **Finanzas, Contabilidad y Administración** | Confirmación de transferencias, gastos fijos reales, cuentas por pagar, vínculo de UUID/CFDI, expediente de personal, aprobación de asistencias/turnos y gestión de permisos. | Revisión de cobros en efectivo registrados por Ventas, estado de resultados real vs. cotizado y exportaciones estructuradas. |
| **Dirección** | Autorizaciones de excepción y consulta estratégica. | Tablero ejecutivo (ventas, cobranza, ocupación de capacidad instalada, margen real vs. cotizado) y bitácora inmutable de auditoría. |

### Participantes externos y fronteras explícitas

| Participante externo | Relación actual / objetivo inmediato (`Confirmado`) | Qué queda FUERA del sistema |
|---|---|---|
| **Clientes** | Interactúan mediante Ventas (sin acceso directo hoy). *Evolución futura posible (`Acordado` como intención, alcance `Pendiente`):* portal o consulta directa para clientes. | Negociación verbal/WhatsApp y confirmación física de recepción antes de registrarla en el sistema. |
| **Proveedores** | Sin acceso directo; interactúan con Compras y entregan físicamente a Almacén. | Licitaciones electrónicas EDI/ASNs y portales de autogestión de proveedores (`Descartado`). |
| **Contador externo / PAC** | Recibe exportaciones limpias de ingresos, egresos, cuentas por pagar y pre-nómina (asistencia/ausencias); entrega folios/UUID de CFDI para vincularlos internamente. | Cálculo fiscal periódico de impuestos, timbrado directo PAC y cálculo/timbrado fiscal de nómina (`Descartado` dentro del sistema). |

## 3.3 Contexto técnico y canales externos

- **Sistema actual observado (`Confirmado`):** ejecución local monolítica en Streamlit con lectura/escritura sobre SQLite local y generación local de archivos PDF/CSV; **no** existen integraciones externas de red (sin APIs REST/GraphQL, pasarelas de pago, correo saliente ni PAC).
- **Sistema objetivo (`Pendiente`):** aún no se han seleccionado protocolos, canales técnicos de notificación interna ni mecanismos de almacenamiento para archivos de ponchado (`.emb`/`.dst`) e imágenes.

## Trazabilidad de fuentes

- [CL01.01.01_CONCEPTO_Y_PROPOSITO.md](../diagnostico/M01/CL01.01.01_CONCEPTO_Y_PROPOSITO.md) (§3, §4)
- [CL01.02.01_ELEMENTOS_RESPONSABILIDADES_Y_RELACIONES.md](../diagnostico/M01/CL01.02.01_ELEMENTOS_RESPONSABILIDADES_Y_RELACIONES.md) (§6.1, §7.2)
- [CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md](../diagnostico/M01/CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md) (§3, §4)
- [EVALUACION_CAPACIDADES_NEGOCIO.md](../diagnostico/EVALUACION_CAPACIDADES_NEGOCIO.md) y [EVALUACION_CAPACIDADES_ADMIN.md](../diagnostico/EVALUACION_CAPACIDADES_ADMIN.md)
