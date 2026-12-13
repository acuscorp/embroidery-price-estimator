# Propuesta de ampliación — Requisitos y soluciones del área Cotizaciones

**Proyecto:** Sistema integral de gestión del negocio de bordados  
**Área:** Cotizaciones  
**Documento base:** [CL02.01.01_NECESIDADES_Y_REQUISITOS.md](./CL02.01.01_NECESIDADES_Y_REQUISITOS.md)  
**Estado:** Borrador para revisión. Ninguna propuesta nueva de este documento se considera aprobada.

## Propósito y reglas de lectura

Este documento complementa el registro de necesidades existente. Propone requisitos funcionales (RF), requisitos no funcionales (RNF) y alternativas de solución e implementación para las 14 necesidades identificadas.

- Los requisitos y decisiones ya validados en el documento base se conservan como antecedentes; las adiciones aquí propuestas requieren revisión.
- Los RNF se redactan como objetivos verificables cuando es posible. Los valores cuantitativos de rendimiento, disponibilidad, retención y capacidad quedan pendientes de acordar; no se inventan umbrales.
- La implementación describe opciones técnicas de alto nivel, no una arquitectura aprobada ni instrucciones para comenzar a programar.
- Las propuestas nuevas no se consideran decisiones aceptadas.
- Las reglas de negocio deben aplicarse en el servidor o componente de dominio que controle la operación, no únicamente en la interfaz.

## N-COT-01 — Identificación de cada cotización mediante un folio

### Requisitos funcionales propuestos
- **RF-COT-01.4:** El sistema deberá asignar el folio al registrar una nueva cotización, sin requerir que el usuario lo capture manualmente.
- **RF-COT-01.5:** El sistema deberá permitir localizar una cotización por su folio.
- **RF-COT-01.6:** El sistema deberá conservar en cada cotización los datos del cliente tal como estaban al momento de crearla. Si se requiere modificar esos datos para una nueva propuesta, deberá generarse una nueva cotización.

### Requisitos no funcionales propuestos
- **RNF-COT-01.3 — Unicidad concurrente:** La generación del folio deberá evitar duplicados incluso cuando se registren cotizaciones simultáneamente.
- **RNF-COT-01.4 — Integridad:** La unicidad deberá estar protegida por una restricción persistente, no depender solamente de una comprobación previa en la interfaz.
- **RNF-COT-01.5 — Legibilidad:** El folio deberá respetar un formato uniforme y ser legible en pantalla y documentos.

### Posible solución
Conservar el formato acordado en el documento base y generar automáticamente el consecutivo dentro del ámbito definido por el negocio. La unicidad global del folio prevalece sobre la facilidad de generación.

### Propuesta de implementación
- Mantener un identificador interno inmutable para la cotización, independiente del folio visible.
- Generar el folio en una operación transaccional y respaldarlo con una restricción de unicidad en persistencia.
- Definir explícitamente el ámbito del consecutivo (por fecha, sucursal u otro criterio) y el comportamiento ante cambios de iniciales o correcciones.
- No reutilizar folios cancelados ni eliminados lógicamente, salvo que el negocio defina otra política.
- **Pendiente:** confirmar si las iniciales se derivan del nombre actual del cliente o se congelan al crear la cotización, y cómo se corrige un folio mal formado.

## N-COT-02 — Registrar la información del diseño necesaria para calcular costos

### Requisitos funcionales acordados
- **RF-COT-02.1:** El sistema deberá permitir asociar a cada pedido incluido en una cotización el diseño correspondiente.
- **RF-COT-02.2:** El sistema deberá permitir registrar las características del trabajo que sean necesarias para calcular su costo de elaboración.
- **RF-COT-02.3:** El sistema deberá disponer de la información necesaria para obtener el costo de cada pedido y el total de la cotización.
- **RF-COT-02.4:** Mientras no exista una integración con el área de diseño, el sistema deberá permitir capturar manualmente los datos técnicos necesarios para identificar el trabajo y calcular su costo. Estos datos tendrán carácter provisional hasta que el área de diseño proporcione la información correspondiente.
- **RF-COT-02.5:** El sistema deberá permitir registrar la información técnica y el tiempo estimado de elaboración que proporcione el área de diseño para cada trabajo.
- **RF-COT-02.6:** El sistema deberá mantener relacionada la solicitud enviada a diseño y la información que este área devuelva con el pedido y la cotización correspondientes.

