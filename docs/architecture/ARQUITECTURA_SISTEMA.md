# Arquitectura del sistema de gestión del negocio de bordados

**Estado:** En elaboración  
**Tipo de documento:** Documento vivo de arquitectura  
**Sistema:** Gestión integral del negocio de bordados  
**Repositorio:** `acuscorp/embroidery-price-estimator`

## 1. Propósito

Este documento concentra la definición arquitectónica en evolución del sistema integral de gestión del negocio de bordados. Será la referencia de trabajo del proyecto; no es un entregable perteneciente a una clase curricular.

Las clases del curso Software Architecture proporcionan métodos, conceptos y criterios para analizar y mejorar esta arquitectura. Sus resultados relevantes se incorporarán aquí, después de revisarlos y validarlos en el contexto del sistema.

## 2. Criterios de evolución

- Mantener aquí la visión arquitectónica integrada y sus decisiones vigentes.
- Conservar los documentos de las clases como evidencia del análisis y aprendizaje que originó cada resultado; no convertirlos en la fuente principal de la arquitectura.
- Distinguir el sistema actual de la visión objetivo. La falta de implementación no elimina una capacidad necesaria del alcance.
- Diferenciar hechos observados, acuerdos del negocio, propuestas, inferencias y decisiones arquitectónicas aprobadas.
- No confundir elementos del dominio o capacidades del negocio con componentes técnicos, módulos, servicios, procesos, clases o despliegues.
- No seleccionar tecnologías ni mecanismos de implementación sin justificación y validación.
- El trabajo en este repositorio se limita al análisis, diseño y documentación arquitectónica. No modificar código sin autorización explícita.

## 3. Contexto y alcance del sistema

El objetivo es apoyar la gestión integral del negocio de bordados, no solamente la elaboración de cotizaciones.

El alcance conceptual identificado incluye la gestión comercial, la preparación de diseños, la cotización, la formalización de trabajos, la producción, las entregas, los pagos, el abastecimiento, la administración de información y las capacidades transversales de consulta y autorización.

La revisión inicial de implementación está documentada en [CL01.02.01 — Elementos, responsabilidades y relaciones](diagnostico/CL01.02.01_ELEMENTOS_RESPONSABILIDADES_Y_RELACIONES.md). Su clasificación de implementación corresponde al commit revisado en ese documento y debe actualizarse cuando se realice una nueva inspección del código.

## 4. Catálogo inicial de elementos del sistema

Este catálogo recupera los elementos conceptuales identificados en CL01.02.01. Sus nombres no implican que ya sean componentes de software ni que cada uno deba convertirse en un módulo independiente. Las responsabilidades son resúmenes; el diagnóstico vinculado conserva su desarrollo, límites y evidencia.

