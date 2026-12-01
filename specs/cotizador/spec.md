# Especificación: modelo de cotización de bordados, capacidad, materiales y tabulador por volumen

- **Estado:** Aprobada para implementación (1 de diciembre de 2026).
- **Alcance:** definir las reglas financieras, operativas, de configuración y de interfaz del módulo Cotizador y su motor de cálculo compartido sobre SQLite.
- **Relación con otras especificaciones:** complementa [`specs/pedidos/spec.md`](../pedidos/spec.md) respetando sus contratos de snapshots (`Q-01` a `Q-05`, `NFR-01`, `NFR-04`, `NFR-05`).

## Principio rector

**Ningún valor propio del negocio debe quedar fijo en el código.** Todos los gastos, metas, horarios, días trabajados, porcentaje de tiempo improductivo, cabezales, materiales, presentaciones, mermas, holguras de corte, tramos de margen, cantidades del tabulador, categorías de diseño, plantillas de costos directos e impuestos deben ser editables desde la aplicación y persistirse en `cotizaciones.db`. Los datos incluidos en este documento son únicamente **datos semilla iniciales** para análisis y arranque.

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
  - Escenario Mínimo: `$35,000.00`
  - Escenario Deseado: `$47,000.00`
- **Jornada base**: `8` horas/día, `26` días/mes (`12,480` minutos brutos/mes).
- **Materiales directos**:
  - Hilo superior: `$45.00` por `5,000 m` (`$0.009000/m`).
  - Hilo de bobina: `$220.00` por `144 bobinas × 200 m = 28,800 m` (`$0.00763889/m`).
  - Pellón: `$900.00` por rollo de `100 m × 1.4 m = 1,400,000 cm²` (`140 m²`, `$0.000642857/cm²`).

### 2. Datos estimados / provisionales (marcados explícitamente como `Estimado`)
- **Tiempo improductivo mensual**: `10%` provisional $\rightarrow$ `11,232` minutos productivos mensuales.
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
   *(Además permite elegir cuál escenario rige el precio cotizado al cliente o capturar una meta personalizada).*
2. **Margen adicional general opcional (porcentaje entero, desactivado por defecto)**:
   - Cuando está activado con un entero $M \ge 0$, se aplica como recargo directo parejo a todos los diseños y a todas las cantidades del tabulador:
     $$\text{Importe antes de descuento} = \text{Base} \times \left(1 + \frac{M}{100}\right)$$
3. **Descuento general opcional (porcentaje entero, desactivado por defecto)**:
   - Cuando está activado con un entero $D \in [0, 99]$, se aplica parejo a todos los diseños y a todas las cantidades del tabulador:
     $$\text{Descuento} = \text{Importe antes de descuento} \times \frac{D}{100}, \qquad \text{Subtotal neto} = \text{Importe antes de descuento} - \text{Descuento}$$
   - En el PDF del cliente se desglosan el subtotal antes de descuento, el descuento otorgado ($D\%$) y el total; y en la validación interna se advierte si el descuento reduce el precio neto por debajo del costo real de equilibrio.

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

### C-07 — Tabulador automático de costos y precios por cantidad
1. Para cada diseño de la cotización, el sistema calcula y muestra una tabla comparativa para una lista configurable de cantidades (ej. `1, 2, 3, 4, 6, 10, 12, 24, 50, 100` piezas, incluyendo siempre la cantidad cotizada actual $Q$).
2. Cada fila del tabulador muestra: Piezas, Corridas, Minutos de taller, **Costo Real unitario y total (Equilibrio)**, **Precio unitario y total Escenario Mínimo**, **Precio unitario y total Escenario Deseado**, y precio con IVA cuando aplique.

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
1. `configuracion_app` almacena gastos, metas (`min`, `desired`, escenario activo), capacidad, materiales, tramos de margen, cantidades del tabulador, holgura de pellón, merma de hilo, categorías de diseño, plantillas de costos directos e impuestos.
2. Si existe una configuración guardada en SQLite y el usuario dejó vacía alguna tabla opcional o puso `$0.00`, el sistema **no** reinyecta los renglones semilla del código.

### C-11 — Excepciones por cotización y aislamiento de snapshots históricos
1. El Cotizador trabaja sobre una **copia de trabajo propia de la cotización** inicializada desde la Configuración General vigente, permitiendo hacer excepciones puntuales para ese pedido (cabezales, simultaneidad, tiempos, escenario, margen, costos directos, IVA) sin sobrescribir la Configuración General.
2. Abrir una cotización desde el Historial restaura únicamente el contexto de esa cotización desde su snapshot y **nunca contamina** la Configuración General ni cotizaciones nuevas subsecuentes (`Nueva cotización` recarga siempre los valores vigentes de SQLite).

### C-12 — Motor de cálculo desacoplado de Streamlit
1. Toda la lógica de cálculo financiero, materiales, pellón, Wilcom, tabulador por volumen, validaciones y armado de payload vive en `services/quote_calculations.py` operando sobre estructuras estándar de Python (con adaptadores opcionales para `pandas.DataFrame`), permitiendo su uso idéntico desde Streamlit, pruebas unitarias puras o herramientas de terminal conectadas a `cotizaciones.db`.

---

## Caso de verificación numérica (`xv leslie.EMB`)

Con $G = \$7,740$, $S = \$0$, $M_{\text{mín}} = \$35,000$, $M_{\text{des}} = \$47,000$, $C_{\text{mes}} = 11,232\text{ min}$:
- $r_{\text{eq}} = \$0.68910256/\text{min}$, $r_{\text{mín}} = \$3.80519943/\text{min}$, $r_{\text{des}} = \$4.87357550/\text{min}$.
- Diseño `xv leslie.EMB`: `130.9 × 136.8 mm`, `0:11:55` ($11.916667\text{ min}$), `2` cabezales simultáneos, hilo superior `36.96 m` ($\$0.33264$), bobina `11.09 m` ($\$0.08472$), pellón corte `20 × 21 cm = 420 cm²` ($\$0.27000$) $\rightarrow C_{\text{mat/pza}} = \$0.687355$, preparación fija fuera de ciclo $= 15\text{ min}$, margen adicional $= 0\%$:
  - **1 pieza** ($1$ corrida, $26.9167\text{ min}$): Equilibrio **$\$19.24$** | Mínimo **$\$103.11$** | Deseado **$\$131.87$**.
  - **2 piezas** ($1$ corrida, $26.9167\text{ min}$): Equilibrio **$\$9.96$/pza** ($\$19.92$) | Mínimo **$\$51.90$/pza** ($\$103.80$) | Deseado **$\$66.28$/pza** ($\$132.56$).
  - **10 piezas** ($5$ corridas, $74.5833\text{ min}$): Equilibrio **$\$5.83$/pza** ($\$58.27$) | Mínimo **$\$29.07$/pza** ($\$290.68$) | Deseado **$\$37.04$/pza** ($\$370.36$).