### Requisitos funcionales adicionales propuestos, pendientes de validación
- **RF-COT-02.7:** El sistema deberá permitir distinguir los datos capturados manualmente de los proporcionados por el área de diseño. La procedencia deberá reflejar si la información fue capturada provisionalmente en cotizaciones o devuelta por diseño; no se presupone una importación desde herramientas externas.
- **RF-COT-02.8:** El sistema deberá indicar qué datos requeridos faltan para efectuar un cálculo, en lugar de presentar un resultado como definitivo.
- **RF-COT-02.9:** El sistema deberá mantener asociados los datos específicos utilizados en cada cálculo con la partida de cotización correspondiente.

### Requisitos no funcionales acordados
- **RNF-COT-02.1:** La información registrada deberá ser consistente y estar relacionada con el pedido y diseño correspondientes.
- **RNF-COT-02.2:** La información deberá conservarse y estar disponible para su consulta mientras la cotización exista.
- **RNF-COT-02.3 — Trazabilidad:** Deberá ser posible identificar la solicitud de diseño y relacionar su respuesta con el trabajo para el que fue solicitada.

### Requisitos no funcionales adicionales propuestos, pendientes de validación
- **RNF-COT-02.4 — Validación:** Los datos deberán validarse conforme a su tipo, unidad y rango permitido antes de utilizarlos en cálculos.
- **RNF-COT-02.5 — Consistencia de unidades:** Las unidades y convenciones de los datos técnicos deberán ser uniformes o convertirse explícitamente.
- **RNF-COT-02.6 — Evolución:** La estructura de datos deberá permitir incorporar nuevas características de diseño sin invalidar cotizaciones históricas.

### Posible solución
Modelar cada trabajo como una partida de cotización vinculada a un diseño y a sus parámetros técnicos. Mantener diferenciados los datos técnicos del diseño y los datos comerciales del pedido.

### Opción de implementación seleccionada para el flujo funcional
Utilizar solicitudes de diseño asociadas a cada trabajo y administrarlas mediante una cola de pendientes:
1. Cotizaciones crea una solicitud vinculada al pedido, al trabajo y a la cotización.
2. La solicitud queda pendiente para que el área de diseño la consulte y atienda.
3. Diseño registra las características técnicas y el tiempo estimado de elaboración.
4. La solicitud pasa por los estados **pendiente**, **en proceso** y **completada**.
5. Cotizaciones recupera la respuesta y utiliza la información para calcular el costo del trabajo.

Esta opción permite que diseño atienda las solicitudes de manera independiente y que cotizaciones consulte el resultado cuando esté disponible.

**Pendiente de decisión:** La tecnología de comunicación entre las áreas (API, eventos, interfaz compartida u otra alternativa). La selección de la cola de pendientes es una definición del flujo funcional, no una decisión arquitectónica sobre dicha tecnología.

### Otras consideraciones de implementación pendientes
- Definir los datos técnicos y las unidades requeridas por tipo de trabajo.
- Definir qué datos son obligatorios para realizar cada cálculo y cuáles permiten únicamente una estimación.
- Definir cómo se manejarán las correcciones o actualizaciones de una respuesta de diseño y su efecto en cálculos ya realizados.
- Definir la tecnología de persistencia y comunicación sin asumir que diseño y cotizaciones deban ser servicios o bases de datos separados.
## N-COT-03 — Mostrar los costos por pedido y el total de la cotización

### Requisitos funcionales propuestos
- **RF-COT-03.5:** El sistema deberá actualizar los importes derivados cuando cambien cantidades, partidas o parámetros que afecten el cálculo.
- **RF-COT-03.6:** El sistema deberá permitir consultar el detalle que explica el importe de cada partida, de acuerdo con los permisos del usuario.
- **RF-COT-03.7:** El sistema deberá identificar la moneda utilizada en los importes.
- **RF-COT-03.8:** El sistema deberá aplicar las reglas de redondeo definidas por el negocio de forma uniforme.

