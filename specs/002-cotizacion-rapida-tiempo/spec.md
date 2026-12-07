# Feature Specification: Cotización rápida por tiempo, tramos de meta mensual y completado diferido de costo real

**Feature Branch**: `[002-cotizacion-rapida-tiempo]`

**Created**: 2026-12-07

**Status**: Draft

**Input**: User description: "Permitir elegir entre Cotización Rápida (por tiempo, usando tabla de tramos de meta mensual por cantidad de piezas iguales de cada diseño, con tiempo improductivo en 0% por defecto y datos mínimos de trazabilidad, quedando con Costo real: Pendiente y mostrando al cliente solo precios de venta) y Cotización Detallada (con todos los insumos, cabezales y tiempos para obtener Costo real: Completo), permitiendo completar después los datos faltantes de producción de una Cotización Rápida para conocer su costo y ganancia reales respetando el precio ya cotizado al cliente."

**Actualización de configuración inicial (2026-12-07)**: Para comparar las modalidades con el rango mensual aprobado, `Cotización Detallada` inicia con meta mínima de `$40,000` y meta deseada de `$60,000`. `Cotización Rápida` conserva sus cuatro metas y tarifas manuales por tramo (`$60,000/$5.00`, `$52,000/$4.50`, `$47,000/$4.00`, `$40,000/$3.50`). La jornada productiva sigue en `26` días al mes.

## Contexto y límites

Esta especificación amplía las capacidades comerciales del módulo de cotizaciones del negocio de bordados para cubrir dos situaciones reales de operación: responder con rapidez al cliente usando una tarifa por minuto escalonada según el volumen de piezas iguales de cada diseño, y obtener la radiografía completa del costo real de producción sin inventar cifras cuando aún faltan datos técnicos del bordado.

Complementa `specs/cotizador/spec.md` y mantiene intactos los contratos de historial, aceptación y creación posterior de pedidos definidos en `specs/pedidos/spec.md` (`Q-01` a `Q-05`) y `specs/001-finanzas-ventas/spec.md`. En ambas modalidades de cotización la información interna de costos, tarifas por minuto, metas mensuales, gastos del local y materiales es estrictamente privada para el negocio; el cliente únicamente recibe precios unitarios e importes totales de venta.

Quedan fuera de este alcance la creación o gestión de pedidos derivados, cobros, inventario de almacén y cualquier cambio en los procesos posteriores a la cotización.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Elaborar una Cotización Rápida por tiempo con trazabilidad mínima (Priority: P1)

Cuando un cliente solicita precio rápido en mostrador o por mensajería, el personal elige la modalidad **Cotización Rápida (por tiempo)**, captura solo los datos mínimos de trazabilidad (cliente, fecha estimada de entrega y, por cada diseño, su clasificación, nombre, medidas, cantidad de piezas iguales y tiempo de corrida del bordado), obtiene de inmediato el precio de venta aplicando el tramo correspondiente a la cantidad de cada diseño, guarda la cotización con estado interno `Costo real: Pendiente` y descarga el documento para el cliente sin exponer costos internos.

**Why this priority**: Permite atender cotizaciones urgentes en segundos con los precios por minuto acordados para cada tramo, sin frenar la venta por falta de datos detallados de producción ni fabricar costos reales incompletos.

**Independent Test**: Crear una Cotización Rápida con dos diseños de distinta cantidad (por ejemplo, 1 pieza del diseño A y 15 piezas del diseño B), verificar que cada diseño aplica la tarifa por minuto de su propio tramo, que el documento del cliente solo contiene precios de venta y medidas, y que la cotización guardada registra `Costo real: Pendiente`.

**Acceptance Scenarios**:

1. **Given** que el usuario inicia una cotización en modalidad `Cotización Rápida (por tiempo)`, **When** captura cliente, clasificación, nombre, ancho, alto, cantidad de piezas iguales y tiempo de corrida mayor a cero para un diseño, **Then** el sistema selecciona automáticamente el tramo aplicable a esa cantidad de piezas, calcula el precio de venta por tiempo y habilita el guardado sin exigir hilos, pellón ni tiempos manuales de preparación.
2. **Given** una Cotización Rápida con dos diseños diferentes (por ejemplo, 5 piezas del primer diseño y 50 piezas del segundo), **When** se calculan los precios por línea, **Then** el primer diseño aplica la tarifa del tramo `2–11` y el segundo diseño aplica la tarifa del tramo `50+`, sin sumar las cantidades de diseños distintos para cambiar de tramo.
3. **Given** una Cotización Rápida guardada sin datos completos de producción, **When** el usuario consulta la cotización o el Historial, **Then** el registro muestra explícitamente `Costo real: Pendiente` y no presenta un costo de producción parcial como si fuera definitivo.
4. **Given** cualquier cotización generada para el cliente, **When** se emite su documento comercial, **Then** el cliente solo visualiza datos comerciales (folio, cliente, fechas, código/nombre/medidas/piezas del diseño, precio unitario, descuento/IVA aplicables y total) sin tarifas por minuto, metas, materiales ni costos internos.

---

### User Story 2 - Completar posteriormente el costo real respetando el precio ofrecido al cliente (Priority: P1)

Después de haber entregado una Cotización Rápida al cliente, el responsable del negocio abre esa cotización con `Costo real: Pendiente`, captura los datos técnicos faltantes de producción (cabezales utilizados y simultaneidad, tiempos de preparación y trabajo manual, consumos de hilo superior y bobina, corte de pellón y cargos directos aplicables) y guarda el costeo interno para conocer su costo real de producción y su ganancia neta real sin alterar el precio unitario ni el total ofrecido originalmente al cliente.

**Why this priority**: El negocio necesita conocer siempre sus costos reales y rentabilidad verdadera para tomar decisiones, aun cuando el precio comercial se haya pactado previamente mediante cotización rápida.

**Independent Test**: Abrir una Cotización Rápida guardada con `Costo real: Pendiente` y un total al cliente fijo, completar todos los datos técnicos de producción y comprobar que el total del cliente permanece idéntico, que se calculan el costo real de equilibrio y el margen/ganancia real interna, y que el estado cambia a `Costo real: Completo`.

**Acceptance Scenarios**:

1. **Given** una Cotización Rápida guardada con `Costo real: Pendiente` y un precio de venta ya calculado, **When** el usuario selecciona completar su costeo real e ingresa los insumos, cabezales y tiempos reales del bordado, **Then** el precio unitario y el total de venta al cliente se conservan sin cambio y el sistema calcula internamente el costo real de producción y la utilidad resultante.
2. **Given** que todos los datos requeridos para el costeo real han sido completados y guardados en esa cotización, **When** el usuario consulta la vista interna, el documento interno o el Historial, **Then** el estado de costeo figura como `Costo real: Completo` y muestra la comparación entre el precio respetado al cliente y el costo real de producción.
3. **Given** que al completar el costo real resulta que el costo de producción supera el precio respetado al cliente (o cae debajo de la meta mínima de referencia), **When** el usuario revisa la cotización internamente, **Then** el sistema muestra una advertencia interna clara de rentabilidad sin modificar por sí solo el precio comprometido con el cliente.

---

### User Story 3 - Elegir Cotización Detallada desde el inicio (Priority: P2)

Cuando el usuario dispone desde el primer momento de todos los parámetros técnicos del bordado y desea cotizar con el desglose completo de producción, elige la modalidad **Cotización Detallada**, captura los insumos, cabezales, corridas y tiempos completos, y obtiene en un solo paso el precio al cliente junto con el estado `Costo real: Completo`.

**Why this priority**: Conserva íntegra la capacidad del primer cotizador para trabajos donde se desea calcular precio y costo real completo antes de enviar la propuesta al cliente.

