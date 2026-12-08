# Trazabilidad de clases hacia arc42

**Proyecto:** sistema de gestión integral del negocio de bordados  
**Propósito:** concentrar los resultados obtenidos durante las clases de arquitectura y registrar cómo pueden reutilizarse en los doce apartados de arc42.  
**Estado:** matriz base validada por el usuario; contenido candidato sujeto a revisión y ampliación conforme avance el curso.  
**Alcance:** trazabilidad documental. Este archivo no aprueba una arquitectura técnica, no convierte modelos conceptuales en componentes implementados y no autoriza cambios de código.

## 1. Criterios de uso

1. Las clases curriculares determinan qué se estudia y en qué orden; arc42 organiza la documentación arquitectónica resultante.
2. Un mismo resultado de aprendizaje puede aportar a más de un apartado arc42, siempre que se adapte a la pregunta que responde cada apartado.
3. Se conserva la referencia a la clase y al documento de aplicación de origen.
4. Se distingue entre sistema actual observado y sistema objetivo.
5. Se distingue entre hechos observados, acuerdos expresados, inferencias y asuntos pendientes.
6. Las relaciones y agrupaciones conceptuales no se interpretan como módulos, servicios, procesos, APIs o mecanismos técnicos aprobados.
7. La presencia de una preocupación de calidad no equivale a un requisito medible o verificado.
8. La matriz es una guía de extracción: no significa que los doce apartados estén completos ni que la información candidata esté aprobada como decisión arquitectónica.

### Estados utilizados

- **Disponible:** existe material de origen que puede reutilizarse, conservando su alcance.
- **Adaptar:** el material existe, pero debe transformarse para responder correctamente al apartado arc42.
- **Validar:** hay información o preferencia registrada, pero faltan confirmaciones, contexto o precisión.
- **En desarrollo:** la clase que puede aportar el material está en curso o todavía no ha producido evidencia suficiente.
- **Pendiente:** falta información o trabajo curricular.
- **Sin evidencia:** los documentos revisados no contienen información suficiente para redactar ese apartado.

### Clasificación de afirmaciones

- **Confirmado:** hecho observado o afirmación expresamente validada en el contexto documentado.
- **Acordado:** decisión o preferencia expresada por el usuario; no necesariamente implementada.
- **Inferido:** conclusión razonable derivada de fuentes, todavía no validada como hecho o decisión.
- **Pendiente:** requiere información, análisis o validación adicional.
- **Propuesto:** alternativa o contenido sugerido, aún no aprobado.

## 2. Matriz de trazabilidad arc42

| Apartado arc42 | Fuentes curriculares y de aplicación | Material reutilizable | Estado inicial |
|---|---|---|---|
| **1. Introducción y objetivos** | CL01.01.01 — Concepto y propósito; plan de trabajo | Propósito del sistema integral, alcance de negocio y objetivos generales | Disponible |
| **2. Restricciones arquitectónicas** | CL01.01.01 — Concepto y propósito | Preferencias y restricciones conocidas sobre costo, acceso desde computadora/celular, concurrencia e integridad; deben distinguirse de restricciones técnicas verificadas | Validar |
| **3. Contexto y alcance** | CL01.01.01; CL01.02.01 — Elementos, responsabilidades y relaciones; CL01.04.01 — Contexto y participantes | Propósito, límites conceptuales, stakeholders internos y externos, acceso actual y evolución futura | Disponible |
| **4. Estrategia de solución** | CL01.03.01 — Arquitectura, diseño e implementación y clases posteriores | Criterios para reconocer decisiones que condicionan la estructura, las dependencias, las propiedades relevantes y la evolución | En desarrollo |
| **5. Vista de bloques de construcción** | CL01.02.01; CL01.02.02 — Estructura, runtime y vistas | Elementos, responsabilidades y relaciones conceptuales; requiere una futura traducción a bloques técnicos respaldados por decisiones | Adaptar |
| **6. Vista runtime** | CL01.02.02 — Estructura, runtime y vistas | Ruta normal de cotización, aceptación y creación manual de pedidos, producción, consulta de pedidos listos por Ventas y entrega; además de variaciones documentadas | Adaptar |
| **7. Vista de despliegue** | Clases posteriores | No hay evidencia suficiente para describir nodos, entornos, infraestructura o distribución objetivo | Sin evidencia |
| **8. Conceptos transversales** | CL01.02.01; CL01.02.02; CL01.04.01 | Usuarios, áreas, preocupaciones de acceso a información y administración de permisos; faltan límites, relaciones y reglas detalladas | En desarrollo |
| **9. Decisiones arquitectónicas** | CL01.03.01 y clases posteriores | Identificación de decisiones concretas, contexto, consecuencias, radio de impacto, evidencia y grado de certeza | En desarrollo |
| **10. Requisitos de calidad** | CL01.01.01; CL01.04.01 y clases posteriores | Preocupaciones de integridad, exactitud, confiabilidad de información, coordinación y trazabilidad | Adaptar |
| **11. Riesgos y deuda técnica** | CL01.01.01; CL01.02.01; CL01.02.02; CL01.04.01 | Incertidumbres del sistema actual y objetivo, limitaciones de evidencia, dependencia del desarrollador principal, falta de plan formal y asuntos abiertos de acceso y responsabilidades | Disponible parcialmente |
| **12. Glosario** | CL01.01.01; CL01.02.01; CL01.02.02; clases posteriores | Términos del negocio y vocabulario arquitectónico utilizado durante el curso | Disponible |