### Requisitos no funcionales propuestos
- **RNF-COT-03.3 — Exactitud:** Los cálculos monetarios deberán utilizar representación decimal adecuada y evitar errores derivados de aritmética binaria de punto flotante.
- **RNF-COT-03.4 — Reproducibilidad:** Con los mismos datos de entrada, reglas y versión de cálculo, el sistema deberá producir el mismo resultado.
- **RNF-COT-03.5 — Claridad:** La vista deberá distinguir importes por partida, subtotales, ajustes e importe total, cuando existan.

### Posible solución
Calcular los importes por partida y obtener el total mediante una regla centralizada. La presentación comercial y la interna podrán mostrar distintos niveles de detalle, sin mantener cálculos independientes.

### Propuesta de implementación
- Encapsular las reglas de cálculo monetario en un componente de dominio o servicio de aplicación compartido.
- Definir moneda, precisión y momento de redondeo; no redondear de forma diferente en pantalla y PDF.
- Conservar el resultado y los datos de entrada usados para generar una cotización emitida.
- **Pendiente:** impuestos, descuentos, anticipos, cargos adicionales y política de redondeo, si aplican.

## N-COT-04 — Elaborar una precotización cuando el diseño aún no está definido

### Requisitos funcionales propuestos
- **RF-COT-04.7:** El sistema deberá identificar los datos estimados y los datos confirmados de una precotización.
- **RF-COT-04.8:** El sistema deberá permitir actualizar la estimación cuando se disponga de información técnica más precisa.
- **RF-COT-04.9:** El sistema deberá permitir consultar qué información falta para convertir la precotización en definitiva.
- **RF-COT-04.10:** El sistema deberá conservar la estimación comunicada originalmente al cliente, aunque posteriormente se actualice.

### Requisitos no funcionales propuestos
- **RNF-COT-04.2 — Transparencia:** Los valores estimados deberán distinguirse de los confirmados en vistas y documentos.
- **RNF-COT-04.3 — Integridad histórica:** La actualización de una estimación no deberá sobrescribir la evidencia de lo que se comunicó anteriormente.
- **RNF-COT-04.4 — Usabilidad:** El usuario deberá poder reconocer los datos faltantes para completar la cotización sin interpretar mensajes ambiguos.

### Posible solución
Mantener la cotización preliminar dentro del mismo ciclo de vida de la cotización, diferenciando los datos estimados de los confirmados y conservando el documento o versión comunicada.

### Propuesta de implementación
- Reutilizar el tipo preliminar/definitiva establecido en N-COT-08.
- Asociar a cada cálculo una clasificación de origen o estado de confirmación de sus datos.
- Proporcionar una validación de completitud previa a la conversión.
- Registrar cada emisión al cliente como una versión inmutable de la propuesta.
- **Pendiente:** resolver las omisiones OM-COT-01, OM-COT-02, OM-COT-04 y OM-COT-05 del documento base.

## N-COT-05 — Comunicar al cliente el costo de la propuesta

### Requisitos funcionales propuestos
- **RF-COT-05.2:** El sistema deberá permitir generar nuevamente el documento entregable a partir de una versión concreta de la cotización.
- **RF-COT-05.3:** El sistema deberá permitir consultar cuándo se generó cada documento entregable y a qué versión corresponde.
- **RF-COT-05.4:** El sistema deberá excluir del documento para el cliente los datos internos de costos, márgenes y parámetros confidenciales.
- **RF-COT-05.5:** El sistema deberá incluir las condiciones comerciales vigentes para la versión emitida.

### Requisitos no funcionales propuestos
- **RNF-COT-05.2 — Confidencialidad:** El documento del cliente no deberá exponer información interna, incluso si se genera desde una cotización que sí contiene esos datos.
- **RNF-COT-05.3 — Fidelidad:** El documento generado deberá representar los datos y precios de la versión seleccionada, no los valores actuales de una cotización modificada posteriormente.
- **RNF-COT-05.4 — Compatibilidad:** El archivo deberá poder abrirse en lectores PDF comunes.
- **RNF-COT-05.5 — Legibilidad:** El documento deberá conservar una presentación legible en pantalla e impresión.

### Posible solución
Separar la proyección de datos para cliente de la vista interna. Generar el PDF a partir de una versión específica, con una plantilla comercial.

