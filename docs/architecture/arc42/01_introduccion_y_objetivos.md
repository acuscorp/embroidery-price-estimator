# 1. Introducción y objetivos

**Estado del apartado:** Base disponible (sujeta a evolución curricular).

## 1.1 Propósito y visión general

- **Situación actual (`Confirmado` por inspección estática):** el repositorio implementa una aplicación local denominada **Cotizador de bordados**, enfocada en clientes, catálogo de diseños, configuración financiera/materiales, cálculo de cotizaciones, exportación PDF/CSV e historial de cotizaciones.
- **Situación objetivo (`Confirmado` como visión de negocio):** evolucionar hacia un **sistema integral de gestión del negocio de bordados** que conecte el ciclo comercial, productivo, de abastecimiento y administrativo: clientes, diseños y ponchado, cotizaciones, pedidos, producción y maquinaria, almacén, compras y proveedores, finanzas/cobranza, contabilidad operativa, recursos humanos ligeros, auditoría y tableros directivos, preparando datos históricos limpios para análisis estadístico e inteligencia artificial futura.

## 1.2 Objetivos de negocio prioritarios

De acuerdo con `CL01.04.01`, el sistema objetivo busca integrar tres resultados principales (**Confirmado**):

1. **Control:** centralizar información confiable, evitar pérdidas o duplicidades, atribuir operaciones críticas a usuarios autorizados y dar seguimiento real a inventarios, cobros, entregas y cuentas por pagar.
2. **Eficiencia:** eliminar retrabajos manuales y falta de coordinación entre Ventas, Diseño y Ponchado, Almacén, Compras y Producción.
3. **Rentabilidad:** comparar costos e ingresos reales (insumos, fletes, mermas, tiempos activos de bordado y gastos fijos reales) contra las estimaciones del Cotizador.

### Retos actuales del negocio que motivan el sistema (`Confirmado`)

- Coordinación insuficiente entre áreas operativas y administrativas.
- Información dispersa o no centralizada.
- Dificultad para conocer costos efectivos, ingresos y utilidad real por pedido o periodo.
- Procesos manuales susceptibles a duplicidad y errores.

## 1.3 Resumen de alcance funcional objetivo (`Acordado` en evaluación de capacidades)

- **Se incluye en la visión objetivo:** operación integral del taller con prevención de stock mínimo, conteos y ajustes con motivo, pagos y corte diario de caja, recetas técnicas de máquina y separación `.emb`/`.dst`, cola por bordadora y control de mermas/mantenimiento, compras con verificación de recepción y alertas de variación de costo, vista 360° y recompra de clientes, comparación de gastos/utilidad real vs. cotizada, expediente y asistencia ligera de personal, permisos granulares y tablero ejecutivo.
- **Se excluye deliberadamente en esta etapa (`Descartado por el usuario`):** compras automáticas sin revisión humana, transferencias multi-bodega, lotes/series por movimiento, comités multinivel de ingeniería (ECO) o licitaciones, planificador algorítmico APS/OEE por micro-paro, CRM de marketing masivo, comisiones/destajo y cálculo o timbrado fiscal interno de impuestos o nómina (delegados al contador externo).

## 1.4 Preocupaciones principales de calidad (vista ejecutiva)

Las prioridades cualitativas expresadas por los participantes (detalladas en [10. Requisitos de calidad](10_requisitos_de_calidad.md)) giran en torno a **exactitud financiera y de cálculo**, **integridad de estados e inventario** (incluso prefiriendo menor concurrencia de edición antes que inconsistencias), **trazabilidad/auditoría** y **confidencialidad de activos sensibles** (como archivos editables de ponchado e información financiera).

## 1.5 Stakeholders clave (resumen)

| Participante | Interés principal respecto al sistema |
|---|---|
| **Titular / Dirección** | Visibilidad consolidada de ventas, cartera, capacidad del taller y rentabilidad real vs. cotizada. |
| **Ventas** | Cotizar con agilidad, dar seguimiento a propuestas, registrar cobros recibidos y coordinar entregas de pedidos listos. |
| **Diseño y Ponchado** | Administrar diseños, variantes, recetas técnicas y archivos fuente/máquina sin perder versiones. |
| **Producción** | Conocer cola de trabajo por máquina, viabilidad del ponchado, materiales disponibles, tiempos y mermas. |
| **Almacén y Compras** | Mantener existencias confiables, alertar faltantes y verificar recepciones antes de pagar a proveedores. |
| **Finanzas, Contabilidad y Administración** | Revisar cobros, controlar cuentas por pagar y gastos reales, administrar permisos/personal y exportar datos claros al **Contador externo**. |

## Trazabilidad de fuentes

- [PLAN_TRABAJO_ARQUITECTURA.md](../PLAN_TRABAJO_ARQUITECTURA.md)
- [CL01.01.01_CONCEPTO_Y_PROPOSITO.md](../diagnostico/CL01.01.01_CONCEPTO_Y_PROPOSITO.md) (§2, §3)
- [CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md](../diagnostico/CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md) (§2, §3)
- [EVALUACION_CAPACIDADES_NEGOCIO.md](../diagnostico/EVALUACION_CAPACIDADES_NEGOCIO.md) y [EVALUACION_CAPACIDADES_ADMIN.md](../diagnostico/EVALUACION_CAPACIDADES_ADMIN.md)
