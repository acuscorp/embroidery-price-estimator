# Especificación: modelo de cotización de bordados, capacidad, materiales y precios por diseño

- **Estado:** Aprobada para implementación (1 de diciembre de 2026); actualizada el 7 de diciembre de 2026 con modalidades Rápida/Detallada; **alineada con M02 el 20 de diciembre de 2026** (`ADR-01` a `ADR-08`).
- **Alcance:** definir las reglas financieras, operativas, de configuración y de interfaz del módulo Cotizador y su motor de cálculo compartido sobre SQLite.
- **Relación con otras especificaciones:** complementa [`specs/pedidos/spec.md`](../pedidos/spec.md) respetando sus contratos de snapshots (`Q-01` a `Q-05`, `NFR-01`, `NFR-04`, `NFR-05`) e integra la ampliación [`specs/002-cotizacion-rapida-tiempo/spec.md`](../002-cotizacion-rapida-tiempo/spec.md).

## Principio rector

**Ningún valor propio del negocio debe quedar fijo en el código.** Todos los gastos, metas, horarios, días trabajados, porcentaje de tiempo improductivo, cabezales, materiales, presentaciones, mermas, holguras de corte, tramos de margen, categorías de diseño, plantillas de costos directos e impuestos deben ser editables desde la aplicación y persistirse en `cotizaciones.db`. Los datos incluidos en este documento son únicamente **datos semilla iniciales** para análisis y arranque.

---

## Clasificación de datos iniciales de referencia

### 1. Datos confirmados (semilla inicial editable)
- **Gastos mensuales del taller (`$7,740.00/mes`)**:
  - Renta: `$3,000.00`
  - Internet: `$390.00`
  - Agua: `$200.00`
  - Luz: `$500.00`
  - Artículos de limpieza: `$100.00`
  - Financiamiento de máquina: `$3,500.00` *(vigente mientras se liquida)*
  - Telcel: `$50.00`
- **Sueldo adicional de operador**: `$0.00` (el operador es el titular del taller y su remuneración objetivo proviene de la meta mensual).
- **Metas mensuales (después de gastos del taller y antes de impuestos personales)**:
  - Escenario Mínimo: `$40,000.00`
  - Escenario Deseado: `$60,000.00`
- **Jornada base**: `8` horas/día, `26` días/mes (`12,480` minutos brutos/mes) y **tiempo improductivo inicial en `0%` por defecto** (`12,480` minutos productivos/mes iniciales, totalmente editable en Configuración cuando se desee descontar tiempos muertos).
- **Tabla semilla editable de tramos por tiempo y meta libre mensual (para `Cotización Rápida por tiempo`, por piezas iguales de un mismo diseño)**:
  - `1` pieza: meta libre mensual `$60,000.00`; tarifa manual inicial `$5.00/min`
  - `2` a `11` piezas: meta libre mensual `$52,000.00`; tarifa manual inicial `$4.50/min`
  - `12` a `49` piezas: meta libre mensual `$47,000.00`; tarifa manual inicial `$4.00/min`
  - `50` o más piezas: meta libre mensual `$40,000.00`; tarifa manual inicial `$3.50/min`
  - Las tarifas manuales iniciales corresponden a los precios redondeados de la hoja `costos por modelo` en `cotizaciones de bordados.xlsx`. Se conservan por ahora con jornada de `26` días (`12,480` minutos/mes); el modo calculado según gastos y capacidad permanece disponible como alternativa editable.
- **Materiales directos**:
  - Hilo superior: `$45.00` por `5,000 m` (`$0.009000/m`).
  - Hilo de bobina: `$220.00` por `144 bobinas × 200 m = 28,800 m` (`$0.00763889/m`).
  - Pellón: `$900.00` por rollo de `100 m × 1.4 m = 1,400,000 cm²` (`140 m²`, `$0.000642857/cm²`).

### 2. Datos estimados / provisionales (marcados explícitamente como `Estimado`)
- **Tiempo improductivo mensual**: inicia en `0%` por defecto en instalaciones nuevas y permanece editable (si el negocio captura un `% > 0` provisional, como `10%`, puede marcarlo como `Estimado` o `Confirmado`).
- **Holgura sugerida de corte de pellón por lado**: `3.5 cm` por lado sobre el ancho y alto del diseño (editable en Configuración y en cada diseño).

