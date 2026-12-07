# Phase 0 Research: Cotización rápida por tiempo y completado diferido de costo real

## Decision 1 — Representación de la tabla de tramos por tiempo (`time_rate_tiers`)
- **Decision**: Persistir en `configuracion_app.data_json` la lista `time_rate_tiers` con columnas tipadas: `Desde piezas` (`int >= 1`), `Hasta piezas` (`int >= Desde piezas`, usando `1000000000` como tope abierto para `50+`, consistente con `margin_tiers`), `Meta mensual ($)` (`float >= 0.0`), `Modo tarifa` (`"calculada"` | `"manual"`), y `Tarifa manual ($/min)` (`float >= 0.0`).
- **Rationale**: Reutiliza el mismo patrón editable con `st.data_editor` y `JSON` en `configuracion_app` que ya usan `monthly_costs`, `materials` y `margin_tiers`, respetando `FR-002` (cero valores fijos inamovibles en código) y `C-10` (si el usuario guarda una configuración personalizada, no se reinyectan valores semilla borrados). La semilla usa modo manual con los precios redondeados de la hoja `costos por modelo` (`$5.00`, `$4.50`, `$4.00` y `$3.50` por minuto); estos precios se conservan por ahora con jornada de 26 días, y el modo calculado queda disponible como alternativa editable.
- **Alternatives considered**:
  - Crear una tabla SQLite nueva `tramos_tiempo`: descartado por innecesario y porque `configuracion_app` ya centraliza atómicamente los parámetros financieros y su copia hacia el snapshot de cada cotización.
  - Guardar solo `$/min` fijo sin meta mensual: descartado porque rompe la relación directa con los gastos mensuales activos y la capacidad productiva (`FR-004`).

## Decision 2 — Selección de tramo por diseño individual y fórmula rápida (`FR-005`, `FR-006`)
- **Decision**: En `services/quote_calculations.py`, agregar funciones puras `resolve_time_tier_rate(time_rate_tiers, quantity, financial)` y `calculate_quick_multi_design_quote(...)` (o integrar el parámetro `quote_mode` en el flujo de cálculo desacoplado) donde cada línea busca el tramo cuyo rango `[Desde piezas, Hasta piezas]` contiene `item["cantidad"]` (sin sumar cantidades de otros diseños). Si `Modo tarifa == "manual"` y `Tarifa manual ($/min) > 0`, usa la tarifa manual; en caso contrario calcula `(monthly_pool + monthly_labor_pool + tier_goal) / capacity_denominator`. El precio base antes de ajustes generales por línea es `(qty * run_minutes * tier_rate) + share_of_extras`, aplicando encima margen adicional entero opcional, descuento entero opcional (acotado por `min_rate` si `price_base > min_reference`, o permitiendo `0..99` acotado a `min_rate`) e IVA opcional.
- **Rationale**: Mantiene 100% de la matemática en `services/quote_calculations.py` sin dependencia de Streamlit (`C-12`), garantiza exactitud por diseño individual (`SC-002`) y reutiliza el prorrateo exacto en centavos (`prorate_cents`) cuando el usuario active algún cargo directo opcional.
- **Alternatives considered**:
  - Calcular precios rápidos directo en `views/pages/quote.py`: descartado por violar `C-12` y dificultar pruebas unitarias puras.

## Decision 3 — Estado de costeo (`real_cost_status`) y bloqueo del precio al cliente (`FR-008` a `FR-012`)
- **Decision**: Incorporar en el snapshot de la cotización (`snapshot_version: 3`, retrocompatible con v1/v2 mediante valores por defecto `modalidad_cotizacion = "detallada"` y `estado_costo_real = "completo"`) los campos:
  - `modalidad_cotizacion`: `"rapida"` | `"detallada"`
  - `estado_costo_real`: `"pendiente"` | `"completo"`
  - `precio_comercial_bloqueado`: `bool` (`True` al completar o editar el costo real de una cotización rápida ya guardada, salvo que el usuario active explícitamente editar la oferta comercial)
  - `comercial_respetado`: diccionario con `precio_unitario`, `precio_total`, `subtotal_sin_iva`, `subtotal_antes_descuento`, `descuento_pct`, `descuento_importe`, `aplica_iva`, `iva_pct`, `iva_importe` y `lineas` (`id`, `gross_price_unit`, `gross_price_total`, `price_unit`, `price_total`).
- **Rationale**: Permite guardar una `Cotización Rápida` sin inventar `costo_equilibrio_total` (`None` / no mostrado como definitivo mientras `estado_costo_real == "pendiente"`, cumpliendo `FR-009`), y cuando el usuario abre la cotización y activa **"Completar datos de costo real"**, captura cabezales, tiempos manuales, hilos y pellón para calcular `costo_equilibrio_total`, `materiales` y `ganancia_real = subtotal_sin_iva_respetado - costo_equilibrio_total`, manteniendo variación `$0.00` en el precio al cliente (`SC-004`).
- **Alternatives considered**:
  - Crear una segunda cotización separada al completar costos: descartado porque duplicaría folios y rompería la trazabilidad de la cotización entregada al cliente.

## Decision 4 — Privacidad comercial en PDF del cliente y visibilidad en PDF interno e Historial (`FR-008`, `FR-013`)
- **Decision**:
  - `PDF para cliente` en `exports/pdf_export.py` sigue leyendo exclusivamente campos comerciales de venta (`disenos[*].price_unit`, `price_total`, `subtotal_sin_iva`, `iva_importe`, `precio_total`), garantizando `0` menciones a tarifas `$/min`, metas, materiales, costos reales o estado del costeo (`SC-003`).
  - `PDF interno` muestra `Modalidad: Cotización Rápida (por tiempo) | Cotización Detallada` y `Estado de costo real: Pendiente | Completo`. Si está `Pendiente`, omite cifras de costo real de equilibrio/materiales e indica `Costo real de producción: Pendiente de capturar insumos y tiempos reales de taller`. Si está `Completo` sobre una cotización rápida con precio respetado, muestra el costo real de equilibrio, los materiales, el precio respetado al cliente, la utilidad libre real y cualquier alerta si el precio respetado quedó debajo del equilibrio o referencia mínima (`FR-012`).
  - `views/pages/history.py` muestra columnas legibles de `Modalidad` y `Costo real` (`Pendiente` / `Completo`) derivadas del snapshot sin requerir migración destructiva de esquema SQLite (conservando compatibilidad aditiva con `cotizaciones.datos_json`).
- **Rationale**: Cumple el Principio IV y V de la Constitución (preservar historial, compatibilidad no destructiva con SQLite existente y cero fuga de costos al cliente).
- **Alternatives considered**:
  - Agregar columnas obligatorias `NOT NULL` sin default en `cotizaciones`: descartado innecesariamente; podemos leer de `datos_json` (y opcionalmente añadir columnas informativas o derivarlas limpiamente en `list_quotes` sin romper bases existentes).