| Elemento o capacidad | Responsabilidad principal |
|---|---|
| Clientes | Mantener los datos de identificación y contacto de los clientes. |
| Diseños | Registrar, conservar y administrar diseños de bordado, archivos y configuraciones técnicas originales y derivadas que recibe. |
| Materiales | Administrar el catálogo de materiales, presentaciones, contenidos, unidades y precios de referencia por presentación. |
| Configuración de costos directos | Mantener valores de referencia de mano de obra, servicios operativos y operación de máquinas atribuibles directamente a los trabajos. |
| Costos indirectos | Mantener conceptos y valores de referencia de costos indirectos que intervienen en los cálculos. |
| Cotizador | Preparar propuestas comerciales y calcular costos y precios con la información y reglas disponibles. |
| Cotización | Representar una propuesta comercial individual para un cliente, con conceptos, diseños, cantidades, cálculos, importes, vigencia y estado. |
| Administrador de cotizaciones | Registrar y administrar cotizaciones, su ciclo de vida, estados, versiones, vigencia e historial. |
| Órdenes | Representar el compromiso comercial aceptado y agrupar los trabajos correspondientes. |
| Pedidos | Representar cada trabajo individual incluido en una Orden y administrar su información y ciclo de vida. |
| Producción | Administrar la ejecución de los trabajos, sus actividades, asignaciones y avances productivos. |
| Ventas | Administrar operaciones comerciales, entregas al cliente y la comunicación de sus resultados a los elementos relacionados. |
| Pagos | Registrar y conservar cobros y reembolsos asociados a una única Venta. |
| Catálogo de artículos | Mantener los artículos que el negocio ofrece o puede conseguir y sus valores comerciales de referencia. |
| Almacén | Administrar existencias, entradas, salidas, reservas, asignaciones y movimientos físicos. |
| Compras | Registrar adquisiciones, proveedores, bienes, cantidades, precios efectivos y seguimiento de recepción. |
| Proveedores | Administrar datos de identificación y contacto de quienes suministran artículos y materiales. |
| Usuarios | Identificar a las personas usuarias y permitir atribuirles operaciones. |
| Roles y permisos (ámbito conceptual) | Definir roles, permisos y reglas de autorización. Su ubicación como elemento independiente o capacidad transversal sigue pendiente. |
| Historial y reportes (capacidad transversal) | Consultar y presentar información de los elementos responsables sin asumir la propiedad de sus registros. Su independencia arquitectónica sigue pendiente. |

### 4.1 Capacidades que no se consideran elementos independientes

- Historial de cotizaciones: capacidad de consulta dentro de la administración de cotizaciones.
- Entregas: operación administrada por Ventas; Pedidos refleja los cambios de ciclo de vida que correspondan.
- Roles y permisos: ámbito conceptual cuya ubicación arquitectónica no está decidida.
- Historial y reportes: capacidad transversal provisional; su independencia no está decidida.

## 5. Responsabilidades y límites transversales

Se mantienen como principios del modelo conceptual:

- Cada elemento conserva la responsabilidad sobre los registros que administra.
- Consultar información no transfiere la propiedad de esos datos.
- Comunicar un evento o resultado no significa que el elemento emisor administre el registro del receptor.
- El Cotizador prepara y calcula propuestas; el Administrador de cotizaciones registra y administra su ciclo de vida.
- Diseños administra los archivos y parámetros técnicos que recibe, pero no realiza la digitalización ni modifica ponchados.
- Producción administra la ejecución productiva; Ventas administra las entregas al cliente.
- Almacén administra existencias y movimientos físicos; una compra o el alta de un artículo en un catálogo no genera por sí sola una entrada de inventario.
- Pagos conserva movimientos monetarios asociados a una Venta; Ventas conserva la operación comercial.

El detalle y las excepciones se conservan en el diagnóstico CL01.02.01 y se incorporarán a esta arquitectura cuando sean necesarios para describir una vista, flujo o decisión concreta.

## 6. Relaciones conceptuales iniciales

Las relaciones siguientes resumen colaboraciones ya identificadas. No definen protocolos, interfaces ni dependencias técnicas.