### Propuesta de implementación
- Crear un modelo de lectura o DTO exclusivo para el documento del cliente, con lista permitida de campos; evitar ocultar campos confidenciales mediante CSS o configuración visual.
- Generar PDF desde esa proyección y asociarlo con el identificador de versión emitida.
- Probar automáticamente que el documento no incluya campos internos.
- Almacenar el archivo generado o garantizar que pueda reproducirse exactamente a partir de datos versionados y una plantilla identificada.
- **Pendiente:** definir política de almacenamiento, acceso, descarga y conservación de documentos.

## N-COT-06 — Vigencia y respeto del precio ofrecido

### Requisitos funcionales propuestos
- **RF-COT-06.4:** El sistema deberá conservar la fecha de emisión y la fecha de vencimiento de cada versión comunicada.
- **RF-COT-06.5:** El sistema deberá permitir consultar las condiciones económicas que estuvieron vigentes al momento de emitir una cotización.
- **RF-COT-06.6:** El sistema deberá permitir generar una nueva versión o cotización con precios actualizados sin alterar la propuesta previamente emitida.
- **RF-COT-06.7:** El sistema deberá determinar la vigencia con base en la fecha y regla definida por el negocio.

### Requisitos no funcionales propuestos
- **RNF-COT-06.1 — Inmutabilidad histórica:** Una versión emitida no deberá cambiar retroactivamente en precio, condiciones ni vigencia.
- **RNF-COT-06.2 — Consistencia temporal:** Las fechas deberán interpretarse con una zona horaria y regla de vencimiento definidas.
- **RNF-COT-06.3 — Auditabilidad:** Deberá poder identificarse qué versión se ofreció y durante qué periodo fue válida.

### Posible solución
Tratar la propuesta comunicada como una versión con vigencia propia. Las modificaciones posteriores crean una nueva versión, no sustituyen los términos de la anterior.

### Propuesta de implementación
- Persistir fecha de emisión, fecha de vencimiento y la instantánea de precios/condiciones por versión.
- Centralizar la evaluación de vigencia para evitar reglas diferentes entre listados, PDF y procesos de autorización.
- Definir si el vencimiento ocurre al inicio o al final de la fecha indicada y la zona horaria aplicable.
- **Pendiente:** determinar el tratamiento de cotizaciones aceptadas dentro de vigencia pero procesadas posteriormente.

## N-COT-07 — Identificación y seguimiento del estado de cada cotización

### Requisitos funcionales propuestos
- **RF-COT-07.4:** El sistema deberá permitir consultar el historial de cambios de estado de una cotización.
- **RF-COT-07.5:** El sistema deberá validar que cada transición de estado esté permitida desde el estado actual.
- **RF-COT-07.6:** El sistema deberá permitir registrar la fecha y, cuando corresponda, el motivo del cambio de estado.
- **RF-COT-07.7:** El sistema deberá permitir filtrar cotizaciones por estado comercial y consultar por separado su vigencia.

### Requisitos no funcionales propuestos
- **RNF-COT-07.1 — Consistencia:** No deberán existir transiciones incompatibles con el ciclo de vida definido.
- **RNF-COT-07.2 — Trazabilidad:** Los cambios de estado deberán conservar actor y fecha.
- **RNF-COT-07.3 — Comprensibilidad:** Los estados y sus significados deberán ser uniformes en todas las vistas.

### Posible solución
Definir un ciclo de vida explícito para el estado comercial y mantener la vigencia como una dimensión independiente. No inferir que una cotización aceptada deja de estar aceptada por el simple hecho de vencer.

### Propuesta de implementación
- Definir una máquina de estados o política de transiciones en la lógica de dominio.
- Registrar cada transición como un evento o registro histórico asociado a la cotización.
- Mantener el estado actual como dato consultable, actualizado de forma consistente con el historial.
- **Pendiente:** catálogo definitivo de estados, transiciones permitidas, motivos obligatorios y roles autorizados.

## N-COT-08 — Diferenciación entre cotización preliminar y definitiva

### Requisitos funcionales propuestos
- **RF-COT-08.6:** El sistema deberá validar los criterios de completitud antes de permitir la conversión a definitiva.
- **RF-COT-08.7:** El sistema deberá registrar la versión de la información técnica utilizada para completar la conversión.
- **RF-COT-08.8:** El sistema deberá informar al usuario cuando la conversión no pueda realizarse e identificar los datos faltantes o inválidos.