### 3. Datos pendientes por confirmar (en `$0.00` con estado `Pendiente` y alerta visible)
- **Aceite, agujas y mantenimiento preventivo/correctivo**: `$0.00` (`Pendiente`). No se inventan importes; la aplicación advierte activamente que este desgaste aún no está cuantificado en la tarifa.
- **Impuestos personales (ISR/RESICO)**: pendientes de tasa aplicable; las metas se expresan explícitamente antes de impuestos personales.

---

## Requisitos funcionales

### C-01 — Capacidad productiva y denominador de tarifa por minuto
1. Los minutos productivos mensuales del taller se calculan como:
   $$C_{\text{mes}} = \text{Horas/día} \times 60 \times \text{Días/mes} \times \left(1 - \frac{\%\text{Improductivo}}{100}\right)$$
2. En operación unipersonal (1 máquina + titular sin operador separado, `separate_operator_resource = False`), el denominador de la tarifa es directamente $C_{\text{mes}}$ (sin multiplicar por 2), porque cualquier minuto de máquina corriendo o de preparación/trabajo manual con la máquina detenida consume minutos reales de $C_{\text{mes}}$.
3. Opcionalmente, si en el futuro se activa un recurso de operador independiente (`separate_operator_resource = True`), el sistema podrá separar o combinar capacidades según se configure.

### C-02 — Escenarios de costo y precio (Equilibrio, Mínimo y Deseado), margen adicional y descuento general
1. El sistema calcula en paralelo tres tarifas por minuto productivo ($C_{\text{mes}} > 0$):
   - **Equilibrio (Costo Real del taller)**: $r_{\text{eq}} = \frac{G + S}{C_{\text{mes}}}$ (meta $\$0$).
   - **Escenario Mínimo**: $r_{\text{mín}} = \frac{G + S + M_{\text{mín}}}{C_{\text{mes}}}$.
   - **Escenario Deseado**: $r_{\text{des}} = \frac{G + S + M_{\text{des}}}{C_{\text{mes}}}$.
   - En cotizaciones nuevas, el **Escenario Deseado** rige el precio base mostrado. El Escenario Mínimo se conserva como límite interno para calcular el descuento máximo.
   - Las cotizaciones históricas conservan el escenario almacenado en su snapshot.
2. **Margen adicional general opcional (porcentaje entero, desactivado por defecto)**:
   - Cuando está activado con un entero $M \ge 0$, se aplica como recargo directo parejo a todos los diseños de la cotización:
     $$\text{Importe antes de descuento} = \text{Base} \times \left(1 + \frac{M}{100}\right)$$
3. **Descuento general opcional (porcentaje entero, desactivado por defecto)**:
   - El descuento máximo se calcula para la cotización actual como el mayor porcentaje entero que no deja el total por debajo del total calculado con la tarifa mínima:
     $$D_{\max} = \left\lfloor 100 \times \frac{P_{\text{base}} - P_{\text{mínimo}}}{P_{\text{base}}} \right\rfloor$$
     El resultado se limita al rango configurable de descuento (`0` a `99%`). Para varios diseños, se usa el menor límite calculado entre ellos.
   - Cuando está activado, el descuento solicitado $D \in [0, 99]$ se limita al menor máximo disponible entre los diseños del pedido y se aplica parejo a todos ellos:
     $$\text{Descuento} = \text{Importe antes de descuento} \times \frac{D}{100}, \qquad \text{Subtotal neto} = \text{Importe antes de descuento} - \text{Descuento}$$
   - La cotización muestra un único precio base del Escenario Deseado por diseño, el límite de descuento permitido para cada diseño y el precio final. El Escenario Mínimo se usa como referencia interna, no como una segunda lista de precios.
   - En el PDF del cliente se desglosan el subtotal antes de descuento, el descuento otorgado ($D\%$) y el total; la validación interna conserva la advertencia si el precio neto cae por debajo del costo real de equilibrio.

### C-03 — Corridas, cabezales simultáneos y tiempo en formato `hh:mm:ss`
1. Cada línea de diseño en una cotización permite definir cuántos **cabezales usados** ($H_{\text{usados}} \ge 1$) intervienen y si **trabajan simultáneamente** (`simultaneous_heads: bool`).
2. Los cabezales efectivos por corrida son $H_{\text{ef}} = H_{\text{usados}}$ si `simultaneous_heads` es verdadero, y $H_{\text{ef}} = 1$ en caso contrario.
3. El número de corridas es $R = \lceil Q / H_{\text{ef}} \rceil$.
4. El tiempo de máquina por corrida acepta captura exacta en `horas`, `minutos` y `segundos` (`hh:mm:ss`, tal como lo reporta Wilcom `Run Time`), permitiendo registrar tanto el **tiempo estimado de software (Wilcom)** como el **tiempo real cronometrado en máquina**; si el tiempo real es mayor que cero, prevalece para el cálculo.