| Origen | Relación | Destino | Propósito |
|---|---|---|---|
| Cotizador | consulta | Clientes | Obtener los datos del cliente de la propuesta. |
| Cotizador | consulta | Diseños | Obtener diseños y parámetros técnicos disponibles. |
| Cotizador | consulta | Materiales | Obtener materiales, unidades y valores de referencia. |
| Cotizador | consulta | Catálogo de artículos | Seleccionar artículos y consultar sus datos comerciales de referencia. |
| Cotizador | consulta | Configuración de costos directos | Obtener valores de costos directos configurados. |
| Cotizador | consulta | Costos indirectos | Obtener valores de costos indirectos configurados. |
| Cotizador | entrega propuesta | Administrador de cotizaciones | Entregar la propuesta preparada para su registro y administración. |
| Administrador de cotizaciones | registra y administra | Cotización | Conservar la propuesta y gestionar su ciclo de vida. |
| Administrador de cotizaciones | comunicación de aceptación | Ventas | Comunicar que la cotización fue aceptada, conforme a las reglas aplicables. |
| Ventas | consulta | Clientes | Obtener datos de identificación y contacto. |
| Ventas | consulta | Catálogo de artículos | Seleccionar artículos para una operación comercial. |
| Ventas | solicita registro de movimiento | Pagos | Solicitar el registro de cobros o reembolsos autorizados. |
| Ventas | consulta | Pagos | Consultar movimientos asociados a la Venta. |
| Compras | consulta | Proveedores | Obtener datos del proveedor. |
| Compras | comunicación de adquisición | Almacén | Informar bienes y cantidades para preparar la recepción. |
| Almacén | confirmación de recepción | Compras | Informar cantidades efectivamente recibidas. |
| Producción | consulta | Pedidos, Diseños y Almacén | Obtener el trabajo, sus especificaciones y disponibilidad necesaria. |
| Producción | comunicación de avance | Pedidos | Informar avances productivos para reflejarlos en el ciclo de vida. |
| Ventas | comunicación de entrega | Pedidos | Informar el resultado de la entrega al cliente. |
| Almacén | consulta | Materiales y Catálogo de artículos | Obtener identificación y datos de referencia de los bienes administrados físicamente. |
| Historial y reportes | consulta transversal | Elementos responsables | Consultar información sin ejecutar operaciones ni asumir propiedad de registros. |

La matriz completa, con dirección, naturaleza, intercambio y asuntos pendientes, permanece en la sección 6.2 de CL01.02.01. Las relaciones aquí resumidas deberán revisarse y ampliarse al elaborar vistas de arquitectura y escenarios concretos.

## 7. Primer escenario de runtime: solicitud y elaboración de cotización

Este escenario comienza cuando un cliente solicita una cotización y termina cuando la propuesta queda registrada por el Administrador de cotizaciones. Se documenta como comportamiento del sistema objetivo; no implica que todo el flujo esté implementado.

1. El cliente solicita una cotización al área de Ventas.
2. Ventas consulta Clientes y, si el cliente no existe, realiza su registro conforme a las reglas que se definan.
3. Ventas identifica los artículos, cantidades y diseños solicitados.
4. Ventas consulta Diseños para verificar que existan los diseños y los datos técnicos necesarios.
5. Si falta un diseño o su información técnica, Ventas genera desde el sistema una solicitud de digitalización.
6. El sistema envía automáticamente la solicitud al Área de Diseño y digitalización.
7. El Área de Diseño y digitalización prepara y valida manualmente el ponchado fuera del sistema, utilizando sus herramientas de trabajo.
8. El área entrega a Diseños los archivos y parámetros técnicos preparados.
9. Diseños registra y administra los archivos y parámetros recibidos.
10. Cuando la información necesaria está disponible, Ventas continúa la elaboración de la cotización. La notificación automática a Ventas al completarse el registro se conserva como comportamiento propuesto pendiente de confirmación explícita.
11. Ventas utiliza el Cotizador para seleccionar diseños y artículos, e indicar cantidades. La propuesta puede incluir múltiples diseños y artículos.
12. El Cotizador consulta la información técnica y de costos necesaria y aplica las reglas de cálculo y comerciales.
13. No se debe emitir una propuesta completa mientras falten diseños o datos técnicos necesarios; la elaboración permanece a la espera de esa información.
14. El Cotizador entrega la propuesta preparada al Administrador de cotizaciones.
15. El Administrador de cotizaciones registra la Cotización y administra su ciclo de vida.

### 7.1 Distinción entre acciones humanas y automáticas