### Requisitos no funcionales propuestos
- **RNF-COT-08.5 — Atomicidad:** La conversión deberá realizarse completamente o no realizarse; no deberá dejar una cotización en un estado intermedio inconsistente.
- **RNF-COT-08.6 — Seguridad de negocio:** La restricción de no iniciar producción desde una cotización preliminar deberá cumplirse en toda vía de acceso al proceso.
- **RNF-COT-08.7 — Trazabilidad:** La conversión deberá relacionarse con la versión preliminar de origen y la información técnica incorporada.

### Posible solución
Conservar la misma identidad de cotización y ejecutar una transición controlada, validando los datos técnicos requeridos y dejando evidencia de la conversión.

### Propuesta de implementación
- Implementar una operación transaccional para convertir la cotización.
- Validar precondiciones en la lógica de dominio y persistir tipo, versión e historial en una sola transacción.
- Hacer que el módulo de órdenes de trabajo consulte una política central de elegibilidad, sin confiar en que la interfaz oculte la acción.
- **Pendiente:** definir los datos técnicos mínimos que habilitan la conversión y cómo tratar diferencias de precio entre la versión preliminar y la definitiva.

## N-COT-09 — Trazabilidad e historial de cotizaciones

### Requisitos funcionales propuestos
- **RF-COT-09.3:** El sistema deberá conservar una versión de la cotización cuando se emita al cliente o cuando se realice una modificación que deba quedar como antecedente comercial.
- **RF-COT-09.4:** El sistema deberá permitir consultar una versión anterior sin modificar la versión actual.
- **RF-COT-09.5:** El sistema deberá permitir comparar dos versiones e identificar diferencias en partidas, cantidades, precios y condiciones.
- **RF-COT-09.6:** El sistema deberá identificar cuándo se creó una versión y qué usuario o proceso la originó.
- **RF-COT-09.7:** El sistema deberá mantener la relación entre todas las versiones de una misma cotización mediante su identidad y folio común.

### Requisitos no funcionales propuestos
- **RNF-COT-09.1 — Inmutabilidad:** Las versiones históricas emitidas no deberán alterarse por modificaciones posteriores.
- **RNF-COT-09.2 — Trazabilidad:** Cada versión deberá poder asociarse con su autor, fecha, motivo cuando aplique y versión precedente.
- **RNF-COT-09.3 — Recuperabilidad:** El sistema deberá poder reconstruir la propuesta comercial correspondiente a una versión histórica.
- **RNF-COT-09.4 — Integridad referencial:** Las versiones deberán conservar relaciones válidas con la cotización y sus partidas, incluso si cambian datos maestros relacionados.

### Posible solución
Separar el historial de versiones de la bitácora de eventos. Las versiones representan el contenido completo de propuestas anteriores; la bitácora registra acciones relevantes sobre la cotización. Para cumplir la necesidad de recuperar exactamente lo ofrecido, priorizar versiones completas o instantáneas verificables.

### Propuesta de implementación
- Crear un concepto de versión de cotización con número secuencial, fecha, autor, motivo opcional, referencia a versión anterior y una instantánea de partidas, importes y condiciones comerciales.
- Crear una bitácora de eventos para cambios de estado, conversión preliminar/definitiva y otras acciones relevantes; evitar duplicar en ella todo el contenido de la versión.
- Generar la comparación entre dos instantáneas, en lugar de depender únicamente de eventos para reconstruir precios.
- Congelar o copiar los datos relevantes de entidades maestras que, de cambiar, podrían alterar la interpretación histórica.
- **Pendiente:** definir qué modificaciones generan versión, si se versionan borradores internos y qué datos personales deben conservarse o anonimizarse conforme a la política de retención.

## N-COT-10 — Control de modificaciones de estado

### Requisitos funcionales propuestos
- **RF-COT-10.2:** El sistema deberá permitir definir permisos para realizar cada transición de estado.
- **RF-COT-10.3:** El sistema deberá rechazar una transición cuando el usuario no tenga permiso o la transición no esté permitida por las reglas del negocio.
- **RF-COT-10.4:** El sistema deberá registrar el usuario, fecha, estado anterior y nuevo estado de cada modificación.
- **RF-COT-10.5:** El sistema deberá permitir consultar el registro de modificaciones conforme a los permisos del usuario.