## 3. Fuentes y resultados reutilizables

### 3.1 CL01.01.01 — Concepto y propósito de la arquitectura

**Documento:** [CL01.01.01_CONCEPTO_Y_PROPOSITO.md](diagnostico/CL01.01.01_CONCEPTO_Y_PROPOSITO.md)

| Contenido de origen | Apartados arc42 candidatos | Clasificación / límite |
|---|---|---|
| Propósito objetivo: gestionar integralmente el negocio desde la cotización hasta la aceptación, pedidos, producción, entrega, cobro y análisis | 1, 3 | Confirmado como propósito objetivo expresado; no describe todo lo implementado |
| Elementos del dominio: clientes, diseños, cotizaciones, órdenes, pedidos, producción, entregas, pagos, usuarios, historial y reportes | 3, 5, 12 | Modelo conceptual; no implica componentes técnicos |
| Relaciones como cotización aceptada → orden → pedidos y pedido → producción/entrega | 3, 5, 6 | Relaciones de negocio; no equivalen a llamadas o contratos técnicos |
| Aplicación local Python/Streamlit, persistencia SQLite y áreas de código identificadas en la inspección estática | 3, 5, 7, 11 | Hechos observados en el commit citado por el documento; no demuestran despliegue real ni comportamiento productivo |
| No se comprobó implementación integral de órdenes, pedidos, producción, entregas, pagos y autenticación | 3, 11 | Límite de evidencia; no afirmar que esas capacidades estén implementadas |
| Preferencias y preocupaciones de calidad: exactitud, integridad, seguridad, privacidad, disponibilidad, modificabilidad, rendimiento y trazabilidad | 2, 10, 11 | Preocupaciones expresadas; todavía no son escenarios ni objetivos medibles |
| Preferencia por proteger la integridad aun aceptando menor concurrencia de edición | 2, 9, 10 | Acordado como preferencia contextual; no es una decisión técnica de bloqueo |
| Incertidumbres sobre cardinalidades, pagos, agregación de estados y alternativas de arquitectura | 9, 10, 11 | Pendiente; no completar mediante suposiciones |

### 3.2 CL01.02.01 — Elementos, responsabilidades y relaciones

**Documento:** [CL01.02.01_ELEMENTOS_RESPONSABILIDADES_Y_RELACIONES.md](diagnostico/CL01.02.01_ELEMENTOS_RESPONSABILIDADES_Y_RELACIONES.md)

| Contenido de origen | Apartados arc42 candidatos | Clasificación / límite |
|---|---|---|
| Elementos conceptuales, responsabilidades y relaciones entre áreas del negocio | 3, 5, 12 | Modelo conceptual; adaptar antes de presentarlo como bloques técnicos |
| Responsabilidades y límites de los elementos del dominio | 5, 8 | Reutilizar solo las responsabilidades y límites efectivamente documentados |
| Dependencias e interacciones entre elementos | 5, 6 | No inferir protocolos, APIs, procesos ni tecnologías |
| Capacidades transversales como usuarios, roles/permisos, historial y reportes | 8 | Candidatos identificados; sus relaciones específicas pueden seguir pendientes |
| Aspectos no resueltos de propiedad de datos, cardinalidades y reglas | 9, 11 | Pendientes que deben mantenerse visibles |