| Actividad | Tipo | Responsable |
|---|---|---|
| Recibir la solicitud del cliente y recopilar sus necesidades | Manual | Ventas |
| Consultar o registrar al cliente | Manual mediante el sistema | Ventas |
| Identificar artículos, cantidades y diseños | Manual | Ventas |
| Consultar la disponibilidad de información técnica | Manual mediante el sistema | Ventas |
| Generar la solicitud de digitalización | Acción iniciada por Ventas en el sistema | Ventas |
| Enviar la solicitud al área correspondiente | Automática | Sistema |
| Preparar y validar el ponchado | Manual, fuera del sistema | Área de Diseño y digitalización |
| Entregar archivos y parámetros | Manual | Área de Diseño y digitalización |
| Registrar y administrar archivos y parámetros recibidos | Manual mediante el sistema | Diseños |
| Notificar a Ventas que la información está disponible | Automática propuesta, pendiente de confirmación | Sistema |
| Seleccionar conceptos y ejecutar el cálculo | Manual mediante el sistema y cálculo del Cotizador | Ventas / Cotizador |
| Registrar la cotización preparada | Manual mediante el sistema | Administrador de cotizaciones |

### 7.2 Condiciones y asuntos pendientes del escenario

- Precisar los datos técnicos mínimos que habilitan la cotización.
- Definir cómo se identifica que una solicitud de digitalización está completa y cómo se vincula con los diseños solicitados.
- Confirmar si la notificación automática a Ventas es una regla aprobada.
- Precisar si el sistema permite guardar una cotización incompleta como borrador interno sin emitirla al cliente.
- Precisar los datos y reglas de los documentos para cliente y de uso interno.
- Definir los estados y transiciones aplicables a la solicitud de digitalización, sin asumir nombres ni reglas todavía no acordados.

## 8. Decisiones arquitectónicas

No se han aprobado todavía decisiones de descomposición técnica, estilos arquitectónicos, tecnologías, protocolos, despliegue o infraestructura. Esta sección se utilizará para registrar decisiones cuando exista contexto y evidencia suficientes, incluyendo sus alternativas y consecuencias.

## 9. Registro de pendientes y preguntas abiertas

| ID | Asunto | Estado |
|---|---|---|
| ARQ-001 | Confirmar la notificación automática a Ventas cuando Diseños registre los datos técnicos requeridos. | Pendiente de confirmación |
| ARQ-002 | Precisar los datos técnicos mínimos requeridos para cotizar cada diseño. | Pendiente |
| ARQ-003 | Definir el ciclo de vida y las reglas de las solicitudes de digitalización. | Pendiente |
| ARQ-004 | Precisar el tratamiento de cotizaciones incompletas mientras esperan información técnica. | Pendiente |
| ARQ-005 | Determinar la ubicación arquitectónica de Roles y permisos. | Pendiente |
| ARQ-006 | Determinar si Historial y reportes será un elemento independiente o una capacidad transversal. | Pendiente |
| ARQ-007 | Revisar el inventario y las relaciones con evidencia actualizada de la implementación. | Pendiente |

## 10. Trazabilidad con el trabajo del curso

Los documentos de clase son fuentes de análisis y evidencia, no documentos maestros de la arquitectura.

| Clase / fuente | Aporte a esta arquitectura |
|---|---|
| CL01.01.01 — Concepto y propósito | Contexto, propósito, alcance y restricciones iniciales. |
| CL01.02.01 — Elementos, responsabilidades y relaciones | Catálogo conceptual, responsabilidades, límites y relaciones iniciales. |
| CL01.02.02 — Conectar estructura, runtime y vistas introductorias | Runtime inicial de cotización y futuras vistas para explicar estructura y comportamiento. |

La trazabilidad se ampliará conforme se completen nuevas clases. Los cambios de arquitectura deberán reflejar qué evidencia o decisión los justifica.

## 11. Historial de cambios

| Versión | Cambio |
|---|---|
| 0.1 | Creación de la base de arquitectura: catálogo conceptual inicial, responsabilidades, relaciones, primer escenario de runtime y registro de pendientes. |