### C-04 — Preparación y trabajo manual fuera de ciclo vs. dentro de ciclo
1. El sistema distingue entre:
   - **Preparación fija fuera de ciclo del diseño** ($T_{\text{prep\_fija}}$, ocurre una vez para la línea: carga de archivo, montaje de hilos, ajuste inicial con máquina detenida).
   - **Trabajo manual fuera de ciclo por pieza** ($t_{\text{manual\_pieza}}$, ej. embastidado o recorte/limpieza con máquina detenida).
   - **Trabajo manual fuera de ciclo general del pedido** ($T_{\text{manual\_pedido}}$, ej. `15 min` globales para todo el pedido, prorrateables o sumados al pedido).
   - **Trabajo manual dentro del ciclo** ($T_{\text{dentro\_ciclo}}$, tareas hechas mientras la máquina borda): se registra con fines informativos y operativos, pero **no suma minutos adicionales de ocupación del taller** salvo que se indique como tiempo fuera de ciclo.
2. El tiempo total de taller de una línea con cantidad $Q$ es:
   $$T_{\text{taller}} = \left(R \times t_{\text{corrida}}\right) + T_{\text{prep\_fija}} + \left(Q \times t_{\text{manual\_pieza}}\right) + T_{\text{manual\_pedido\_asignado}}$$

### C-05 — Ficha técnica compatible con Wilcom
1. En el catálogo de diseños y en el cotizador se pueden capturar datos técnicos provenientes de Wilcom:
   - Dimensiones del diseño en **`mm`** (unidad nativa de Wilcom `Design`) o **`cm`**, sincronizadas ($1\text{ cm} = 10\text{ mm}$).
   - Puntadas (`stitches`), colores (`colors`), paradas (`stops`), cortes (`trims`), cambios de color (`color_changes`), formato de máquina (`machine_format`) y nombre de archivo (`source_filename`).
   - Consumo directo de **Hilo superior (`Total thread`, m)** e **Hilo de bobina (`Total bobbin`, m)** de la pestaña `Stitching`, aplicándoles un `% de merma de hilo` configurable.

### C-06 — Materiales con presentaciones compuestas y calculadora de pellón por corte real
1. El catálogo de materiales permite definir presentaciones directas o compuestas (p. ej. `paquetes × unidades_por_paquete` como `144 × 200 m = 28,800 m`, o `largo_m × ancho_m` como `100 m × 1.4 m = 1,400,000 cm²`), editables junto con su unidad, precio, `% merma base` y estado (`Confirmado`, `Estimado`, `Pendiente`).
2. Para el pellón (u otros estabilizadores por área en `cm²`), cada diseño ofrece cálculo por **corte real**:
   $$\text{Consumo pellón/pieza (cm}^2\text{)} = \text{Ancho}_{\text{corte}} \times \text{Alto}_{\text{corte}} \times \text{Capas} \times \left(1 + \frac{\text{Desperdicio \%}}{100}\right)$$
   pudiendo sugerirse automáticamente $\text{Ancho}_{\text{corte}} = \text{Ancho}_{\text{diseño}} + 2 \times \text{Holgura}_{\text{cm}}$ y $\text{Alto}_{\text{corte}} = \text{Alto}_{\text{diseño}} + 2 \times \text{Holgura}_{\text{cm}}$, o editarse libremente según el aro/recorte real.

### C-07 — Costos y precios por diseño para la cantidad cotizada
1. El sistema calcula costos y precios usando la cantidad capturada para cada diseño de la cotización; no genera listas de cantidades hipotéticas.
2. Una sola tabla muestra una fila por diseño con su cantidad, corridas, minutos de taller, **Costo Real unitario y total (Equilibrio)**, **Precio base unitario del Escenario Deseado**, **descuento máximo permitido para ese diseño**, **descuento aplicado**, y **precio final unitario y total**, con IVA cuando aplique.
3. El descuento general del pedido se limita al menor máximo disponible entre los diseños. Si el porcentaje solicitado excede ese límite, se ajusta al máximo permitido y la interfaz lo indica.

