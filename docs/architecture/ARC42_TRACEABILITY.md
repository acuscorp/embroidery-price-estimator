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
| **3. Contexto y alcance** | CL01.01.01; CL01.02.01 — Elementos, responsabilidades y relaciones | Actores, límites conceptuales, elementos del dominio y relaciones con participantes externos | Disponible |
| **4. Estrategia de solución** | CL01.03.01 — Arquitectura, diseño e implementación y clases posteriores | Criterios para reconocer decisiones que condicionan la estructura, las dependencias, las propiedades relevantes y la evolución | En desarrollo |
| **5. Vista de bloques de construcción** | CL01.02.01; CL01.02.02 — Estructura, runtime y vistas | Elementos, responsabilidades y relaciones conceptuales; requiere una futura traducción a bloques técnicos respaldados por decisiones | Adaptar |
| **6. Vista runtime** | CL01.02.02 — Estructura, runtime y vistas | Ruta normal de cotización, aceptación, generación de Orden y Pedidos, asignación, producción, validación y entrega; además de variaciones documentadas | Adaptar |
| **7. Vista de despliegue** | Clases posteriores | No hay evidencia suficiente para describir nodos, entornos, infraestructura o distribución objetivo | Sin evidencia |
| **8. Conceptos transversales** | CL01.02.01; CL01.02.02 | Usuarios, roles y permisos, historial y reportes aparecen como capacidades transversales candidatas; faltan límites, relaciones y reglas detalladas | Pendiente |
| **9. Decisiones arquitectónicas** | CL01.03.01 y clases posteriores | Identificación de decisiones concretas, contexto, consecuencias, radio de impacto, evidencia y grado de certeza | En desarrollo |
| **10. Requisitos de calidad** | CL01.01.01 y clases posteriores | Preocupaciones de integridad, exactitud, seguridad, privacidad, disponibilidad, modificabilidad, rendimiento y trazabilidad | Adaptar |
| **11. Riesgos y deuda técnica** | CL01.01.01; CL01.02.01; CL01.02.02 | Incertidumbres del sistema actual y objetivo, limitaciones de evidencia, reglas de negocio abiertas y riesgos identificados | Disponible parcialmente |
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

**Documento de aplicación:** pendiente de consolidación para esta clase.

La clase establece criterios para distinguir una decisión arquitectónica de una decisión local de diseño o implementación. Su aportación a arc42 será principalmente metodológica:

- En **4. Estrategia de solución**, ayudará a explicar qué decisiones condicionan la solución y por qué.
- En **9. Decisiones arquitectónicas**, permitirá registrar decisiones concretas junto con contexto, consecuencias, radio de impacto, evidencia e incertidumbre.
- En **5. Vista de bloques de construcción**, ayudará a evitar que elementos conceptuales se conviertan prematuramente en componentes técnicos.

La clase no selecciona por sí sola un estilo arquitectónico ni completa decisiones de solución. Los resultados específicos deberán incorporarse cuando se documenten y validen.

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

### Aceptación de cotización y generación de Orden

No se registra una contradicción entre CL01.02.01 y CL01.02.02:

- CL01.02.01 establece que una cotización aceptada puede dar origen a una Orden y deja fuera de su alcance el mecanismo de generación.
- CL01.02.02 describe en el flujo normal que, tras la aceptación, el sistema genera automáticamente la Orden y después los Pedidos.

Son niveles de detalle distintos: el primero establece la relación conceptual; el segundo concreta el comportamiento esperado del escenario.

CL01.01.01 también contempla que una cotización aceptada pueda dar lugar a una o varias órdenes. La cardinalidad y distribución de importes y condiciones en ese caso permanecen pendientes de validación; el flujo normal de CL01.02.02 representa una Orden.

## 6. Próximos pasos de extracción

1. Mantener esta matriz como índice de trazabilidad y actualizarla conforme se completen clases.
2. Crear los doce documentos arc42 como artefactos separados, usando la estructura oficial de cada apartado.
3. Extraer primero el contenido disponible de CL01.01.01 a los apartados 1 y 3, conservando sus límites y estados.
4. Adaptar los resultados de CL01.02.01 y CL01.02.02 a los apartados 3, 5 y 6 sin convertir el modelo conceptual en arquitectura técnica.
5. Registrar en 10 las preocupaciones de calidad existentes, dejando explícito que aún faltan escenarios y objetivos verificables.
6. Mantener pendientes e incertidumbres en 11 y no rellenarlos con supuestos.
7. Incorporar resultados de CL01.03.01 a 4 y 9 una vez que se hayan consolidado; continuar con las clases posteriores para completar las vistas y decisiones que requieren más contexto.
8. Después de cada extracción, revisar la trazabilidad entre el documento arc42, la clase curricular y el documento de aplicación.

## 7. Referencias

- [Plan de trabajo de arquitectura](PLAN_TRABAJO_ARQUITECTURA.md)
- [CL01.01.01 — Concepto y propósito](diagnostico/CL01.01.01_CONCEPTO_Y_PROPOSITO.md)
- [CL01.02.01 — Elementos, responsabilidades y relaciones](diagnostico/CL01.02.01_ELEMENTOS_RESPONSABILIDADES_Y_RELACIONES.md)
- [CL01.02.02 — Estructura, runtime y vistas](diagnostico/CL01.02.02_ESTRUCTURA_RUNTIME_Y_VISTAS.md)
- [Curso Software Architecture](https://github.com/acuscorp/SoftwareArchitecture)
