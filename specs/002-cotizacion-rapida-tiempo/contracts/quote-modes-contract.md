# Interface & Output Contracts: Modalidades de Cotización

## 1. Contrato del motor puro (`services/quote_calculations.py`)

- `validate_time_rate_tiers(time_rate_tiers) -> list[str]`:
  - Verifica que exista al menos un tramo, que los valores sean numéricos finitos, que el primer tramo inicie en `1`, que `Desde piezas <= Hasta piezas`, que no existan huecos ni traslapes entre tramos consecutivos, y que si `Modo tarifa == "manual"` la `Tarifa manual ($/min)` sea `> 0`.
- `resolve_time_tier_rate(time_rate_tiers, quantity, financial) -> dict`:
  - Recibe la tabla de tramos, la cantidad `quantity >= 1` de un diseño individual y el diccionario `financial`.
  - Devuelve `{"tier_label": str, "monthly_goal": float, "mode": str, "calculated_rate": float, "effective_rate": float}`.
- `calculate_quick_multi_design_quote(design_items, extras_total, financial, time_rate_tiers, *, apply_extra_margin=False, extra_margin_pct=0, apply_discount=False, discount_pct=0) -> tuple[list[dict], float]`:
  - Calcula cada línea usando exclusivamente su propia `cantidad` para resolver `effective_rate`.
  - `line_time_base = cantidad * run_minutes * effective_rate`.
  - Prorratea `extras_total` (si `> 0`) en centavos exactos y calcula `max_discount_pct` frente al piso `min_rate` cuando el precio base supera `cantidad * run_minutes * min_rate + share`.
  - No inventa `breakeven_total` ni `materiales_total` como definitivos mientras la cotización esté en `Costo real: Pendiente`.
- `evaluate_locked_quote_real_cost(locked_commercial, detailed_items, financial) -> dict`:
  - Compara el precio comercial congelado (`subtotal_sin_iva`, `precio_total`) contra el `breakeven_total` y `min_base_total` reales calculados con los insumos completos, devolviendo `costo_equilibrio_total`, `utilidad_real_total`, `debajo_equilibrio: bool`, `debajo_meta_minima: bool` y avisos internos (`FR-011`, `FR-012`).

## 2. Contrato de interfaz de usuario (`views/pages/quote.py`, `views/pages/configuration.py`, `views/pages/history.py`)

- **Selector de modalidad en Cotizador**:
  - Permite elegir entre `Cotización Rápida (por tiempo)` y `Cotización Detallada` en borradores nuevos.
  - En `Cotización Rápida (por tiempo)`:
    - Muestra únicamente campos de trazabilidad y tiempo por diseño (oculta captura obligatoria de hilos, pellón, preparación manual, cabezales y tabla de consumo de materiales para mantener captura ágil `< 1 min`).
    - Bloquea `Guardar cotización` si algún diseño tiene tiempo de corrida `<= 0` (`0:00:00`), además de las validaciones de cliente, clasificación, nombre y medidas `> 0`.
    - Muestra indicador claro `Costo real: Pendiente`.
  - Cuando se abre una `Cotización Rápida` ya guardada:
    - Ofrece el modo/interruptor **"Completar datos de costo real (respetando precio al cliente)"**, que despliega todos los campos técnicos de producción (cabezales, tiempos manuales, hilos de Wilcom, corte de pellón y materiales), mantiene fijo el precio comercial del cliente y al guardar marca `Costo real: Completo`.
- **Configuración General**:
  - Editor de `Tabla de tramos por tiempo y meta libre mensual` con vista previa en vivo de la tarifa calculada (`$/min`) y efectiva de cada tramo usando los gastos y minutos productivos actuales.
  - Selector de modalidad inicial preferida para nuevas cotizaciones y `%` de tiempo improductivo (`0%` semilla inicial).
- **Organización de la pantalla Cotizador**:
  - Las metas mensuales, los gastos recurrentes, la capacidad, los precios de materiales y la tabla de tarifas/tramos se consultan y modifican únicamente en Configuración. Ambas modalidades usan esos valores compartidos; la cotización no ofrece excepciones para esos parámetros.
  - Cliente/entrega/condiciones, controles de margen/descuento y la tabla de precios por diseño permanecen visibles en ambas modalidades.
  - Los cargos opcionales de digitalización por diseño y otros costos directos por categoría están en una sección contraída inicialmente.
  - Los datos técnicos de Wilcom y pellón aparecen abiertos en Detallada y al completar el costo real de una Rápida. El desglose técnico completo de materiales y tiempos aparece abierto solo en Detallada.
- **Historial de cotizaciones**:
  - Muestra en la tabla las columnas `modalidad` (`Rápida` / `Detallada`) y `costo_real` (`Pendiente` / `Completo`).

## 3. Contrato de documentos PDF (`exports/pdf_export.py`)

- **`PDF para cliente` (ambas modalidades)**:
  - Contiene exclusivamente: logotipo (si disponible), título `COTIZACION - BORDADOS`, folio, datos del cliente, fechas, lista de diseños (`código`, `nombre`, `piezas`, `medidas`, `precio por pieza`, `subtotal`), desglose de descuento/IVA cuando apliquen, `TOTAL DE LA COTIZACION` y leyenda comercial.
  - **Prohibido incluir**: `$/min`, metas mensuales, `Tu costo`, `Equilibrio`, `Materiales directos`, `Minutos maquina/taller`, `Costo real: Pendiente/Completo` o avisos internos (`SC-003`).
- **`PDF interno`**:
  - Incluye `Modalidad` y `Estado de costo real`.
  - Si `estado_costo_real == "pendiente"`: indica explícitamente que el costo real está pendiente de captura técnica y muestra la tarifa por minuto aplicada por tramo en cada diseño.
  - Si `estado_costo_real == "completo"` con precio comercial respetado: muestra tanto el precio respetado al cliente como el costo real de equilibrio, materiales directos, utilidad libre real y alertas internas si el precio quedó debajo del equilibrio o referencia mínima.