**Independent Test**: Crear una cotización en modalidad `Cotización Detallada` con todos sus parámetros técnicos y verificar que reproduce los cálculos vigentes de corridas, materiales y escenarios, guardándose directamente con `Costo real: Completo`.

**Acceptance Scenarios**:

1. **Given** que el usuario inicia una nueva cotización, **When** selecciona `Cotización Detallada`, **Then** dispone de todos los campos técnicos de cabezales, tiempos manuales, hilos, corte de pellón y costos directos, y al guardar la cotización queda registrada desde el inicio con `Costo real: Completo`.

---

### User Story 4 - Configurar la tabla de tramos de meta mensual y tiempo improductivo base (Priority: P2)

El titular configura y ajusta en los parámetros generales del negocio la tabla de tramos de piezas iguales y sus metas libres mensuales (así como la opción de redondear o fijar la tarifa por minuto de cada tramo) junto con la jornada laboral y el porcentaje de tiempo improductivo (iniciando en `0%` por defecto), sin tener valores fijos en el sistema y sin afectar cotizaciones históricas ya guardadas.

**Why this priority**: Permite ajustar las metas y tarifas cuando cambien las condiciones del negocio, conservando como valores iniciales los precios acordados y permitiendo usar tarifas calculadas cuando se decida.

**Independent Test**: Modificar en la configuración una meta de tramo o el porcentaje de tiempo improductivo, verificar que las nuevas Cotizaciones Rápidas usan las nuevas tarifas por minuto y que una cotización guardada previamente conserva intactas las tarifas de su propio registro histórico.

**Acceptance Scenarios**:

1. **Given** una instalación con configuración inicial, **When** se consultan los parámetros de capacidad y tramos por tiempo, **Then** el tiempo improductivo por defecto es `0%`, la jornada es de `26` días (`12,480` minutos/mes) y existen los cuatro tramos semilla editables con metas `1` pieza → `$60,000`, `2–11` → `$52,000`, `12–49` → `$47,000`, `50+` → `$40,000` y tarifas manuales iniciales `$5.00`, `$4.50`, `$4.00` y `$3.50/min`, respectivamente.
2. **Given** los gastos fijos activos del taller, la jornada mensual y el porcentaje de tiempo improductivo configurados, **When** se calcula la tarifa por minuto de cada tramo, **Then** cada tramo refleja `(Meta mensual del tramo + Gastos mensuales activos + Sueldo de operador externo) / Minutos productivos mensuales`, permitiendo opcionalmente definir una tarifa por minuto redondeada o fija para ese tramo.
3. **Given** una cotización ya guardada en el Historial, **When** posteriormente cambian las metas, tramos o gastos en la configuración general, **Then** abrir la cotización histórica restaura exactamente la modalidad, tarifas, precios y estado de costeo guardados en su momento.

---

### Edge Cases