### C-08 — Estado de certeza de costos, financiamiento y advertencias
1. Cada renglón de gasto mensual y material incluye un campo `Estado` (`Confirmado`, `Estimado`, `Pendiente`) y una `Nota / Vigencia` opcional (ej. vigencia del financiamiento de máquina).
2. La validación de la cotización genera advertencias explícitas cuando:
   - Existen gastos o materiales activos en estado `Pendiente` (como aceite, agujas y mantenimiento con importe `$0.00`).
   - Se emplean parámetros marcados como `Estimado` (como el `%` de tiempo improductivo).
   - Hay materiales con consumo $> 0$ ausentes del catálogo o con contenido de presentación $\le 0$.
   - Los tramos de margen están incompletos, fuera de `[0, 100)` o traslapados.
   - Los impuestos personales no están provisionados (recordatorio interno).

### C-09 — IVA configurable por cotización
1. En Configuración General se define el porcentaje de IVA (`vat_rate_pct`, inicial `16.0%`) y si se activa por defecto.
2. En cada cotización existe un interruptor **"Agregar IVA"** (con porcentaje editable como excepción si se requiere) que calcula `subtotal`, `iva` y `total_con_iva`, reflejándolo tanto en pantalla como en los PDFs (cliente e interno).

### C-10 — Persistencia completa en SQLite sin reinyección de datos borrados
1. `configuracion_app` almacena gastos, metas (`min`, `desired`, escenario activo), capacidad, materiales, tramos de margen, holgura de pellón, merma de hilo, plantillas de costos directos e impuestos.
2. Si existe una configuración guardada en SQLite y el usuario dejó vacía alguna tabla opcional o puso `$0.00`, el sistema **no** reinyecta los renglones semilla del código.
3. Las categorías de diseño se administran como registros persistentes con código generado, edición, archivado y eliminación. Una categoría relacionada con diseños no se elimina definitivamente; se archiva para conservar sus códigos históricos.

### C-11 — Excepciones por cotización y aislamiento de snapshots históricos
1. El Cotizador trabaja sobre una **copia de trabajo propia de la cotización** inicializada desde la Configuración General vigente, permitiendo hacer excepciones puntuales para ese pedido (cabezales, simultaneidad, tiempos, metas, margen, costos directos, IVA) sin sobrescribir la Configuración General. Las cotizaciones nuevas toman la meta deseada como base de precio y usan la meta mínima para limitar descuentos.
2. Abrir una cotización desde el Historial restaura únicamente el contexto de esa cotización desde su snapshot y **nunca contamina** la Configuración General ni cotizaciones nuevas subsecuentes (`Nueva cotización` recarga siempre los valores vigentes de SQLite).

### C-12 — Motor de cálculo desacoplado de Streamlit
1. Toda la lógica de cálculo financiero, materiales, pellón, Wilcom, precios por diseño y cantidad, validaciones y armado de payload vive en `services/quote_calculations.py` operando sobre estructuras estándar de Python (con adaptadores opcionales para `pandas.DataFrame`), permitiendo su uso idéntico desde Streamlit, pruebas unitarias puras o herramientas de terminal conectadas a `cotizaciones.db`.

### C-13 — Modalidades de cotización: `Cotización Rápida (por tiempo)` y `Cotización Detallada`
1. Al elaborar una cotización, el usuario elige explícitamente entre dos modalidades (especificadas en [`specs/002-cotizacion-rapida-tiempo/spec.md`](../002-cotizacion-rapida-tiempo/spec.md)):
   - **Ambas modalidades** calculan el precio base comercial por tiempo: cada diseño toma el tramo de tarifa por minuto correspondiente exclusivamente a su propia cantidad de piezas iguales y calcula `Minutos_corrida × tarifa_tramo`. Margen y descuento son opcionales y aplican al precio del bordado. Ponchado (una vez por diseño) y otros costos directos por categoría (total del pedido) se agregan aparte y se muestran al cliente.
   - **`Cotización Rápida (por tiempo)`** exige los datos mínimos de trazabilidad (**Cliente**, **Fecha estimada de entrega** y, por diseño, **Categoría, Subcategoría, Nombre, Ancho/Alto mayores a cero, piezas iguales ≥ 1 y Tiempo de corrida `hh:mm:ss` > 0**). Se guarda como **`Costo real: Pendiente`** sin inventar costos internos parciales.
   - **`Cotización Detallada`** conserva el costeo interno de materiales y producción. Metas, cabezales y tiempos determinan el costo real y la rentabilidad, pero no sustituyen el precio comercial por tiempo. El cálculo de materiales no cambia.
   - **`Cotización Detallada`**: requiere y utiliza todos los parámetros técnicos del bordado (`C-02` a `C-08`: cabezales/corridas, preparación y tiempos manuales, hilos de Wilcom, corte de pellón y costos directos), guardándose desde el inicio con **`Costo real: Completo`**.