### 3.3 CL01.02.02 — Estructura, runtime y vistas

**Documento:** [CL01.02.02_ESTRUCTURA_RUNTIME_Y_VISTAS.md](diagnostico/CL01.02.02_ESTRUCTURA_RUNTIME_Y_VISTAS.md)

| Contenido de origen | Apartados arc42 candidatos | Clasificación / límite |
|---|---|---|
| Vista general de estructura agrupada por áreas conceptuales | 5 | Adaptar; las agrupaciones no son módulos o servicios técnicos |
| Vista runtime de la ruta normal, desde consulta de diseños hasta entrega | 6 | Comportamiento conceptual esperado; no especifica runtime ejecutable |
| Variaciones de pago/liberación, rechazo o vencimiento de cotización y falta de material | 6, 11 | Escenarios documentados; conservar su condición y alcance |
| Interacciones síncronas y asíncronas descritas en el nivel del proceso de negocio | 6 | No implican tecnología de mensajería ni protocolo |
| Omisiones explícitas de la vista runtime (por ejemplo, Pagos en la ruta normal) | 6 | La omisión responde al escenario representado; no niega la existencia de la capacidad |
| Límites de las vistas y asuntos diferidos | 5, 6, 11 | Mantener los límites; no completar con inferencias técnicas |

### 3.4 CL01.03.01 — Arquitectura, diseño e implementación

**Documento:** [CL01.03.01_ARQUITECTURA_DISENO_E_IMPLEMENTACION.md](diagnostico/CL01.03.01_ARQUITECTURA_DISENO_E_IMPLEMENTACION.md)

La clase establece criterios para distinguir una decisión arquitectónica de una decisión local de diseño o implementación (competencia C02 / EXPLICAR). Su aportación a arc42 es metodológica:

- En **4. Estrategia de solución**, ayuda a explicar qué decisiones condicionan la solución y por qué.
- En **9. Decisiones arquitectónicas**, permite distinguir cambios locales, condicionales y potencialmente arquitectónicos con su mecanismo causal, evidencia y supuestos.
- En **5. Vista de bloques de construcción**, evita que elementos conceptuales se conviertan prematuramente en componentes técnicos.

La clase no selecciona por sí sola un estilo arquitectónico ni completa decisiones de solución.

### 3.5 CL01.04.01 — Contexto y participantes

**Documento:** [CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md](diagnostico/CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md)

| Contenido de origen | Apartados arc42 candidatos | Clasificación / límite |
|---|---|---|
| Objetivo de negocio: integrar control, eficiencia y rentabilidad; retos de coordinación, información, costos/resultados y procesos manuales | 1, 3, 10, 11 | Confirmado como contexto de negocio; todavía no son requisitos medibles |
| Stakeholders internos, roles y preocupaciones; clientes, proveedores y contador externo como participantes externos | 3, 8, 12 | Contexto del sistema objetivo; no implica cuentas o funcionalidades implementadas |
| Acceso actual mediado para clientes y proveedores; posible acceso futuro directo para clientes | 3, 11 | Estado actual confirmado e intención futura; alcance futuro pendiente |
| Preocupaciones de Ventas y Finanzas/Contabilidad sobre registro y revisión de cobros | 3, 8, 10 | Relación de responsabilidades confirmada; procedimientos de conciliación y auditoría pendientes |
| Criterio de acceso por área y propuesta de permisos adicionales por usuario | 8, 11 | Criterio general confirmado; modelo detallado de permisos permanece propuesto y pendiente |
| Desarrollo principalmente individual, apoyo de IA, disponibilidad variable y capital para contratar servicios | 2, 3, 11 | Contexto del ciclo de vida; no implica presupuesto asignado, calendario ni servicios contratados |
| Equipo propio y contexto profesional confirmado (Python/SQL, Git, pruebas, SDD con IA y formación activa en arquitectura como único responsable técnico actual) | 2, 3, 11 | Recursos y perfil contextuales confirmados; no determinan tecnología objetivo ni infraestructura |
| Influencia recíproca arquitectura ↔ contexto (coordinación de áreas, revisión financiera, frontera ante futuro acceso de clientes y continuidad tras pausas) | 3, 8, 11 | Validada por el usuario como impacto esperado (`CL01.04.01` completada); sujeta a evidencia de uso futuro |
| Incertidumbre activa sobre modalidad de acceso (solo local en taller vs. externo/móvil) | 2, 7, 11 | Justifica mantener abierta la vista de despliegue (`§7`) sin adelantar infraestructura |