- **Tramos incompletos, con huecos o traslapados en Configuración**: el sistema debe validar que los tramos de piezas cubran desde `1` pieza en adelante sin huecos ni traslapes y rechazar o advertir configuraciones inválidas antes de guardarlas.
- **Tiempo de corrida en cero en Cotización Rápida**: no se permite guardar una Cotización Rápida si algún diseño tiene tiempo de corrida igual a `0:00:00`, indicando explícitamente qué diseño requiere tiempo de bordado.
- **Cambio de modalidad antes de guardar por primera vez**: si el usuario alterna entre `Cotización Rápida` y `Cotización Detallada` mientras elabora un borrador no guardado, se conservan los datos comunes ya capturados (cliente, diseños, medidas, piezas y tiempo de corrida) y se recalcula el borrador según la modalidad activa.
- **Edición comercial explícita vs. completado de costo real**: cuando el usuario entra a completar el costo real de una Cotización Rápida ya guardada, el precio del cliente permanece bloqueado por defecto; solo si el usuario desbloquea expresamente la edición comercial para actualizar la propuesta antes de entregarla se recalculará el precio al cliente.
- **Cotizaciones históricas previas a esta funcionalidad**: toda cotización guardada con anterioridad que ya contenga su desglose completo se interpreta como `Cotización Detallada` con `Costo real: Completo`, sin perder compatibilidad.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: El sistema MUST permitir al usuario elegir al elaborar una cotización entre dos modalidades explícitas: `Cotización Rápida (por tiempo)` y `Cotización Detallada`.
- **FR-002**: Todos los parámetros de la tabla de tramos por tiempo (rango `desde piezas`, `hasta piezas` o abierto, `meta mensual libre`, modo de tarifa `calculada` o `manual/redondeada` y valor de tarifa) MUST ser editables por el usuario y persistirse en la configuración del negocio sin valores fijos inamovibles.
- **FR-003**: La configuración inicial semilla MUST incluir jornada de `8` horas por día y `26` días por mes, un porcentaje de tiempo improductivo de `0%` (editable) y los cuatro tramos de referencia por piezas iguales: `1` pieza (`$60,000.00`, `$5.00/min` manual), `2–11` piezas (`$52,000.00`, `$4.50/min` manual), `12–49` piezas (`$47,000.00`, `$4.00/min` manual) y `50+` piezas (`$40,000.00`, `$3.50/min` manual). Las tarifas manuales iniciales corresponden a los valores redondeados de la hoja `costos por modelo` del archivo `cotizaciones de bordados.xlsx` y se conservan por ahora aunque se modifique la jornada; el modo calculado permanece disponible como alternativa editable.
- **FR-004**: Para cada tramo en modo calculado, el sistema MUST determinar su tarifa por minuto dividiendo `(Meta mensual del tramo + Gastos mensuales activos + Sueldo mensual de operador externo)` entre los minutos productivos mensuales configurados del taller.
- **FR-005**: En `Cotización Rápida (por tiempo)`, el sistema MUST determinar el tramo aplicable de cada línea usando exclusivamente la cantidad de piezas iguales de ese diseño individual, sin acumular cantidades entre diseños diferentes de la misma cotización.
- **FR-006**: En `Cotización Rápida (por tiempo)`, el sistema MUST calcular el precio base unitario de cada diseño multiplicando los minutos de corrida del diseño por la tarifa por minuto aplicable a su tramo (incorporando cargos directos adicionales únicamente si el usuario activa alguno en la cotización), aplicando sobre ello las reglas vigentes de margen adicional opcional, descuento opcional e IVA cuando se activen.
- **FR-007**: En `Cotización Rápida (por tiempo)`, los únicos datos obligatorios para permitir el guardado y la generación del documento comercial MUST ser: identificación válida del cliente, fecha estimada de entrega y, por cada diseño, categoría, subcategoría, nombre, ancho mayor a cero, alto mayor a cero, cantidad entera mayor o igual a `1` y tiempo de corrida mayor a cero.
- **FR-008**: Toda cotización guardada MUST registrar explícitamente su modalidad (`Rápida` o `Detallada`) y su estado de costeo interno (`Costo real: Pendiente` o `Costo real: Completo`), visibles en el Historial, en la pantalla interna de cotización y en el documento de control interno.
- **FR-009**: Cuando se guarda una `Cotización Rápida (por tiempo)` sin haber completado los parámetros técnicos de producción, el sistema MUST asignarle `Costo real: Pendiente` y MUST NOT presentar un costo real de producción estimado o incompleto como costo real definitivo.
- **FR-010**: El sistema MUST permitir abrir cualquier cotización con `Costo real: Pendiente` en modo de completado de costo real para capturar los datos técnicos faltantes de producción (cabezales usados y simultaneidad, preparación fija fuera de ciclo, trabajo manual fuera/dentro de ciclo, consumos de hilo superior y bobina, corte de pellón y costos directos).
- **FR-011**: Al guardar el completado de costo real sobre una `Cotización Rápida`, el sistema MUST conservar intactos el precio unitario y el importe total cotizados originalmente al cliente, calcular el costo real de producción y la ganancia/diferencia neta real para uso interno, y cambiar el estado de costeo a `Costo real: Completo`.
- **FR-012**: Si al completar el costo real de una `Cotización Rápida` el precio respetado al cliente resulta inferior al costo real de equilibrio (o a la referencia mínima interna configurada), el sistema MUST emitir una alerta interna visible en pantalla y en el documento interno sin modificar el precio del cliente.
- **FR-013**: En ambas modalidades (`Cotización Rápida` y `Cotización Detallada`), el documento comercial para el cliente MUST ocultar cualquier dato de costos internos, tarifas por minuto, metas mensuales, desglose de materiales, tiempos de taller y estado interno del costeo.
- **FR-014**: Cada cotización guardada MUST almacenar en su registro histórico inmutable (snapshot) la modalidad utilizada, la tabla de tramos/tarifas vigente en ese momento, el estado de costeo y, cuando exista un precio congelado al completar costo real, tanto el precio comercial respetado como el desglose técnico completado.
- **FR-015**: Las cotizaciones existentes previas a esta ampliación MUST seguir abriéndose sin pérdida de información, reconociéndose automáticamente como `Cotización Detallada` con `Costo real: Completo`.