### Requisitos no funcionales propuestos
- **RNF-COT-10.1 — Autorización:** Los permisos deberán verificarse en el servidor o capa de aplicación en cada operación protegida.
- **RNF-COT-10.2 — Auditabilidad:** Los registros de cambios deberán protegerse contra modificaciones ordinarias por usuarios operativos.
- **RNF-COT-10.3 — Mínimo privilegio:** Los usuarios deberán contar únicamente con los permisos necesarios para sus responsabilidades.

### Posible solución
Combinar autorización basada en roles o permisos con reglas de transición. Tener permiso para modificar una cotización no implica permiso para ejecutar cualquier transición.

### Propuesta de implementación
- Definir permisos de aplicación por acción (por ejemplo, aceptar, cancelar, rechazar) y asignarlos a roles configurables.
- Centralizar la autorización y validación de transición en los casos de uso.
- Registrar los cambios en una bitácora de solo anexado para usuarios ordinarios.
- **Pendiente:** matriz de roles, excepciones administrativas y política de corrección de cambios erróneos.

## N-COT-11 — Seguimiento de cotizaciones sin respuesta del cliente

### Requisitos funcionales propuestos
- **RF-COT-11.5:** El sistema deberá registrar la fecha de entrega o envío de cada versión al cliente.
- **RF-COT-11.6:** El sistema deberá permitir registrar la respuesta del cliente y su fecha, vinculándolas con la versión correspondiente.
- **RF-COT-11.7:** El sistema deberá cancelar o suprimir recordatorios pendientes cuando se registre una respuesta, cancelación o condición que haga improcedente el seguimiento.
- **RF-COT-11.8:** El sistema deberá permitir consultar el estado de los recordatorios programados y el resultado de cada intento.
- **RF-COT-11.9:** El sistema deberá evitar enviar más de una vez el mismo recordatorio lógico para una versión y etapa de seguimiento.

### Requisitos no funcionales propuestos
- **RNF-COT-11.1 — Fiabilidad:** Los recordatorios deberán procesarse con tolerancia a reintentos y fallas temporales del proveedor.
- **RNF-COT-11.2 — Idempotencia:** Reprocesar una tarea no deberá provocar envíos duplicados.
- **RNF-COT-11.3 — Privacidad:** El envío deberá utilizar únicamente los datos de contacto necesarios y respetar las preferencias y autorizaciones aplicables.
- **RNF-COT-11.4 — Observabilidad:** Deberá poder identificarse si un recordatorio está pendiente, enviado, fallido o cancelado.

### Posible solución
Programar recordatorios relativos a la fecha de entrega y vencimiento, condicionados a que la cotización siga sin respuesta. Separar el registro de seguimiento del mecanismo externo de notificación.

### Propuesta de implementación
- Registrar eventos de entrega y respuesta asociados a la versión de cotización.
- Programar tareas diferidas mediante un mecanismo de cola o planificador; la tecnología concreta queda por decidir.
- Antes de enviar, volver a comprobar estado, respuesta, vigencia y preferencias de contacto.
- Utilizar una clave de idempotencia por cotización, versión y tipo de recordatorio.
- Aislar la integración con correo, WhatsApp u otro proveedor detrás de un adaptador; gestionar credenciales y fallos fuera del dominio.
- **Pendiente:** confirmar canal, consentimiento, horarios, calendario de días hábiles, ventana exacta de recordatorios y comportamiento ante fallos del proveedor.

## N-COT-12 — Incorporar imágenes de referencia en las cotizaciones

### Requisitos funcionales propuestos
- **RF-COT-12.4:** El sistema deberá permitir identificar el orden o imagen principal cuando una partida tenga varias imágenes.
- **RF-COT-12.5:** El sistema deberá permitir reemplazar o retirar una imagen de una partida sin perder la asociación histórica de versiones ya emitidas.
- **RF-COT-12.6:** El sistema deberá validar el tipo y tamaño de archivo permitido antes de aceptar una imagen.
- **RF-COT-12.7:** El sistema deberá mostrar una representación de las imágenes en la consulta interna y en el documento del cliente, según corresponda.