La clase aporta principalmente a **3. Contexto y alcance** y **8. Conceptos transversales**. También aporta contexto para 1, 2, 10 y 11. Las preocupaciones no se convierten automáticamente en requisitos de calidad verificables; la propuesta de permisos no se registra como decisión técnica.

### 3.6 CL01.05.01 — Decisiones arquitectónicas

**Documento:** [CL01.05.01_DECISIONES_ARQUITECTONICAS.md](diagnostico/CL01.05.01_DECISIONES_ARQUITECTONICAS.md)

- Distingue **reglas funcionales especificadas** (por ejemplo, pagos asociados a un pedido o creación manual desde cotización aceptada) de **decisiones arquitectónicas** que determinan estructuras, coordinación, datos, recursos, mapeo, tiempo de vinculación o tecnologías.
- Introduce la plantilla oficial de ADR de cuatro campos (*Título, Contexto, Decisión, Consecuencias*) para **9. Decisiones arquitectónicas**, dejando la selección y comparación de alternativas técnicas para el módulo `M02`.

### 3.7 Evaluaciones comparativas de capacidades del negocio

**Documentos:** [EVALUACION_CAPACIDADES_NEGOCIO.md](diagnostico/EVALUACION_CAPACIDADES_NEGOCIO.md) y [EVALUACION_CAPACIDADES_ADMIN.md](diagnostico/EVALUACION_CAPACIDADES_ADMIN.md)

| Contenido de origen | Apartados arc42 candidatos | Clasificación / límite |
|---|---|---|
| Capacidades operativas y comerciales confirmadas y descartadas (Almacén, Finanzas/Ventas, Diseño y Ponchado, Producción, Compras y Clientes/CRM) | 1, 3, 5, 6, 8, 11 | Acuerdos de alcance funcional objetivo; requieren especificación antes de implementarse y no definen componentes técnicos |
| Capacidades administrativas y transversales confirmadas y descartadas (Contabilidad/Fiscal, Recursos Humanos y Dirección/Control) | 1, 3, 5, 8, 10, 11 | Acuerdos de alcance funcional objetivo; se delega fuera del sistema el cálculo fiscal periódico y la nómina fiscal interna |

## 4. Distinciones que deben preservarse

### 4.1 Sistema actual y sistema objetivo

- **Sistema actual:** capacidades y estructura respaldadas por inspección del repositorio y evidencia disponible.
- **Sistema objetivo:** capacidades que el negocio pretende gestionar, aunque todavía no estén implementadas.
- No presentar una capacidad objetivo como hecho del sistema actual.
- No descartar una capacidad objetivo por no existir todavía en el código.

### 4.2 Modelo conceptual y bloques técnicos

Clientes, Cotizaciones, Órdenes, Pedidos, Producción, Pagos y otras áreas describen conceptos y responsabilidades del negocio. No deben denominarse módulos, servicios o componentes técnicos hasta que exista análisis y decisión que respalde esa asignación.

### 4.3 Runtime conceptual y runtime técnico

Las secuencias de CL01.02.02 describen el comportamiento esperado y la colaboración a nivel de negocio. No establecen procesos ejecutables, protocolos, colas, infraestructura, despliegue ni mecanismos de comunicación.

### 4.4 Preocupaciones y requisitos de calidad

Que el usuario considere importante la integridad, disponibilidad o rendimiento no constituye todavía un requisito verificable. Para documentar requisitos de calidad será necesario concretar contexto, estímulo, respuesta esperada y medida o criterio de aceptación cuando la ruta curricular lo permita.

### 4.5 Hechos, acuerdos, inferencias y propuestas

La redacción de arc42 debe identificar el tipo de afirmación. Una preferencia expresada no debe transformarse en decisión técnica; una hipótesis no debe escribirse como hecho; y una alternativa sugerida no debe presentarse como aprobada.