### Key Entities

- **Modalidad de Cotización**: tipo elegido para elaborar la propuesta (`Cotización Rápida por tiempo` o `Cotización Detallada`), conservado en el registro de la cotización.
- **Tramo de Tarifa por Tiempo**: regla configurable definida por rango de piezas iguales (`desde`, `hasta`), meta libre mensual objetivo, tarifa por minuto calculada y tarifa por minuto opcionalmente fijada/redondeada.
- **Estado de Costeo Real**: indicador interno de completitud de costos de producción de una cotización (`Costo real: Pendiente` cuando solo se cotizó comercialmente por tiempo; `Costo real: Completo` cuando cuenta con todos los parámetros de producción).
- **Snapshot de Cotización con Precio Respetado**: registro histórico que conserva separados el precio comercial ofrecido al cliente y el cálculo interno de costo real cuando éste se completa con posterioridad.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Un usuario puede capturar, guardar y generar el documento comercial para el cliente de una `Cotización Rápida (por tiempo)` de un diseño en menos de 1 minuto ingresando únicamente los datos mínimos de trazabilidad.
- **SC-002**: En el 100% de las cotizaciones con múltiples diseños distintos en modalidad rápida, cada diseño recibe la tarifa por minuto correspondiente exclusivamente a su propia cantidad de piezas iguales.
- **SC-003**: En el 100% de los documentos comerciales generados para el cliente (en ambas modalidades), aparecen 0 referencias a costos internos, materiales, tarifas por minuto, metas mensuales o estado de costeo.
- **SC-004**: En el 100% de las Cotizaciones Rápidas cuyo costo real se completa posteriormente, la variación entre el precio total ofrecido originalmente al cliente y el precio comercial conservado tras guardar el costeo real es exactamente `$0.00`.
- **SC-005**: El 100% de las cotizaciones históricas previas y nuevas restauran sus precios, modalidad y estado de costeo originales aunque se modifiquen posteriormente las metas, gastos o tramos en la configuración general.

## Assumptions

- Los gastos fijos mensuales del taller, la jornada (horas por día y días por mes) y el catálogo de materiales son únicos para todo el negocio y alimentan tanto la `Cotización Rápida (por tiempo)` como la `Cotización Detallada`.
- Para considerar completado el costo real de una `Cotización Rápida`, el usuario revisa y confirma explícitamente la sección de datos técnicos de producción de cada diseño (pudiendo dejar en cero aquellos conceptos que genuinamente no apliquen en ese trabajo, como minutos manuales adicionales o cargos extra).
- Las reglas vigentes de eliminación, historial y futura aceptación o creación de pedidos aplican por igual a cotizaciones rápidas y detalladas.