2. **Privacidad comercial estricta en ambas modalidades**: en el documento para el cliente (`PDF para cliente`) jamás se muestran tarifas por minuto, metas mensuales, costos de materiales, tiempos de taller, costos de equilibrio ni el estado interno del costeo; el cliente únicamente visualiza precios unitarios e importes de venta.

### C-14 — Completado diferido de Costo Real respetando el precio al cliente
1. Cualquier cotización guardada en modalidad `Cotización Rápida (por tiempo)` con **`Costo real: Pendiente`** puede abrirse posteriormente para capturar los datos técnicos faltantes de producción (cabezales y simultaneidad, preparación fija fuera de ciclo, tiempos manuales, consumos de hilo superior y bobina, corte de pellón y costos directos).
2. Al guardar ese completado técnico, **el precio unitario y el importe total cotizados originalmente al cliente permanecen congelados/respetados**, el sistema calcula para control interno el **Costo Real de Producción** y la utilidad/diferencia neta real frente al precio respetado (emitiendo alerta interna si el precio respetado quedara por debajo del costo de equilibrio o de la referencia mínima), y actualiza el estado de la cotización a **`Costo real: Completo`**.

### C-15 — Alineación M02 (2026-12-20): vigencia, imágenes, costos desde Compras y stack objetivo
1. **Vigencia e imágenes (`N-COT-06`, `N-COT-12`):** vigencia por defecto de **15 días** (configurable y ajustable por cotización) y hasta **3 imágenes de referencia** por línea (`.png`/`.jpg`, máx. `5 MB` c/u), almacenadas fuera de la BD con metadatos relacionales (`ADR-03`).
2. **Actualización automática desde Compras (`RF-COMP-07`, `R-07`):** cuando Compras confirma un cambio en el precio de un insumo, el costo base se actualiza automáticamente para nuevas cotizaciones (sin alterar emitidas); si la variación supera **`±15 %`**, se dispara alerta y se conserva el precio anterior en bitácora (`ADR-04`) para revertir fácil.
3. **Arquitectura objetivo (`ADR-01`, `ADR-06`, `ADR-07`, `ADR-08`):** las menciones a SQLite/Streamlit corresponden al sistema actual local. El motor de cálculo (`C-12`) permanecerá desacoplado de la UI y migrará al backend **Python (ej. FastAPI)** sobre **PostgreSQL** con frontend web adaptable para PC y celular.

---

## Caso de verificación numérica (`xv leslie.EMB` en `Cotización Detallada` con valores semilla)

Con $G = \$7,740$, $S = \$0$, $M_{\text{mín}} = \$40,000$, $M_{\text{des}} = \$60,000$, $C_{\text{mes}} = 12,480\text{ min}$ (26 días, 0% improductivo):
- $r_{\text{eq}} = \$0.62019231/\text{min}$, $r_{\text{mín}} = \$3.82532051/\text{min}$, $r_{\text{des}} = \$5.42788462/\text{min}$.
- Diseño `xv leslie.EMB`: `130.9 × 136.8 mm`, `0:11:55` ($11.916667\text{ min}$), `2` cabezales simultáneos, hilo superior `36.96 m` ($\$0.33264$), bobina `11.09 m` ($\$0.08472$), pellón corte `20 × 21 cm = 420 cm²` ($\$0.27000$) $\rightarrow C_{\text{mat/pza}} = \$0.687355$, preparación fija fuera de ciclo $= 15\text{ min}$, margen adicional $= 0\%$:
  - **1 pieza** ($1$ corrida, $26.9167\text{ min}$): Equilibrio **$\$17.38$** | Mínimo **$\$103.65$** | Deseado **$\$146.79$**.
  - **2 piezas** ($1$ corrida, $26.9167\text{ min}$): Equilibrio **$\$9.03$/pza** ($\$18.07$) | Mínimo **$\$52.17$/pza** ($\$104.34$) | Deseado **$\$73.74$/pza** ($\$147.48$).
  - **10 piezas** ($5$ corridas, $74.5833\text{ min}$): Equilibrio **$\$5.31$/pza** ($\$53.13$) | Mínimo **$\$29.22$/pza** ($\$292.18$) | Deseado **$\$41.17$/pza** ($\$411.70$).