## 5. Aclaraciones de trazabilidad ya resueltas

### Aceptación de cotización y creación de pedidos

Los documentos curriculares conservan un modelo conceptual anterior a las reglas normativas aprobadas:

- CL01.02.01 relaciona la cotización aceptada con una Orden a nivel conceptual, sin definir el mecanismo.
- CL01.02.02 originalmente describía la generación automática de una Orden y sus Pedidos; esa secuencia se conserva como antecedente histórico, no como comportamiento vigente.
- La spec de Pedidos reemplaza esa regla: registrar la aceptación habilita `Crear pedido`, y un usuario autorizado crea manualmente los pedidos. No se requiere una entidad técnica `Orden`.

CL01.01.01 también contempla una o varias órdenes como posibilidad conceptual. Esa cardinalidad no modifica la regla vigente de creación manual de pedidos ni establece un requisito para implementar una entidad `Orden`.

### Resolución documental con la especificación SDD vigente

Los documentos conceptuales de las clases usan `Orden` como agrupador comercial candidato, pero no como entidad técnica confirmada. La especificación aprobada [spec.md](../../specs/pedidos/spec.md) establece la precedencia para la implementación:

- No es necesario crear una entidad técnica independiente llamada `Orden`; esta implementación representa el trabajo derivado directamente mediante pedidos asociados a cotizaciones.
- La aceptación no genera pedidos automáticamente. Solo habilita `Crear pedido` desde el Historial de cotizaciones (Q-04).
- Los pagos y devoluciones se registran directamente en el pedido correspondiente; no existe distribución automática (P-05).
- Los estados y transiciones de O-06 prevalecen sobre vocabulario conceptual anterior como `En proceso`, `En espera` o `Completado`.

Por tanto, las referencias de CL01.02.02 a generación automática de Orden/Pedidos deben interpretarse como escenarios conceptuales históricos, no como decisiones técnicas aprobadas para el alcance actual.

### Matriz de reconciliación: reglas vigentes vs. conceptos históricos

| Tema | Regla vigente que prevalece | Tratamiento de documentación anterior |
|---|---|---|
| Aceptación | Operador/Administrador registra medio, fecha/hora y usuario; habilita `Crear pedido` | Q-04 reemplaza generación automática de Orden/Pedido |
| Pedido | Un pedido contiene un único diseño y cantidad; varios pedidos pueden dividir una cotización | `Orden` es término conceptual histórico, no entidad técnica obligatoria |
| Estados | `Pendiente`, `En producción`, `Listo para entregar`, `Entregado`, `Cancelado` | `En proceso`, `En espera`, `Completado` quedan como vocabulario histórico |
| Pagos | Pago y devolución registrados directamente en el pedido | Asociaciones a Venta/Orden se consideran conceptos históricos |
| Cotización reemplazada | Copia con folio nuevo; anterior se cancela al confirmar reemplazo | Se conserva como reemplazo, no como nueva versión con el mismo identificador |
| Entregas | Entregas y ajustes inmutables asociados al pedido | El pedido conserva cantidades y estado; Ventas no sustituye su responsabilidad |

### Cobertura de componentes faltantes

El inventario inicial está en [missing-components.txt](diagnostico/missing-components.txt).
La cobertura se limita a evidencia encontrada en la documentación vigente; no se
infieren procesos de negocio que todavía no se hayan especificado.

| Componente | Evidencia disponible | Cobertura actual | Siguiente paso recomendado |
|---|---|---|---|
| **Contabilidad** | Evaluada en [EVALUACION_CAPACIDADES_ADMIN.md](diagnostico/EVALUACION_CAPACIDADES_ADMIN.md) (§1): se confirmaron gastos reales vs. Cotizador, cuentas por pagar, vínculo interno de CFDI y estado de resultados real vs. cotizado; se descartó cálculo fiscal interno por periodo. | Alcance funcional evaluado; sin spec SDD aún | Elaborar especificación de dominio antes de planificar, manteniendo fuera el cálculo fiscal periódico (contador externo). |
| **Finanzas y apoyo de Ventas** | `specs/001-finanzas-ventas/spec.md` + [EVALUACION_CAPACIDADES_NEGOCIO.md](diagnostico/EVALUACION_CAPACIDADES_NEGOCIO.md) (§2): se confirmaron transferencias pendientes de confirmar, regla/aviso de anticipo o liquidación con excepción, reporte de cobranza por cliente, recibos PDF y corte diario de caja. | Spec inicial en borrador + ampliación funcional evaluada | Revisar `001-finanzas-ventas` y decidir qué capacidades evaluadas entran en esta iteración o en specs posteriores. |
| **Recursos Humanos** | `specs/pedidos/spec.md` + [EVALUACION_CAPACIDADES_ADMIN.md](diagnostico/EVALUACION_CAPACIDADES_ADMIN.md) (§2): se confirmaron expediente básico separado de cuentas de usuario y registro ligero de asistencia/turnos/ausencias; se descartaron comisiones de Ventas, destajo y nómina fiscal interna. | Alcance funcional evaluado; acceso de usuarios ya normado en Pedidos | Especificar expediente básico e incidencias ligeras exportables al contador cuando corresponda en la ruta. |