### Requisitos no funcionales propuestos
- **RNF-COT-12.1 — Seguridad:** Los archivos deberán validarse y servirse de forma que no permitan ejecutar contenido activo no confiable.
- **RNF-COT-12.2 — Rendimiento:** La consulta de cotizaciones no deberá requerir descargar originales de alta resolución cuando una miniatura sea suficiente.
- **RNF-COT-12.3 — Disponibilidad histórica:** Las imágenes utilizadas en documentos emitidos deberán permanecer accesibles durante el periodo de conservación definido.
- **RNF-COT-12.4 — Integridad:** Cada imagen deberá conservar una asociación inequívoca con la partida y versión correspondientes.

### Posible solución
Administrar imágenes como archivos asociados a una partida, con metadatos y referencias versionadas. Usar miniaturas para consulta y una representación optimizada para PDF.

### Propuesta de implementación
- Almacenar los binarios en almacenamiento de objetos o archivos y guardar en persistencia metadatos, identificador, tipo validado, tamaño, hash y relaciones.
- Validar extensión, MIME real, dimensiones y límites; considerar análisis antimalware según el entorno.
- Crear miniaturas y limitar resolución para el PDF.
- Versionar la referencia a la imagen o conservar una copia lógica inmutable para cada documento emitido.
- **Pendiente:** formatos, límites de tamaño, política de eliminación, respaldo y retención.

## N-COT-13 — Conocer la composición y el origen de los costos internos

### Requisitos funcionales propuestos
- **RF-COT-13.6:** El sistema deberá permitir identificar la regla o tarifa utilizada para calcular cada concepto de costo.
- **RF-COT-13.7:** El sistema deberá permitir consultar la fecha o versión de los parámetros de costos utilizados.
- **RF-COT-13.8:** El sistema deberá permitir distinguir costos calculados, costos capturados manualmente y ajustes autorizados.
- **RF-COT-13.9:** El sistema deberá conservar la composición del costo utilizada para una cotización emitida, aunque las tarifas o costos maestros cambien después.

### Requisitos no funcionales propuestos
- **RNF-COT-13.1 — Confidencialidad:** El desglose interno solo deberá estar disponible para usuarios autorizados.
- **RNF-COT-13.2 — Reproducibilidad:** El costo histórico deberá poder explicarse con los parámetros y reglas usados en su cálculo.
- **RNF-COT-13.3 — Consistencia:** Los subtotales y totales deberán corresponder a los conceptos registrados.
- **RNF-COT-13.4 — Separación de vistas:** Los datos internos no deberán filtrarse a documentos ni respuestas destinadas al cliente.

### Posible solución
Representar la composición del costo como un desglose interno por partida, separado de la proyección comercial. Conservar una instantánea de costos y parámetros usados en cada versión emitida.

### Propuesta de implementación
- Modelar conceptos de costo con categoría, cantidad, unidad, tarifa, importe, origen y referencia a la regla aplicada.
- Registrar la versión de tarifas/parámetros utilizada y congelar el resultado por versión de cotización.
- Aplicar autorización a consultas y operaciones de costos internos.
- Reutilizar el cálculo centralizado de N-COT-03; no crear un segundo motor de cálculo para la vista interna.
- **Pendiente:** catálogo de costos directos/indirectos, criterios de prorrateo, frecuencia de actualización y permisos de consulta.

## N-COT-14 — Autorizar el inicio de los trabajos cotizados

### Requisitos funcionales propuestos
- **RF-COT-14.6:** El sistema deberá validar que la cotización sea definitiva antes de permitir autorizar el inicio.
- **RF-COT-14.7:** El sistema deberá permitir consultar qué condiciones económicas se requieren y cuáles se han cumplido.
- **RF-COT-14.8:** El sistema deberá registrar quién autorizó el inicio, cuándo y con base en qué evidencia o condición.
- **RF-COT-14.9:** El sistema deberá impedir la generación de una orden de trabajo cuando falte alguna condición obligatoria de autorización.
- **RF-COT-14.10:** El sistema deberá conservar la relación entre la autorización, la cotización y la orden de trabajo resultante.

