# Phase 1 Data Model: Cotización rápida por tiempo y completado diferido de costo real

## 1. `TimeRateTier` (elemento de `WorkshopConfiguration.time_rate_tiers`)

Representa un tramo de volumen por cantidad de piezas iguales de un mismo diseño para calcular la tarifa por minuto en `Cotización Rápida (por tiempo)`.

| Field (`Entity.field`) | Type | Constraints & Validation Rules |
|---|---|---|
| `TimeRateTier.desde_piezas` | `int` (clave JSON `"Desde piezas"`) | Obligatorio; entero finito `>= 1`; menor o igual a `TimeRateTier.hasta_piezas`. El primer tramo ordenado debe iniciar en `1`. |
| `TimeRateTier.hasta_piezas` | `int` (clave JSON `"Hasta piezas"`) | Obligatorio; entero finito `>= TimeRateTier.desde_piezas`. Para el tramo abierto superior (`50+`) se usa entero grande (`>= 50`, semilla `1000000000`). No debe haber huecos ni traslapes entre tramos consecutivos ordenados. |
| `TimeRateTier.meta_mensual` | `float` (clave JSON `"Meta mensual ($)"`) | Obligatorio; número finito `>= 0.0`. Semillas iniciales: `60000.0`, `52000.0`, `47000.0`, `40000.0`. |
| `TimeRateTier.modo_tarifa` | `str` (clave JSON `"Modo tarifa"`) | Obligatorio; enum permitido: `"calculada"` o `"manual"`. La semilla inicial usa `"manual"` para conservar los precios redondeados de `costos por modelo`; el modo sigue siendo editable. |
| `TimeRateTier.tarifa_manual_min` | `float` (clave JSON `"Tarifa manual ($/min)"`) | Obligatorio; número finito `>= 0.0`. Tarifas manuales iniciales: `$5.00`, `$4.50`, `$4.00` y `$3.50` por minuto para los cuatro tramos, respectivamente. Cuando `modo_tarifa == "manual"`, debe ser `> 0.0` para usarse como tarifa efectiva; si es `0.0` en modo `"calculada"`, se ignora y se usa la tarifa calculada. |

---

## 2. `WorkshopConfiguration` (extensión aditiva en `configuracion_app.data_json`)

| Field (`Entity.field`) | Type | Constraints & Validation Rules |
|---|---|---|
| `WorkshopConfiguration.idle_pct` | `float` | Obligatorio; número finito en `[0.0, 95.0]`. Valor semilla por defecto en instalaciones nuevas: `0.0`. |
| `WorkshopConfiguration.idle_pct_status` | `str` | Obligatorio; enum `"Confirmado"` o `"Estimado"`. Valor semilla por defecto cuando `idle_pct == 0.0`: `"Confirmado"`. |
| `WorkshopConfiguration.default_quote_mode` | `str` | Obligatorio; enum `"rapida"` o `"detallada"`. Valor semilla por defecto: `"rapida"` (editable en Configuración General). |
| `WorkshopConfiguration.time_rate_tiers` | `list[TimeRateTier]` | Obligatorio; lista con al menos 1 `TimeRateTier` válido sin huecos ni traslapes desde `1` pieza. |

---

## 3. `QuoteSnapshot` (registro persistido en `cotizaciones.datos_json`, versión 3 compatible con v1/v2)

| Field (`Entity.field`) | Type | Constraints & Validation Rules |
|---|---|---|
| `QuoteSnapshot.snapshot_version` | `int` | Entero `>= 1` (`3` para cotizaciones guardadas con soporte de modalidades; `1` o `2` en registros heredados se interpretan como `modalidad_cotizacion = "detallada"` y `estado_costo_real = "completo"`). |
| `QuoteSnapshot.modalidad_cotizacion` | `str` | Obligatorio; enum `"rapida"` (`Cotización Rápida (por tiempo)`) o `"detallada"` (`Cotización Detallada`). |
| `QuoteSnapshot.estado_costo_real` | `str` | Obligatorio; enum `"pendiente"` (`Costo real: Pendiente`) o `"completo"` (`Costo real: Completo`). Una cotización `"detallada"` siempre tiene `"completo"`. Una cotización `"rapida"` inicia en `"pendiente"` y pasa a `"completo"` solo al guardar el completado técnico. |
| `QuoteSnapshot.precio_comercial_bloqueado` | `bool` | Booleano (`False` en borradores nuevos; `True` cuando se completa o actualiza el costo real de una cotización rápida conservando intacto el precio ofrecido al cliente). |
| `QuoteSnapshot.time_rate_tiers` | `list[TimeRateTier]` | Copia inmutable de la tabla de tramos utilizada al momento de cotizar. |
| `QuoteSnapshot.costo_equilibrio_total` | `Optional[float]` | `None` (o no definitivo) mientras `estado_costo_real == "pendiente"`; número finito `>= 0.0` cuando `estado_costo_real == "completo"`. |
| `QuoteSnapshot.utilidad_real_total` | `Optional[float]` | `None` mientras `estado_costo_real == "pendiente"`; `subtotal_sin_iva - costo_equilibrio_total` (número finito, puede ser negativo si hay pérdida) cuando `estado_costo_real == "completo"`. |
| `QuoteSnapshot.comercial_respetado` | `Optional[dict]` | Presente cuando `precio_comercial_bloqueado == True`; conserva `subtotal_antes_descuento`, `descuento_pct`, `descuento_importe`, `subtotal_sin_iva`, `aplica_iva`, `iva_pct`, `iva_importe`, `precio_unitario`, `precio_total` y precios por línea (`lineas`) sin variación (`$0.00`). |

---

## 4. `QuickQuoteDesignLine` (reglas mínimas de línea en `Cotización Rápida`)

| Field (`Entity.field`) | Type | Constraints & Validation Rules |
|---|---|---|
| `QuickQuoteDesignLine.category_id` | `str` | Obligatorio; debe pertenecer a una categoría activa del catálogo. |
| `QuickQuoteDesignLine.subcategory_id` | `int` | Obligatorio; entero `>= 1` perteneciente a una subcategoría existente. |
| `QuickQuoteDesignLine.nombre` | `str` | Obligatorio; cadena no vacía tras `strip()`. |
| `QuickQuoteDesignLine.ancho_cm` | `float` | Obligatorio; número finito `> 0.0`. |
| `QuickQuoteDesignLine.alto_cm` | `float` | Obligatorio; número finito `> 0.0`. |
| `QuickQuoteDesignLine.cantidad` | `int` | Obligatorio; entero `>= 1`. Determina individualmente el `TimeRateTier` aplicable a esta línea. |
| `QuickQuoteDesignLine.bordado_minutos_efectivos` | `float` | Obligatorio en `Cotización Rápida`; número finito `> 0.0` resuelto desde `hh:mm:ss` (tiempo real si `> 0`, si no Wilcom). |
| `QuickQuoteDesignLine.tarifa_minuto_aplicada` | `float` | Número finito `>= 0.0`; tarifa efectiva `$/min` del tramo seleccionado para la cantidad de esta línea. |

---

## 5. Transiciones de estado de costeo interno

```text
[Nueva Cotización Detallada] ──── Guardar ───► (modalidad="detallada", estado_costo_real="completo")

[Nueva Cotización Rápida]    ──── Guardar ───► (modalidad="rapida",    estado_costo_real="pendiente")
                                                     │
                                                     ▼ (Abrir y confirmar "Completar datos de costo real")
                                               (modalidad="rapida",    estado_costo_real="completo",
                                                precio_comercial_bloqueado=True, precio_total sin cambio)
```
