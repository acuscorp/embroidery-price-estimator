# 1. Introducción y objetivos

**Estado del apartado:** Actualizado y alineado con **M01 y M02** (`CL02.01.01` — 13 fichas validadas, `CL02.02.01`, `CL02.03.01`; 2026-12-20). Los `specs/` anteriores se actualizarán en una etapa posterior.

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

- **Se incluye en la visión objetivo (`Confirmado` en M02):**
  - Cotizador dual (`Rápida`/`Detallada`, `preliminar`/`definitiva`), vigencias (15 días configurable), imágenes de referencia (`.png`/`.jpg`, máx. 5 MB, 3 por línea) y aislamiento de costos en el PDF del cliente.
  - Diseño y Ponchado unificados, receta técnica de máquina, aprobación de muestras y separación de archivos `.emb` vs. `.dst`.
  - Pedidos derivados de cotización aceptada (sin entidad `Orden`), advertencia de anticipo 30 % diseño / 50 % inicio con excepción del `Jefe de producción`, y cancelación directa en `Pendiente` solo por `Administrador`.
  - Producción y Maquinaria: cola priorizada por bordadora, multi-operador/máquina por evento, tiempos activos reales, merma y bloqueo/advertencia en máquinas `Fuera de servicio`.
  - Almacén: control físico por color/código y presentación, custodia separada de prendas de maquila del cliente, consumibles generales/refacciones, conteos con motivo y alertas de stock mínimo.
  - Compras y Proveedores: recepción física separada de la administrativa, prorrateo de fletes (por importe o unidad), **actualización automática del costo base** en Cotizador (sin alterar emitidas), prepagos y verificación cruzada (*3-Way Match*).
  - Ventas y Finanzas operativas (sin entidad `Venta`): cobros por pedido, transferencias `Pendiente de confirmar` (solo `Administrador`), **bloqueo estricto de entrega** sin 100 % pagado confirmado, reembolsos solo por `Administrador`, recibos PDF, cobranza y corte diario de caja.
  - Contabilidad operativa (gastos reales vs. Cotizador, cuentas por pagar, vínculo manual de CFDI y utilidad real), Personal y asistencia ligera (expediente separado de cuenta de usuario), 6 roles base + permisos granulares con delegación por área, bitácora transversal inmutable y tablero ejecutivo / exportación CSV-PDF.
- **Se excluye deliberadamente en esta etapa (`Descartado por el usuario`):** venta directa de artículos de mostrador (`CT-ALM-02`, `CT-VTA-01`), entidad separada `Orden` (`CT-PED-01`), envíos automáticos externos (WhatsApp/correo), compras automáticas sin revisión humana, transferencias multi-bodega, lotes/series, comités multinivel de ingeniería (ECO) o licitaciones, planificador algorítmico APS/OEE por micro-paro, CRM de marketing masivo, comisiones/destajo y cálculo o timbrado fiscal interno de impuestos o nómina (delegados al contador externo).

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

## 1.4 Evolución futura (fuera del alcance v1)

> **Estado:** `Visión futura / fuera del alcance actual` (no modifica las restricciones vigentes ni los `specs/` de v1 como `R-ALM-04`).

1. **Soporte multi-giro (otros productos además de bordados):** reutilizar el núcleo operativo/comercial/financiero (`Clientes`, `Cotizaciones`, `Pedidos`, `Pagos`, `Almacén`, `Compras`, `Contabilidad`, `RRHH`, `Permisos`, `Bitácora`, `Reportes`) cambiando únicamente el motor de cálculo de precios.
2. **Punto de venta (POS) de mostrador:** venta directa rápida sin cotización previa (catálogo de artículos terminados/SKU, ticket inmediato y descuento de inventario al instante). Cuando se priorice, se especificará aparte en `specs/pos-venta-directa/spec.md`.
3. **Analítica estadística e inteligencia artificial:** ya contemplado en `PLAN_TRABAJO_ARQUITECTURA.md` y `arc42/08_conceptos_transversales.md` (§8.4) para aprovechar series históricas limpias (tiempos reales vs. estimados, mermas, demanda y rentabilidad) sin acoplar modelos de IA a la operación diaria v1.

## Trazabilidad de fuentes

- [PLAN_TRABAJO_ARQUITECTURA.md](../PLAN_TRABAJO_ARQUITECTURA.md)
- [CL01.01.01_CONCEPTO_Y_PROPOSITO.md](../diagnostico/CL01.01.01_CONCEPTO_Y_PROPOSITO.md) (§2, §3)
- [CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md](../diagnostico/CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md) (§2, §3)
- [EVALUACION_CAPACIDADES_NEGOCIO.md](../diagnostico/EVALUACION_CAPACIDADES_NEGOCIO.md) y [EVALUACION_CAPACIDADES_ADMIN.md](../diagnostico/EVALUACION_CAPACIDADES_ADMIN.md)
- Fichas validadas de **M02**: `curriculum/Classes/M02/Aplicacion/CL02.01.01_*.md` (13 áreas), `CL02.02.01_DRIVERS_ARQUITECTONICOS.md` y `CL02.03.01_ESCENARIOS_DE_CALIDAD.md`