### Requisitos no funcionales propuestos
- **RNF-COT-14.1 — Seguridad:** La autorización deberá requerir identidad autenticada y permiso explícito.
- **RNF-COT-14.2 — Integridad transaccional:** La autorización y la creación de la orden de trabajo deberán evitar estados parciales o duplicados.
- **RNF-COT-14.3 — Trazabilidad:** La evidencia de autorización deberá conservarse y poder consultarse por usuarios autorizados.
- **RNF-COT-14.4 — Consistencia entre módulos:** Ningún canal de creación de órdenes deberá omitir las reglas de autorización.

### Posible solución
Tratar la autorización como un paso de negocio explícito entre la aceptación comercial y la generación de la orden de trabajo. Aplicar una política de elegibilidad común para todos los puntos de entrada.

### Propuesta de implementación
- Definir una operación que valide tipo definitivo, aceptación, condición económica y permiso del autorizador.
- Registrar una autorización con actor, fecha, condiciones verificadas y referencia de evidencia.
- Crear la orden de trabajo dentro de una transacción o mediante un flujo idempotente si intervienen límites transaccionales distintos.
- Aplicar una restricción que impida duplicar órdenes para la misma autorización, si esa es la regla del negocio.
- **Pendiente:** definir anticipo o pago requerido, excepciones, evidencias aceptables, autorización por partida o cotización completa y reglas para cancelar/revertir una autorización.

## Observaciones transversales para revisar

1. **Versiones frente a eventos:** N-COT-09 propone conservar versiones completas de la propuesta y una bitácora de eventos. Son conceptos relacionados, pero no equivalentes. La versión permite recuperar lo ofrecido; el evento permite conocer qué acción ocurrió.
2. **Estado frente a vigencia:** N-COT-07 y N-COT-06 deben mantener dimensiones independientes. Una cotización puede estar aceptada y tener una fecha de vigencia vencida sin que se borre su resultado comercial.
3. **Preliminar/definitiva frente a estado comercial:** El tipo de cotización no debe confundirse con estados como pendiente, aceptada, rechazada o cancelada.
4. **Costos internos frente a documento del cliente:** N-COT-05 y N-COT-13 requieren una separación explícita de datos y permisos; ocultar visualmente campos no constituye una protección suficiente.
5. **Cotización frente a orden de trabajo:** N-COT-08 y N-COT-14 establecen controles complementarios. La conversión a definitiva no equivale por sí sola a autorizar producción.
6. **Datos maestros históricos:** Cambios en clientes, diseños, tarifas, materiales o imágenes no deberán alterar lo que una versión emitida representó al cliente.
7. **Notificaciones externas:** N-COT-11 introduce dependencia de proveedores y políticas de consentimiento, reintentos, horarios e idempotencia; el alcance de esa integración requiere decisión.

## Decisiones y definiciones pendientes de revisión

- Formato final del folio, ámbito del consecutivo y tratamiento de iniciales.
- Datos técnicos y unidades obligatorias para cada tipo de trabajo.
- Reglas monetarias: moneda, impuestos, descuentos y redondeo.
- Campos mínimos de precotización y condiciones para convertirla.
- Catálogo de estados y transiciones permitidas.
- Criterios que generan una nueva versión y política de retención.
- Roles, permisos y excepciones para cambios de estado y autorización de inicio.
- Canal, calendario y consentimiento para recordatorios.
- Política de archivos e imágenes.
- Reglas de costos, tarifas y prorrateos.
- Condiciones económicas y evidencias requeridas para autorizar trabajos.
- Objetivos cuantitativos de rendimiento, disponibilidad, capacidad y retención para los RNF que lo requieran.

## Estrategia de revisión

Revisar una necesidad a la vez. Para cada una:
1. Validar que la necesidad represente correctamente el problema del negocio.
2. Revisar cada RF por claridad, necesidad, atomicidad y verificabilidad.
3. Revisar cada RNF para comprobar que describa una cualidad o restricción medible.
4. Evaluar la solución conceptual y sus alternativas.
5. Revisar la propuesta de implementación y sus consecuencias.
6. Registrar aceptación, modificación o rechazo, junto con las omisiones que sigan abiertas.

**Estado final del documento:** propuesta inicial completa para las 14 necesidades; pendiente de revisión del usuario. No sustituye ni modifica el estado de validación del documento base.