El nombre de un componente no implica que deba convertirse en un módulo técnico
independiente. Ventas es un departamento/actor que utiliza varias herramientas, no
una entidad de software. Una spec nueva tampoco debe duplicar requisitos existentes:
debe referenciar y delimitar cualquier comportamiento ya normado en Cotizador o Pedidos.

## 6. Próximos pasos de extracción y validación

Los doce archivos arc42 ya existen; el trabajo pendiente consiste en completar, contrastar y validar su contenido conforme se resuelvan las evidencias curriculares. Los documentos de M02 están preparados como borradores de aplicación, pero todavía no contienen evidencia de aprendizaje resuelta ni decisiones aprobadas.

1. Actualizar esta matriz y el índice de clases cuando se valide evidencia de una clase; conservar separados el estado de aprendizaje y el estado del documento.
2. Revisar los apartados 1 y 3 contra las clases M01 completadas y mantener explícita la separación entre sistema actual y sistema objetivo.
3. Consolidar en 3, 5 y 6 los resultados de CL01.02.01 y CL01.02.02, conservando los límites entre modelo conceptual y arquitectura técnica.
4. Usar CL02.03.01 como insumo para el apartado 10 solo después de completar y revisar sus escenarios de calidad; no inferir umbrales ni objetivos de servicio.
5. Incorporar al apartado 11 los riesgos de CL02.04.01 después de revisar su evidencia, manteniéndolos como candidatos mientras no se validen.
6. Llevar al apartado 9 alternativas y trade-offs de CL02.05.01 y CL02.05.02 únicamente después de resolver sus evidencias; no tratar el ADR candidato como decisión aprobada.
7. Mantener las incertidumbres sin resolver visibles en los apartados correspondientes y evitar completarlas mediante supuestos.
8. Después de cada actualización, comprobar la trazabilidad entre clase curricular, evidencia de aplicación y apartado arc42.

## 7. Referencias

- [Plan de trabajo de arquitectura](PLAN_TRABAJO_ARQUITECTURA.md)
- [Documentación arc42 generada](arc42/README.md)
- [CL01.01.01 — Concepto y propósito](diagnostico/CL01.01.01_CONCEPTO_Y_PROPOSITO.md)
- [CL01.02.01 — Elementos, responsabilidades y relaciones](diagnostico/CL01.02.01_ELEMENTOS_RESPONSABILIDADES_Y_RELACIONES.md)
- [CL01.02.02 — Estructura, runtime y vistas](diagnostico/CL01.02.02_ESTRUCTURA_RUNTIME_Y_VISTAS.md)
- [CL01.03.01 — Arquitectura, diseño e implementación](diagnostico/CL01.03.01_ARQUITECTURA_DISENO_E_IMPLEMENTACION.md)
- [CL01.04.01 — Contexto y participantes](diagnostico/CL01.04.01_CONTEXTO_Y_PARTICIPANTES.md)
- [CL01.05.01 — Decisiones arquitectónicas](diagnostico/CL01.05.01_DECISIONES_ARQUITECTONICAS.md)
- [Evaluación de capacidades operativas y comerciales](diagnostico/EVALUACION_CAPACIDADES_NEGOCIO.md)
- [Evaluación de capacidades administrativas](diagnostico/EVALUACION_CAPACIDADES_ADMIN.md)
- [Curso Software Architecture](https://github.com/acuscorp/SoftwareArchitecture)
